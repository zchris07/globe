import json,os,sys,re,glob,hashlib,math,unicodedata
from shapely.geometry import shape,Point,mapping
ST='st';OUT='full'
os.makedirs(OUT,exist_ok=True);os.makedirs('need',exist_ok=True)
C={c['id']:c for c in json.load(open('../../countries.json'))}
CIT=json.load(open('../../cities.json'))
CL=json.load(open('citylist.json'))
M2=json.load(open('match2.json')) if os.path.exists('match2.json') else {}
X2=json.load(open('extra_info.json')) if os.path.exists('extra_info.json') else {}
HAVE='--have' in sys.argv
REJ=set(json.load(open('imgreject.json'))) if os.path.exists('imgreject.json') else set()
SEEN=set(json.load(open('rev/reviewed.json')))  # photos someone has looked at (see sheets.py)
def ok(url,w):
  if not url:return False
  p='imgc/%s_%d.jpg'%(hashlib.md5(url.encode()).hexdigest(),w)
  if p in REJ or url in REJ:return False
  if HAVE and p not in SEEN:return False
  return (not HAVE) or os.path.exists(p)
def fn(url):
  if not url:return None
  return url.rsplit('/',1)[1]
KEEP=json.load(open('headkeep.json')) if os.path.exists('headkeep.json') else {}
def heads(hs,faces,q=None):
  out=[]
  if q in KEEP:hs=[h for h in hs if h['q'] in KEEP[q]] or hs
  for h in hs[:3]:
    fi=None
    if h.get('img') and ok(h['img'],120):
      fi=len(faces);faces.append(h['img'])
    out.append([h['n'],h.get('wt'),h.get('party'),fi])
  return out
def clean(s):
  if not s:return None
  return s
def info(I,q,faces,photos,ph=True):
  x=I.get(q) or X2.get(q) or {}
  o={'d':clean(x.get('d')),'wt':x.get('wt'),'off':x.get('off'),'leg':x.get('leg'),'hst':x.get('hst'),'h':heads(x.get('heads') or [],faces,q)}
  if ph and ok(x.get('img'),500):o['im']='p:%d'%len(photos);photos.append(x['img'])
  if not o['h']:del o['h']
  return {k:v for k,v in o.items() if v is not None}
from tnames import TN
def fixn(s):
  if not isinstance(s,str):return s
  if 'Ã' in s or 'Â' in s:
    try:s=s.encode('latin1').decode('utf8')
    except Exception:pass
  if len(s)>3 and s.isupper():s=s.title()
  return s
def fixu(u):
  u['n']=fixn(u.get('n'))
  for k in ('seat','top'):
    if u.get(k):u[k][0]=fixn(u[k][0])
RENAME={('MEX','Distrito Federal'):'Mexico City'}
# areas in a country's boundary file that the app shows as a country of their own
DROP={'CHN':{'Taiwan Province'}}
ids=[]
for c in C:
  f='%s/%s-m.json'%(ST,c)
  if not os.path.exists(f):continue
  m=json.load(open(f));I=json.load(open('info/%s.json'%c))
  faces=[];photos=[];cphotos=[]
  for i,u in enumerate(m['u1']):
    fixu(u)
    if not u['q'] and M2.get('%s/%d'%(c,i)):u['q']=M2['%s/%d'%(c,i)]
    if u['q']:u.update(info(I,u['q'],faces,photos))
    if (c,u['n']) in RENAME:u['n']=RENAME[(c,u['n'])]
    if u['q'] and not u.get('pop'):pass
  if c in TN:m['t1'],m['t2']=TN[c]
  t1=json.load(open('%s/%s-1.json'%(ST,c)));gone=[i for i,u in enumerate(m['u1']) if u['n'] in DROP.get(c,())]
  u2=m.pop('u2',None)
  t2=json.load(open('%s/%s-2.json'%(ST,c))) if u2 is not None else None
  if gone:
    def cut(topo,units,out):
      new={i:n for n,i in enumerate(i for i in range(len(units)) if i not in out)}
      for o in topo['objects'].values():
        o['geometries']=[g for g in o['geometries'] if g['properties']['i'] in new]
        for g in o['geometries']:g['properties']['i']=new[g['properties']['i']]
      return new,[u for i,u in enumerate(units) if i in new]
    if u2:_,u2=cut(t2,u2,{i for i,u in enumerate(u2) if u['par'] in gone})
    new,m['u1']=cut(t1,m['u1'],set(gone))
    for u in u2 or []:u['par']=new.get(u['par'],-1)
  if u2 is not None:
    for u in u2:
      fixu(u)
      if u['q']:u.update(info(I,u['q'],faces,photos,ph=False))
      for k in ('c','q'):u.pop(k,None)
    json.dump({'topo':t2,'u2':u2},open('%s/%s-2.json'%(OUT,c),'w'),ensure_ascii=False,separators=(',',':'))
  for u in m['u1']:u.pop('c',None)
  # cities
  cities={}
  for x in CL.get(c,[]):
    cf='cst/%s.json'%x['gid']
    if not os.path.exists(cf):continue
    cy=json.load(open(cf))
    key=x['key'];cd=CIT.get(c,[])
    if re.match(r'c\d',key) and len(cd)>int(key[1:]) and cd[int(key[1:])]:
      t,bl,hi,fl=cd[int(key[1:])]
      if bl:cy['d']=bl
      if t:cy['wt']=t
      cy.pop('img',None)
      if hi:cy['im']='cs:%s'%key[1:]
    if cy.get('img') and ok(cy['img'],500):cy['im']='cp:%d'%len(cphotos);cphotos.append(cy.pop('img'))
    cy.pop('img',None)
    cy['h']=heads(cy.pop('heads',[]),faces,cy.get('q'))
    for k in cy['kids']:
      if k.get('img') and ok(k['img'],500):k['im']='cp:%d'%len(cphotos);cphotos.append(k.pop('img'))
      k.pop('img',None)
      k['h']=heads(k.pop('heads',[]),faces,k.get('q'))
      for kk in [kk for kk,vv in k.items() if vv in (None,[],'')]:k.pop(kk)
    for kk in [kk for kk,vv in cy.items() if vv in (None,[],'')]:cy.pop(kk)
    cities[x['gid']]=cy
  if cities:
    json.dump(cities,open('%s/%s-c.json'%(OUT,c),'w'),ensure_ascii=False,separators=(',',':'))
    m['cities']={g:1 for g in cities}
  m['sp']={'p':max(1,math.ceil(len(photos)/8)),'cp':max(1,math.ceil(len(cphotos)/8)),'f':max(1,math.ceil(len(faces)/10))}
  json.dump(m,open('%s/%s-m.json'%(OUT,c),'w'),ensure_ascii=False,separators=(',',':'))
  json.dump(t1,open('%s/%s-1.json'%(OUT,c),'w'),separators=(',',':'))
  json.dump({'p':photos,'cp':cphotos,'f':faces},open('need/%s.json'%c,'w'))
  ids.append(c)
json.dump(sorted(ids),open('%s/index.json'%OUT,'w'))
print(len(ids),'countries')
