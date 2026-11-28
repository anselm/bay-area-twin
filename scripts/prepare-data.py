from pathlib import Path
import json, math, hashlib
from PIL import Image
import numpy as np

ROOT=Path(__file__).resolve().parents[1];CACHE=ROOT/'scripts/cache';OUT=ROOT/'dist/assets';OUT.mkdir(exist_ok=True)
a=np.asarray(Image.open(CACHE/'elevation.tiff'),dtype=np.float32)
assert a.shape==(513,513) and -1000<float(np.min(a))<0 and float(np.max(a))>300
# Keep the 513-square observed grid; rendering chooses its own coarser mesh.
a.astype('<f4').tofile(OUT/'elevation.f32')
trees=[];tree_ids=set()
for f in sorted(CACHE.glob('trees-*.geojson')):
    for t in json.loads(f.read_text()).get('features',[]):
        prop=t['properties'];key=prop.get('TreeID')
        if key in tree_ids:continue
        tree_ids.add(key);c=t['geometry']['coordinates']
        trees.append([round(c[0],6),round(c[1],6),prop.get('DBH') or 10])
(OUT/'trees.json').write_text(json.dumps(trees,separators=(',',':')))
# Buildings and streets are cut from the data warehouse by prepare-from-warehouse.py, which also keeps their entries
# in sources.json. Only the numbers this script measures are updated there; every source record is left as it is.
path=OUT/'sources.json';manifest=json.loads(path.read_text())
manifest.update({'height_min_m':float(a.min()),'height_max_m':float(a.max()),'mapped_street_trees':len(trees)})
path.write_text(json.dumps(manifest,indent=2))
print(json.dumps({'grid':a.shape,'range_m':[float(a.min()),float(a.max())],'trees':len(trees)},indent=2))
