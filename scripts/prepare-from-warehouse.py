"""Cut the buildings and roads of the Bay slice from two products of the data warehouse.

The warehouse (https://data.earthlight.cloud, made with github.com/anselm/esimv1-data) holds this window as
the place `san-francisco-bay`, with the same bounds as this model. A product there is never changed once made,
so the two addresses below fix what this script reads, and its checksum is checked against the product's
catalogue entry. Nothing else is fetched: no Overpass, no ArcGIS mirror.

  buildings/massing   OpenStreetMap outlines, each with one height and a note of where the height came from:
                      San Francisco's own lidar survey of the footprint at the same place (`survey`), the map's
                      `height` or `building:levels` tag, Microsoft's estimate (`ml`), or a guess from neighbouring
                      buildings or the building's kind and size.
  roads/osm           OpenStreetMap ways with their class and name.

Writes dist/assets/buildings.json, streets.json, regional.json(.gz) and the matching entries of sources.json.
Run `node scripts/prepare-geometry.mjs` afterwards. ESIM_DATA_STORE may name another copy of the store, a
folder or an address. Standard library only.
"""
import gzip, hashlib, json, math, os, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]; CACHE = ROOT / 'scripts/cache/warehouse'; OUT = ROOT / 'dist/assets'
STORE = os.environ.get('ESIM_DATA_STORE', 'https://data.earthlight.cloud').rstrip('/')
PLACE, DATE = 'san-francisco-bay', '2026-11-28'
PRODUCTS = {'buildings': 'buildings/massing', 'roads': 'roads/osm'}
W, S, E, N = -122.65, 37.67, -122.27, 37.95          # the model's window
SF = (-122.52, 37.70, -122.35, 37.815)                # the city's dense box, as the earlier scripts drew it
ROAD_CLASSES = {'motorway', 'trunk', 'primary', 'secondary', 'tertiary', 'residential', 'unclassified',
                'motorway_link', 'trunk_link', 'primary_link', 'secondary_link'}
MAJOR = {'motorway', 'trunk', 'primary', 'secondary', 'motorway_link', 'trunk_link', 'primary_link', 'secondary_link'}
BRIDGE_PARTS = {'tower', 'anchorage', 'bridge'}        # bridge towers and anchorages mapped as buildings
CITY_BUDGET = 14000                                   # footprints drawn inside the city box

def read(rel):
    if STORE.startswith('http'):
        req = urllib.request.Request(STORE + '/' + rel, headers={'User-Agent': 'bay-layers-prepare/1'})
        return urllib.request.urlopen(req, timeout=300).read()
    return (Path(STORE) / rel).read_bytes()

def product(key):
    """The product's features and its catalogue entry; the bytes are kept in scripts/cache and checked."""
    base = f'{PRODUCTS[key]}/{PLACE}/{DATE}'
    item = json.loads(read(f'{base}/{PLACE}-{DATE}.json'))
    asset = item['assets']['data']
    name = asset['href'].rsplit('/', 1)[-1]
    kept = CACHE / f'{base.replace("/", "_")}_{name}'
    if not kept.exists():
        CACHE.mkdir(parents=True, exist_ok=True); kept.write_bytes(read(f'{base}/{name}'))
    data = kept.read_bytes()
    want = asset.get('file:checksum', '')               # a multihash: 1220 then the sha256
    got = '1220' + hashlib.sha256(data).hexdigest()
    if want and want != got: raise SystemExit(f'{base}/{name}: checksum {got} is not the catalogue\'s {want}')
    return json.loads(gzip.decompress(data))['features'], item, f'{base}/{name}'

def in_city(c): return SF[0] <= c[0] <= SF[2] and SF[1] <= c[1] <= SF[3]

def simplify(points, eps=.000014):
    """Douglas-Peucker on an open ring."""
    if len(points) < 3: return points
    (x0, y0), (x1, y1) = points[0], points[-1]; vx, vy = x1 - x0, y1 - y0; norm = math.hypot(vx, vy) or 1
    dist = [abs(vx * (p[1] - y0) - vy * (p[0] - x0)) / norm for p in points]
    i = max(range(len(points)), key=dist.__getitem__)
    if dist[i] > eps: return simplify(points[:i + 1], eps)[:-1] + simplify(points[i:], eps)
    return [points[0], points[-1]]

# ---- buildings ----------------------------------------------------------------------------------------------
features, b_item, b_rel = product('buildings')
city, region, by_source = {}, {}, {}
for f in features:
    q = f['properties']; h = q.get('height_m')
    if h is None or not math.isfinite(h): continue
    if q.get('kind') in BRIDGE_PARTS: continue         # the page draws its own bridges
    ring = f['geometry']['coordinates'][0]
    ring = ring[:-1] if ring[0] == ring[-1] else ring
    half = len(ring) // 2                               # simplify as two open halves so a closed ring keeps its shape
    ring = simplify(ring[:half + 1])[:-1] + simplify(ring[half:] + ring[:1])[:-1] if len(ring) > 4 else ring
    if len(ring) < 3: continue
    if len(ring) > 32: ring = ring[::math.ceil(len(ring) / 32)]
    c = [round(sum(p[0] for p in ring) / len(ring), 6), round(sum(p[1] for p in ring) / len(ring), 6)]
    if not (W < c[0] < E and S < c[1] < N): continue
    b = {'id': f['id'], 'c': c, 'h': round(max(3, min(330, h)), 1), 'p': ring, 'heightSource': q.get('height_source')}
    if in_city(c): city.setdefault((math.floor((c[0] + 122.52) * 1000), math.floor((c[1] - 37.70) * 1000)), []).append(b)
    else: region.setdefault((int((c[0] + 122.65) * 800), int((c[1] - 37.67) * 800)), []).append(b)
