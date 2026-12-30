import json,os,sys,re,unicodedata,math,subprocess,difflib
import shapely
from shapely.geometry import shape,Point
from shapely.strtree import STRtree
C={c['id']:c for c in json.load(open('../../countries.json'))}
OUT='st';os.makedirs(OUT,exist_ok=True);os.makedirs('info',exist_ok=True)
def norm(s):
  s=unicodedata.normalize('NFKD',s or '').encode('ascii','ignore').decode().lower()
  s=re.sub(r"\b(province|provincia|region|regione|state|estado|department|departement|county|oblast|district|governorate|prefecture|municipality|municipio|city|of|the|de|du|la|le|el|krai|kray|republic|voivodeship|canton|parish|division|autonomous|special|capital|territory|metropolitan|urban|rural|island|islands)\b",' ',s)
  return re.sub(r'[^a-z0-9]+','',s)
# GeoNames places by ISO2
GN={}
for line in open('gn/cities1000.txt',encoding='utf8'):
  f=line.rstrip('\n').split('\t')
  GN.setdefault(f[8],[]).append((f[1],float(f[5]),float(f[4]),f[7],int(f[14] or 0),int(f[0])))
def load(c,L):
  f='raw/%s_%d.geojson'%(c,L)
  if not os.path.exists(f):return None
  d=json.load(open(f));out=[]
  for ft in d['features']:
    try:
      g=shape(ft['geometry'])
      if not g.is_valid:g=g.buffer(0)
      if g.is_empty:continue
      out.append((ft['properties'].get('shapeName') or '',g))
    except Exception:pass
  return out
def assign(units,pts):
  """index of unit containing each point (or -1)"""
  tree=STRtree([g for _,g in units]);res=[-1]*len(pts)
  if not pts:return res
  P=[Point(p) for p in pts]
  a,b=tree.query(P,predicate='within')
  for i,j in zip(a,b):
    if res[i]<0:res[i]=int(j)
  return res
def ms(fc,interval,q,out):
  tmp='./tmp_in.json'
  json.dump(fc,open(tmp,'w'))
  r=subprocess.run(['npx','mapshaper','-i',tmp,'-simplify','interval=%d'%max(20,interval),'keep-shapes','-o',out,'format=topojson','quantization=%d'%q,'force'],capture_output=True,text=True,cwd='.')
  if r.returncode:print(r.stderr[-500:])
def km2(g):
  b=g.bounds;lat=(b[1]+b[3])/2
  return g.area*111.32*111.32*math.cos(math.radians(lat))
def pick(units,stats,wdl,lvl):
  """match each unit to a Wikidata item"""
  items=[x for x in wdl if x.get('n')]
  coords=[];ci=[]
  for k,x in enumerate(items):
    m=re.match(r'Point\(([-\d.eE]+) ([-\d.eE]+)\)',x.get('co') or '')
    if m:coords.append((float(m.group(1)),float(m.group(2))));ci.append(k)
  inside=assign(units,coords);cand={}
  for k,u in zip(ci,inside):
    if u>=0:cand.setdefault(u,[]).append(items[k])
  byname={}
  for x in items:byname.setdefault(norm(x['n']),[]).append(x)
  res=[]
  for i,(nm,g) in enumerate(units):
    n=norm(nm);best=None;bs=0
    for x in cand.get(i,[]):
      s=difflib.SequenceMatcher(None,n,norm(x['n'])).ratio()+(.3 if x.get('lvl')==lvl else 0)
      if s>bs:best,bs=x,s
    if bs<.75 and n in byname:best=byname[n][0];bs=1
    if best and bs<.55:best=None
    res.append(best)
  return res
def place(p):return [p[0],round(p[1],4),round(p[2],4),p[4],p[5]] if p else None
def stats(units,places,owner,umb=False):
  S=[{'pop':0,'seat':None,'top':None,'pl':[]} for _ in units]
  for p,u in zip(places,owner):
    if u<0:continue
    s=S[u];s['pop']+=p[4];s['pl'].append(p)
  # an umbrella city (e.g. Mexico City inside the Cuauhtemoc borough) is counted once for one small unit: drop it from that unit's sum
  if umb and len(S)>=4:
    for i,s in enumerate(S):
      if not s['pl']:continue
      big=max(s['pl'],key=lambda p:p[4]);rest=s['pop']-big[4]
      others=sorted((x['pop'] for j,x in enumerate(S) if j!=i),reverse=True)
      if big[4]>=1e6 and big[4]>4*others[0] and big[4]>1.5*rest and norm(big[0])!=norm(units[i][0]) and norm(big[0]) not in norm(units[i][0]):
        print('  umbrella',units[i][0],'<-',big[0],big[4]);s['pop']=rest;s['umb']=big
  return S
def seat_of(pl,codes):
  c=[p for p in pl if p[3] in codes]
  return max(c,key=lambda p:p[4]) if c else None
