"""Cut the ground, the streams, the vegetation and the street trees of the Bay slice from the data warehouse.

Four products of https://data.earthlight.cloud, at the fixed dates in warehouse.py:

  elevation/noaa-dem-mosaic               NOAA NCEI's land and sea-floor mosaic, a 513 x 513 float GeoTIFF
  water/nhdplus-v2                        EPA's NHDPlus V2 flowlines
  landcover/marin-fine-scale-vegetation   the Marin fine scale vegetation map's patches
  trees/sf-street-trees-2018              San Francisco's street trees, a copy last edited in 2018

Writes dist/assets/elevation.f32, hydrography.geojson(.gz), vegetation.json(.gz), trees.json and updates the
numbers and source entries in sources.json. Needs Pillow and numpy (to read the GeoTIFF and to rasterise the
vegetation). Nothing but the warehouse is asked; run `node scripts/prepare-geometry.mjs` afterwards.
"""
import gzip, io, json
from PIL import Image, ImageDraw
import numpy as np
from warehouse import OUT, PUBLIC, features, note_source, product

# ---- ground: keep the 513-square grid as observed; rendering chooses its own coarser mesh ----------------------
tif, e_credit = product('elevation')
a = np.asarray(Image.open(io.BytesIO(tif)), dtype=np.float32)
assert a.shape == (513, 513) and -1000 < float(np.min(a)) < 0 and float(np.max(a)) > 300
a.astype('<f4').tofile(OUT / 'elevation.f32')
note_source('noaa', e_credit)

# ---- streams: reaches that are a stream or river (ftype 460), as mapped; not observed water or flow -----------
feats, s_credit = features('streams')
streams = [{'type': 'Feature', 'id': f['id'], 'geometry': f['geometry'],
            'properties': {k: f['properties'].get(k) for k in ('comid', 'gnis_name', 'streamorder', 'ftype')}}
           for f in feats if f['properties'].get('ftype') in (460, 'StreamRiver')]
body = json.dumps({'type': 'FeatureCollection', 'features': streams, 'source': {
    'url': s_credit['entry'], 'warehouse': s_credit, 'dataset': 'EPA WATERS NHDPlus V2, medium resolution',
    'note': 'Mapped stream centerlines, including intermittent streams; not observed water or discharge.'}}, separators=(',', ':')).encode()
(OUT / 'hydrography.geojson').write_bytes(body); (OUT / 'hydrography.geojson.gz').write_bytes(gzip.compress(body, mtime=0))
note_source('nhdplus', s_credit)

# ---- vegetation: the patches rasterised to a 512 grid. Class 1 woodland, 2 scrub, 3 herbaceous. A point is a ----
# ---- sampled patch, not a tree; the renderer adds a fixed jitter. ------------------------------------------------
feats, v_credit = features('vegetation')
feats.sort(key=lambda f: int(f['id'].rsplit(':', 1)[1]))      # the map's own row order: where generalised outlines overlap, the later row is drawn on top
n = 512; im = Image.new('L', (n, n)); height = Image.new('L', (n, n)); counts = {}
for f in feats:
    p = f['properties']; name = (p.get('LIFEFORM_18') or '').lower(); counts[name] = counts.get(name, 0) + 1
    if any(t in name for t in ['forest', 'woodland', 'tree']): kind = 1
    elif any(t in name for t in ['shrub', 'scrub', 'chaparral']): kind = 2
    elif any(t in name for t in ['herbaceous', 'grass']): kind = 3
    else: kind = 0
    g = f['geometry']; polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
    h = max(0, min(255, round((p.get('STAND_HT_MN_19') or 0) * .3048 * 4)))          # feet to quarter-metres
    for poly in polys:
        for i, ring in enumerate(poly):
            pts = [((x + 122.65) / .38 * n, (37.95 - y) / .28 * n) for x, y, *_ in ring]
            if len(pts) > 2:
                ImageDraw.Draw(im).polygon(pts, fill=kind if i == 0 else 0); ImageDraw.Draw(height).polygon(pts, fill=h if i == 0 else 0)
land = im.tobytes(); heights = height.tobytes()
points = [[i, j, land[j * n + i], heights[j * n + i]] for j in range(n) for i in range(n) if land[j * n + i]]
body = json.dumps({'grid': n, 'bounds': [-122.65, 37.67, -122.27, 37.95], 'points': points, 'source': {
    'url': v_credit['entry'], 'warehouse': v_credit, 'polygonCount': len(feats), 'lifeformCounts': counts, 'landscapeYear': 2018, 'lidarYear': 2019,
    'license': 'CC BY 4.0',
    'note': '512-cell rasterization of generalized mapped polygons; point positions are display samples, not surveyed trees. Heights resampled from polygon mean stand height.'}}, separators=(',', ':')).encode()
(OUT / 'vegetation.json').write_bytes(body); (OUT / 'vegetation.json.gz').write_bytes(gzip.compress(body, mtime=0))
note_source('marin-vegetation', v_credit, license='CC BY 4.0')

# ---- street trees: 8,000 of the inventory, taken as runs of forty consecutive tree numbers, every ninth run or
# ---- so. The city numbered its trees street by street, so a run is a stretch of one street and the page shows
# ---- tree-lined streets as lines of trees, spread over the whole city. -------------------------------------------
feats, t_credit = features('trees')
feats = sorted((f for f in feats if f['geometry'] and f['geometry']['type'] == 'Point'), key=lambda f: (f['properties'].get('TreeID') or 0, f['id']))
RUN = 40; runs = [feats[i:i + RUN] for i in range(0, len(feats), RUN)]; want = 8000 // RUN
chosen = [f for k in range(want) for f in runs[int(k * len(runs) / want)]] if len(runs) > want else feats
trees = [[f['geometry']['coordinates'][0], f['geometry']['coordinates'][1], f['properties'].get('DBH') or 10] for f in chosen]
(OUT / 'trees.json').write_text(json.dumps(trees, separators=(',', ':')))
note_source('sf-trees', t_credit, title='SF municipal street-tree inventory (a public copy last edited 2018)',
            notes=f'{len(trees):,} of the {len(feats):,} mapped street trees in the inventory, taken as runs of forty consecutive tree numbers (stretches of a street), every ninth run or so. Not all trees, not a current inventory, crown sizes stylized.')

path = OUT / 'sources.json'; m = json.loads(path.read_text())
m.update({'height_min_m': float(a.min()), 'height_max_m': float(a.max()), 'mapped_street_trees': len(trees), 'vegetation_display_patches': len(points)})
path.write_text(json.dumps(m, indent=2))
print(json.dumps({'grid': a.shape, 'range_m': [float(a.min()), float(a.max())], 'streams': len(streams), 'vegetation_patches': len(points),
                  'vegetation_polygons': len(feats) and len(points) and counts and sum(counts.values()), 'trees': len(trees), 'trees_in_inventory': len(feats)}, indent=1))