for bins in (city, region):
    for bucket in bins.values(): bucket.sort(key=lambda b: (-b['h'], b['id']))
# the city keeps the tallest few of each thousandth-of-a-degree cell, as many a cell as the budget allows
per_cell = max((n for n in range(1, 13) if sum(min(n, len(v)) for v in city.values()) <= CITY_BUDGET), default=1)
chosen_city = [b for v in city.values() for b in v[:per_cell]]
# what is left of the budget goes to the tallest buildings not yet drawn, so the towers stand together downtown
rest = sorted((b for v in city.values() for b in v[per_cell:]), key=lambda b: (-b['h'], b['id']))
chosen_city += rest[:max(0, CITY_BUDGET - len(chosen_city))]
chosen_region = [b for v in region.values() for b in v[:1]]     # outside it, the tallest of each coarser cell
chosen = sorted(chosen_city, key=lambda b: b['id']) + sorted(chosen_region, key=lambda b: b['id'])
for b in chosen: by_source[b['heightSource']] = by_source.get(b['heightSource'], 0) + 1
(OUT / 'buildings.json').write_text(json.dumps(chosen, separators=(',', ':')))

# ---- roads --------------------------------------------------------------------------------------------------
features, r_item, r_rel = product('roads')
roads, streets = [], []
for f in features:
    q = f['properties']
    if q.get('class') not in ROAD_CLASSES: continue
    p = f['geometry']['coordinates']
    if len(p) < 2: continue
    roads.append({'p': p, 'major': q['class'] in MAJOR, 'id': f['id'], 'name': q.get('name')})
    if all(in_city(v) for v in p): streets.append(p)   # the page draws the city's streets from streets.json
(OUT / 'streets.json').write_text(json.dumps(streets, separators=(',', ':')))

def credit(item, rel):
    q = item['properties']
    return {'store': 'https://data.earthlight.cloud', 'product': rel, 'made': (q.get('created') or q.get('datetime') or '')[:10],
            'checksum': item['assets']['data'].get('file:checksum')}
source = {'url': 'https://www.openstreetmap.org/copyright', 'license': 'ODbL 1.0', 'warehouse': credit(r_item, r_rel),
          'buildings': credit(b_item, b_rel), 'buildingCount': len(chosen_region),
          'note': 'Roads are OpenStreetMap centrelines of the classes residential and above, not live traffic. '
                  'Footprints outside the city box are sampled: the tallest of each coarse cell.'}
body = json.dumps({'roads': roads, 'source': source}, separators=(',', ':')).encode()
(OUT / 'regional.json').write_bytes(body); (OUT / 'regional.json.gz').write_bytes(gzip.compress(body, mtime=0))

# ---- the source list: replace the entries these two products supersede, keep every other as it is ------------
path = OUT / 'sources.json'; m = json.loads(path.read_text())
m.update({'raw_building_count': sum(len(v) for v in city.values()) + sum(len(v) for v in region.values()),
          'rendered_building_count': len(chosen), 'regional_building_count': len(chosen_region),
          'street_segments': len(streets), 'regional_road_features': len(roads), 'built_layers_retrieved': DATE})
gone = {'sf-buildings', 'sf-streets', 'osm-regional', 'warehouse-buildings', 'warehouse-roads'}
m['sources'] = [s for s in m['sources'] if s['id'] not in gone] + [
    {'id': 'warehouse-buildings', 'title': 'Building outlines with heights, from the esimv1 data warehouse',
     'url': f'https://data.earthlight.cloud/{b_rel.rsplit("/", 1)[0]}/{PLACE}-{DATE}.json', 'kind': 'observed_derived',
     'license': 'ODbL 1.0 (OpenStreetMap outlines); San Francisco heights PDDL; Microsoft estimates CDLA Permissive 2.0',
     'attribution': '© OpenStreetMap contributors; City and County of San Francisco; Microsoft Global ML Building Footprints',
     'height_sources_drawn': by_source,
     'notes': f'OpenStreetMap outlines over the whole slice. A height is the city\'s 2010 lidar median for the footprint at '
              f'the same place (survey), the map\'s own tag, Microsoft\'s estimate (ml), or a guess from neighbours or from kind '
              f'and size. Drawn: the tallest {per_cell} of each thousandth-of-a-degree cell in the city and then the tallest of the rest up to '
              f'{CITY_BUDGET:,}, and the tallest one of each coarser cell outside it. Simplified outlines; not a census of buildings.'},
    {'id': 'warehouse-roads', 'title': 'OpenStreetMap roads, from the esimv1 data warehouse',
     'url': f'https://data.earthlight.cloud/{r_rel.rsplit("/", 1)[0]}/{PLACE}-{DATE}.json', 'kind': 'observed_derived',
     'license': 'ODbL 1.0', 'attribution': '© OpenStreetMap contributors',
     'notes': 'Centrelines of the classes residential and above over the whole slice, the city included. Not road traffic.'}]
path.write_text(json.dumps(m, indent=2))
print(json.dumps({'store': STORE, 'buildings_read': m['raw_building_count'], 'city_drawn': len(chosen_city), 'per_cell': per_cell,
                  'region_drawn': len(chosen_region), 'height_sources_drawn': by_source, 'roads': len(roads),
                  'major': sum(r['major'] for r in roads), 'city_streets': len(streets),
                  'bytes': {n: (OUT / n).stat().st_size for n in ('buildings.json', 'streets.json', 'regional.json.gz')}}, indent=1))
