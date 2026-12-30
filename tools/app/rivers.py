# Links each country's rivers to the stretches that carry on into bordering countries, and tidies river names.
# Usage: python3 rivers.py <Natural Earth 10m rivers_lake_centerlines geojson>
# Adds to geo.json: nb (bordering countries) and, per river, the pieces of rivers.json to draw.
import json,sys,math
from collections import defaultdict
from shapely.geometry import shape,LineString
from shapely.ops import unary_union
D='../../';G=json.load(open(D+'geo.json'));R=json.load(open(D+'rivers.json'));W=json.load(open(D+'world.json'))
F=json.load(open(sys.argv[1]))['features']
# the same river under the name used across the border
SAME=[['Ertis','Irtysh'],['Tigris','Dicle'],['Blue Nile','Abay'],['Dnieper','Dnepre'],['Setit','Tekeze','Atbara'],['Jubba','Genale'],
 ['Corantijn','Courantyne'],['Benue','Bénoué'],['Rhein','Rhine'],['Brahmaputra','Dihang','Damqogkanbab'],['Indus','Shiquan'],['Chixoy','Rio Salinas'],
 ['Cubango','Okavango'],['Firat','Al Furat','Euphrates'],['Panj','Amu  Darya'],['Shebele','Shabeelle'],['Mountain Nile','Albert Nile'],['Bafing','Sénégal']]
LABEL={'Rhein':'Rhine','Glma':'Glomma','Chirrip del Atlntico':'Chirripó','Ro Grande de Matagalpa':'Río Grande de Matagalpa','Santa Mara':'Santa María','Ula':'Ulúa',
 'Kiz?lirmak':'Kızılırmak','Skelleftelven':'Skellefte','Dalälven':'Dal','Sapt':'Sapt Koshi','Ghäghara':'Ghaghara','Mamas':'Manas','Sio':'Sió','Maas':'Meuse','Schelde':'Scheldt',
 'Drau':'Drava','Ertis':'Irtysh','Firat':'Euphrates','Al Furat':'Euphrates','Zapadnaya Dvina':'Daugava','Vilija':'Neris','Mures':'Mureș','Syr  Darya':'Syr Darya','Amu  Darya':'Amu Darya',
 'Bajang':'Rajang','Oued Sebou':'Sebou','Red':'Red River','Grande':'Río Grande','Negro':'Río Negro','Kemijoki':'Kemi'}
def thin(l):
  o=[];last=None
  for p in l:
    q=[round(p[0],2),round(p[1],2)]
    if not last or abs(q[0]-last[0])+abs(q[1]-last[1])>=.04:o.append(q);last=q
  o.append([round(l[-1][0],2),round(l[-1][1],2)]);return o
for n in {x for s in SAME for x in s if x not in R}:
  L=[]
  for f in F:
    p=f['properties'];g=f['geometry']
    if g and p.get('featurecla')=='River' and (p.get('name_en') or p.get('name') or '').strip()==n:L+=[g['coordinates']] if g['type']=='LineString' else g['coordinates']
  R[n]=[thin(l) for l in L];print('added',n,len(L))
# Natural Earth labels the Snake as Columbia and the Paraguay as Paraná
R['Columbia']=[l for l in R['Columbia'] if not (l[0][0]>-119 and l[0][1]<47 and l[-1]!=[-122.15,45.59])]
if 'Paraguay' not in R:
  R['Paraguay']=[l for l in R['Paraná'] if l[0][0]<-55 and l[0][1]>-15];R['Paraná']=[l for l in R['Paraná'] if l not in R['Paraguay']]
G['PRY']['rv']=[['Paraná','Paraná'],['Paraguay','Paraguay']]
# stretches through lakes and reservoirs are separate in the source; without them the rivers have holes
for n in R:
  L=[]
  for f in F:
    p=f['properties'];g=f['geometry']
    if g and p.get('featurecla')=='Lake Centerline' and (p.get('name_en') or p.get('name') or '').strip()==n:L+=[g['coordinates']] if g['type']=='LineString' else g['coordinates']
  L=[thin(l) for l in L];R[n]=[l for l in L if l not in R[n]]+R[n]
# country shapes and borders from world.json
sx,sy=W['transform']['scale'];tx,ty=W['transform']['translate'];A=[]
for a in W['arcs']:
  x=y=0;o=[]
  for d in a:x+=d[0];y+=d[1];o.append((x*sx+tx,y*sy+ty))
  A.append(o)
def ring(r):
  o=[]
  for i in r:
    a=A[i] if i>=0 else A[~i][::-1];o+=a[1:] if o else a
  return o
S=defaultdict(list);use=defaultdict(set)
for g in W['objects']['countries']['geometries']:
  P=[g['arcs']] if g['type']=='Polygon' else g['arcs'] if g['type']=='MultiPolygon' else []
  for p in P:
    S[g['id']].append(shape({'type':'Polygon','coordinates':[ring(r) for r in p]}).buffer(0))
    for r in p:
      for i in r:use[i if i>=0 else ~i].add(g['id'])
S={k:unary_union(v) for k,v in S.items()};NB=defaultdict(set)
for s in use.values():
  for a in s:NB[a]|=s-{a}
GAP=.45 # degrees: gaps in the source (lakes, dropped slivers) that still count as one river
for c,v in G.items():
  v.pop('nb',None)
  if not v.get('rv') or c not in S:continue
  own=S[c];zone=unary_union([own]+[S[n] for n in NB[c]]);names=[r[0] for r in v['rv']]
  for r in v['rv']:
    raw=r[0];r[1]=LABEL.get(raw,r[1])
    fam=[raw]+[n for s in SAME if raw in s for n in s if n!=raw and n not in names]
    P=[(n,i,LineString(l)) for n in fam for i,l in enumerate(R[n]) if len(l)>1]
    on={j for j,(n,i,l) in enumerate(P) if l.intersects(own)}
    grow=list(on)
    while grow:
      a=P[grow.pop()][2]
      for j,(n,i,l) in enumerate(P):
        if j not in on and l.distance(a)<GAP:on.add(j);grow.append(j)
    keep=[j for j in sorted(on) if P[j][2].intersects(zone)]
    # the river's own pieces go last: the page reads the mouth from the final one
    r[2:]=[[[n,[P[j][1] for j in keep if P[j][0]==n]] for n in fam[::-1] if any(P[j][0]==n for j in keep)]]
  if NB[c]:v['nb']=sorted(NB[c])
json.dump(G,open(D+'geo.json','w'),ensure_ascii=False,separators=(',',':'))
json.dump(R,open(D+'rivers.json','w'),ensure_ascii=False,separators=(',',':'))
for c in ('URY','EGY','DEU','CHE','BOL','MEX','KAZ','AUT'):print(c,G[c].get('nb'),json.dumps(G[c]['rv'],ensure_ascii=False)[:260])
