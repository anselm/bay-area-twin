from pathlib import Path
from urllib.request import Request,urlopen
from urllib.parse import urlencode
import json,concurrent.futures
ROOT=Path(__file__).resolve().parents[1];CACHE=ROOT/'scripts/cache';CACHE.mkdir(exist_ok=True)
# Buildings and streets come from the data warehouse (prepare-from-warehouse.py); only the street trees are fetched here.
tasks=[]
for kind,base,fields,order,pages in [('trees','https://services.arcgis.com/V6ZHFr6zdgNZuVG0/arcgis/rest/services/Street_Trees/FeatureServer/0','TreeID,qSpecies,DBH,Latitude,Longitude','FID',4)]:
    for i in range(pages):
        q={'where':'1=1','geometry':'-122.52,37.70,-122.35,37.82','geometryType':'esriGeometryEnvelope','inSR':4326,'outSR':4326,'outFields':fields,'returnGeometry':'true','returnZ':'false','resultRecordCount':2000,'resultOffset':i*2000,'f':'geojson'}
        tasks.append((base+'/query?'+urlencode(q),CACHE/f'{kind}-{i:02}.geojson'))
def fetch(item):
    url,p=item
    if p.exists():return p.name,len(p.read_bytes()),'cached'
    try:
        b=urlopen(Request(url,headers={'User-Agent':'BayLayers educational prototype'}),timeout=90).read();p.write_bytes(b)
        return p.name,len(b),'ok'
    except Exception as e:return p.name,type(e).__name__,str(e)
with concurrent.futures.ThreadPoolExecutor(4) as pool:
    for r in pool.map(fetch,tasks):print(*r,flush=True)
(CACHE/'feature-urls.json').write_text(json.dumps({p.name:u for u,p in tasks},indent=2))
