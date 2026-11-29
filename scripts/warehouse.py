"""Read a product of the data warehouse (https://data.earthlight.cloud, made with github.com/anselm/esimv1-data).

The warehouse holds this model's window as the place `san-francisco-bay`. A product there is never changed once
made, so a collection and a date fix the bytes; they are kept in scripts/cache and checked against the checksum in
the product's catalogue entry. ESIM_DATA_STORE may name another copy of the store, a folder or an address.
Standard library only.
"""
import gzip, hashlib, json, os, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]; CACHE = ROOT / 'scripts/cache/warehouse'; OUT = ROOT / 'dist/assets'
STORE = os.environ.get('ESIM_DATA_STORE', 'https://data.earthlight.cloud').rstrip('/')
PUBLIC = 'https://data.earthlight.cloud'
PLACE = 'san-francisco-bay'
# what the model reads, each at a fixed date; to take a newer product, change its date here
PRODUCTS = {
    'buildings': ('buildings/massing', '2026-11-29'),
    'roads': ('roads/osm', '2026-11-28'),
    'elevation': ('elevation/noaa-dem-mosaic', '2026-11-29'),
    'streams': ('water/nhdplus-v2', '2026-11-29'),
    'vegetation': ('landcover/marin-fine-scale-vegetation', '2026-11-29'),
    'trees': ('trees/sf-street-trees-2018', '2026-11-29'),
}

def _read(rel):
    if STORE.startswith('http'):
        req = urllib.request.Request(STORE + '/' + rel, headers={'User-Agent': 'bay-layers-prepare/1'})
        return urllib.request.urlopen(req, timeout=300).read()
    return (Path(STORE) / rel).read_bytes()

def product(key):
    """(bytes, credit) of a product; gzip is undone. credit is a small record for the page's source list."""
    coll, date = PRODUCTS[key]; base = f'{coll}/{PLACE}/{date}'
    item = json.loads(_read(f'{base}/{PLACE}-{date}.json'))
    asset = item['assets']['data']; name = asset['href'].rsplit('/', 1)[-1]
    kept = CACHE / f'{base.replace("/", "_")}_{name}'
    if not kept.exists():
        CACHE.mkdir(parents=True, exist_ok=True); kept.write_bytes(_read(f'{base}/{name}'))
    data = kept.read_bytes()
    want = asset.get('file:checksum', ''); got = '1220' + hashlib.sha256(data).hexdigest()   # a multihash: 1220, then the sha256
    if want and want != got: raise SystemExit(f"{base}/{name}: checksum {got} is not the catalogue's {want}")
    credit = {'store': PUBLIC, 'product': f'{base}/{name}', 'entry': f'{PUBLIC}/{base}/{PLACE}-{date}.json', 'made': date, 'checksum': want}
    return (gzip.decompress(data) if name.endswith('.gz') else data), credit

def features(key):
    data, credit = product(key)
    return json.loads(data)['features'], credit

def note_source(ident, credit, **fields):
    """Add the warehouse product to one entry of dist/assets/sources.json, leaving the rest of the entry as it is."""
    path = OUT / 'sources.json'; m = json.loads(path.read_text())
    for s in m['sources']:
        if s['id'] == ident: s['warehouse'] = credit; s.update(fields)
    path.write_text(json.dumps(m, indent=2))