USEWD=[True]
TYPES={}
for L in (1,2):
  for x in json.load(open('meta%d.json'%L)):TYPES[(x['boundaryISO'],L)]=x['boundaryCanonical']
LV={'ITA':(2,3),'GRC':(2,3),'SVN':(2,0),'AZE':(2,0)}
def run(c):
  iso='XKX' if c=='UNK' else c
  A,B=LV.get(c,(1,2))
  u1=load(iso,A)
  if not u1:print(c,'no adm1');return
  wd=json.load(open('wd/%s.json'%c)) if os.path.exists('wd/%s.json'%c) else {'l1':[],'l2':[]}
  for x in wd['l1']:x['lvl']=1
  for x in wd['l2']:x['lvl']=2
  W=wd['l1']+wd['l2']
  places=GN.get('XK' if c=='UNK' else C[c]['c2'].upper(),[])
  pts=[(p[1],p[2]) for p in places]
  cap=max([p for p in places if p[3]=='PPLC'],key=lambda p:p[4],default=None)
  o1=assign(u1,pts);S1=stats(u1,places,o1)
  m1=pick(u1,S1,W,1)
  USEWD[0]=sum(1 for m in m1 if m and m.get('pop'))>=.8*len(m1)
  size=math.sqrt(sum(km2(g) for _,g in u1))
  info={}
  def entry(i,nm,g,s,m,seatcodes):
    seat=seat_of(s['pl'],seatcodes);top=max(s['pl'],key=lambda p:p[4],default=None)
    pop=int(float(m['pop'])) if m and m.get('pop') and USEWD[0] else s['pop']
    if m:info[m['q']]={k:m.get(k) for k in ['n','d','img','wt','off','leg','cap','hst','heads','pop']}
    rp=g.representative_point()
    return {'n':(m['n'] if m and norm(m['n'])==norm(nm) else nm) or (m and m['n']) or '','q':m['q'] if m else None,'pop':pop,
            'seat':place(seat),'top':place(top),'c':[round(rp.x,4),round(rp.y,4)]}
  P1=[entry(i,nm,g,S1[i],m1[i],('PPLA','PPLC')) for i,(nm,g) in enumerate(u1)]
  fc={'type':'FeatureCollection','features':[{'type':'Feature','properties':{'i':i},'geometry':shapely.geometry.mapping(g)} for i,(nm,g) in enumerate(u1)]}
  ms(fc,int(size*1000/700),20000,'%s/%s-1.json'%(OUT,c))
  meta={'cap':place(cap),'u1':P1,'has2':False,'t1':TYPES.get((iso,1),''),'t2':TYPES.get((iso,2),'')}
  wd1=USEWD[0]
  u2=load(iso,B) if B else None
  if u2 and len(u2)>len(u1):
    par=assign(u1,[(g.representative_point().x,g.representative_point().y) for _,g in u2])
    o2=assign(u2,pts);S2=stats(u2,places,o2,True);m2=pick(u2,S2,W,2)
    USEWD[0]=sum(1 for m in m2 if m and m.get('pop'))>=.8*len(m2)
    P2=[entry(i,nm,g,S2[i],m2[i],('PPLA2','PPLA','PPLC')) for i,(nm,g) in enumerate(u2)]
    for i,p in enumerate(P2):p['par']=par[i]
    for j,p in enumerate(P1):
      if not (m1[j] and m1[j].get('pop') and wd1):
        t=sum(x['pop'] for x in P2 if x['par']==j)
        if t>0:p['pop']=t
    med=sorted(math.sqrt(km2(g)) for _,g in u1)[len(u1)//2]
    fc={'type':'FeatureCollection','features':[{'type':'Feature','properties':{'i':i},'geometry':shapely.geometry.mapping(g)} for i,(nm,g) in enumerate(u2)]}
    iv=int(med*1000/900);out2='%s/%s-2.json'%(OUT,c)
    for _ in range(5):
      ms(fc,iv,100000,out2)
      if os.path.getsize(out2)<450000:break
      iv=int(iv*1.8)
    meta['u2']=P2;meta['has2']=True
  json.dump(meta,open('%s/%s-m.json'%(OUT,c),'w'),ensure_ascii=False,separators=(',',':'))
  json.dump(info,open('info/%s.json'%c,'w'),ensure_ascii=False)
  for x in places:pass
  s1=os.path.getsize('%s/%s-1.json'%(OUT,c));s2=os.path.getsize('%s/%s-2.json'%(OUT,c)) if meta['has2'] else 0
  print(c,len(u1),len(meta.get('u2',[])),'matched',sum(1 for p in P1 if p['q']),sum(1 for p in meta.get('u2',[]) if p['q']),'KB',s1//1024,s2//1024,flush=True)
os.makedirs('info',exist_ok=True)
for c in sys.argv[1:] or C:run(c)
