import json,os,re
from shapely.geometry import shape,Point
from qinfo import sparql
CQ=json.load(open('wd/countries.json'))
un=json.load(open('unmatched1.json'))
out=json.load(open('match2.json')) if os.path.exists('match2.json') else {}
from tnames import TN
by={}
for c,i,n in un:
  if out.get('%s/%d'%(c,i)) is None:by.setdefault(c,[]).append((i,n))
G={}
for c,L in by.items():
  iso='XKX' if c=='UNK' else c;cq=CQ.get(iso)
  if not cq:continue
  d=json.load(open('raw/%s_1.geojson'%iso));G=[shape(f['geometry']).buffer(0) for f in d['features']]
  word=TN.get(c,('',''))[0].split(' or ')[0]
  labels=set()
  for i,n in L:
    for v in {n,n+' '+word,n+' '+word.lower(),re.sub(r'\s+(Province|Region|District|County|Governorate|Department|State|Parish|Municipality|Atoll)$','',n)}:
      labels.add(v.replace('"','\\"'))
  vals=' '.join('"%s"@en'%l for l in labels)
  b=sparql('SELECT DISTINCT ?u ?l ?co WHERE{VALUES ?l{'+vals+'} ?u rdfs:label ?l; wdt:P17 wd:'+cq+'; wdt:P625 ?co.}') or []
  for i,n in L:
    if i>=len(G):continue
    best=None
    for x in b:
      m=re.match(r'Point\(([-\d.eE]+) ([-\d.eE]+)\)',x['co']['value'])
      if not m:continue
      if G[i].buffer(.05).contains(Point(float(m.group(1)),float(m.group(2)))):
        l=x['l']['value']
        sc=(l==n)*2+(word.lower() in l.lower())
        if best is None or sc>best[0]:best=(sc,x['u']['value'].rsplit('/',1)[1])
    out['%s/%d'%(c,i)]=best[1] if best else None
json.dump(out,open('match2.json','w'))
print(sum(1 for v in out.values() if v),'of',len(un))
