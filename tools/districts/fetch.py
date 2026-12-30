# downloads boundaries (geoBoundaries) and places (GeoNames) into raw/ and gn/; files already there are kept
import json,subprocess,os,sys
from concurrent.futures import ThreadPoolExecutor
ids=[c['id'] for c in json.load(open('../../countries.json'))]
iso={i:('XKX' if i=='UNK' else i) for i in ids}
if not sys.argv[1:]:raise SystemExit('usage: python3 fetch.py 1 2 3   (boundary levels to download; 3 is only used for Italy and Greece)')
os.makedirs('raw',exist_ok=True);os.makedirs('gn',exist_ok=True)
UA='globe-app-builder/1.0 (educational map)'
if not os.path.exists('gn/cities1000.txt'):
  subprocess.run(['curl','-sfL','-A',UA,'-o','gn/cities1000.zip','https://download.geonames.org/export/dump/cities1000.zip'],check=True)
  import zipfile;zipfile.ZipFile('gn/cities1000.zip').extract('cities1000.txt','gn')
for L in [int(x) for x in sys.argv[1:]]:
  f='meta%d.json'%L
  if not os.path.exists(f):subprocess.run(['curl','-sfL','-A',UA,'-o',f,'https://www.geoboundaries.org/api/current/gbOpen/ALL/ADM%d/'%L],check=True)
jobs=[]
for L in [int(x) for x in sys.argv[1:]]:
  for x in json.load(open('meta%d.json'%L)):
    if x['boundaryISO'] in iso.values() and (L<3 or x['boundaryISO'] in ('ITA','GRC')):jobs.append((x['boundaryISO'],L,x['simplifiedGeometryGeoJSON']))
def get(j):
  c,L,u=j;f='raw/%s_%d.geojson'%(c,L)
  if os.path.exists(f) and os.path.getsize(f)>200:return
  for a in range(4):
    r=subprocess.run(['curl','-sL','--max-time','600','-A','globe-app-builder/1.0 (educational map)','-o',f,'-w','%{http_code}',u],capture_output=True,text=True)
    if r.stdout=='200':return
  print('FAIL',c,L,r.stdout,flush=True)
with ThreadPoolExecutor(4) as ex:list(ex.map(get,jobs))
print('done',len(jobs),flush=True)
