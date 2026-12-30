import json,os,sys,subprocess,math,re
from shapely.geometry import shape,Point,mapping
from shapely.ops import unary_union
from qinfo import qinfo
os.makedirs('cst',exist_ok=True)
CL=json.load(open('citylist.json'))
def km2(g):
  b=g.bounds;return g.area*111.32*111.32*math.cos(math.radians((b[1]+b[3])/2))
def pt(co):
  m=re.match(r'Point\(([-\d.eE]+) ([-\d.eE]+)\)',co or '');return (float(m.group(1)),float(m.group(2))) if m else None
todo=[]
for cid,v in CL.items():
  for x in v:
    f='ovc/%s.geojson'%x['gid']
    if os.path.exists(f) and (not os.path.exists('cst/%s.json'%x['gid']) or '-f' in sys.argv):todo.append((cid,x))
# gather QIDs needing info
need=[]
for cid,x in todo:
  g=json.load(open('ovc/%s.geojson'%x['gid']));c=json.load(open('wdc/%s.json'%x['gid']))
  known={k['osm'] for k in c.get('kids',[]) if k.get('osm')}
  for f in g['features']:
    rid=f['id'].split('/')[1];q=f['properties'].get('wikidata')
    if rid not in known and q:need.append(q)
QI=qinfo(need)
for cid,x in todo:
  gid=x['gid'];g=json.load(open('ovc/%s.geojson'%gid));c=json.load(open('wdc/%s.json'%gid))
  byosm={k['osm']:k for k in c.get('kids',[]) if k.get('osm')}
  outline=None;kids=[]
  for f in g['features']:
    rid=f['id'].split('/')[1];p=f['properties']
    try:
      geom=shape(f['geometry']).buffer(0)
    except Exception:continue
    if geom.is_empty:continue
    if rid==c.get('osm') or (p.get('wikidata')==c['q'] and rid not in byosm):outline=geom;continue
    k=byosm.get(rid)
    if not k and p.get('wikidata') and QI.get(p['wikidata']):
      k=dict(QI[p['wikidata']]);k['q']=p['wikidata']
    k=dict(k or {})
    k['n']=k.get('n') or p.get('name:en') or p.get('name') or ''
    if not k.get('pop') and p.get('population'):
      try:k['pop']=float(re.sub(r'[^\d.]','',p['population']))
      except Exception:pass
    kids.append((k,geom))
  if outline is not None:
    keep=[]
    for k,geom in kids:
      inter=geom.intersection(outline)
      if geom.area>0 and inter.area/geom.area>.5:keep.append((k,inter.buffer(0)))
    kids=keep
  # nested levels can overlap (a borough and its wards); keep the level that tiles best
  kids=[kv for kv in kids if not kv[1].is_empty]
  if len(kids)<3:print(cid,x['n'],'too few',len(kids));continue
  # drop units mostly covered by another (keep the larger set of smaller pieces)
  kids.sort(key=lambda kv:-kv[1].area)
  final=[]
  for k,geom in kids:
    if any(geom.intersection(o).area/geom.area>.6 for _,o in final):continue
    final.append((k,geom))
  kids=final
  ll=pt(c.get('co')) or (x['lon'],x['lat'])
  seat=None
  for i,(k,geom) in enumerate(kids):
    if geom.buffer(1e-4).contains(Point(ll)):seat=i;break
  pops=[float(k['pop']) if k.get('pop') else 0 for k,_ in kids]
  top=max(range(len(kids)),key=lambda i:pops[i]) if sum(1 for p in pops if p)>=max(2,len(kids)*.5) else None
  feats=[{'type':'Feature','properties':{'i':i},'geometry':mapping(geom)} for i,(k,geom) in enumerate(kids)]
  if outline is not None:feats.append({'type':'Feature','properties':{'i':-1},'geometry':mapping(outline)})
  area=km2(unary_union([gg for _,gg in kids]))
  tmp='tmp_city.json';json.dump({'type':'FeatureCollection','features':feats},open(tmp,'w'))
  iv=max(8,int(math.sqrt(area)*1000/450))
  for _ in range(4):
    subprocess.run(['npx','mapshaper','-i',tmp,'-simplify','interval=%d'%iv,'keep-shapes','-o','tmp_city_t.json','format=topojson','quantization=60000','force'],capture_output=True)
    if os.path.getsize('tmp_city_t.json')<160000:break
    iv=int(iv*1.8)
  topo=json.load(open('tmp_city_t.json'))
  def slim(k):
    o={'n':k.get('n'),'q':k.get('q'),'d':k.get('d'),'wt':k.get('wt'),'off':k.get('off'),'pop':int(float(k['pop'])) if k.get('pop') else None,'img':k.get('img'),'heads':k.get('heads') or []}
    return o
  out=slim(c);out['ll']=[round(ll[0],4),round(ll[1],4)];out['topo']=topo
  if not out['pop'] and x.get('pop'):out['pop']=x['pop']
  out['n']=x['n'] if not c.get('n') else c['n']
  out['kids']=[slim(k) for k,_ in kids];out['seat']=seat;out['top']=top
  json.dump(out,open('cst/%s.json'%gid,'w'),ensure_ascii=False)
  print(cid,out['n'],len(kids),'seat',seat,'top',top,os.path.getsize('tmp_city_t.json')//1024,'KB',flush=True)
