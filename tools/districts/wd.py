import json,subprocess,urllib.parse,time,os,sys
UA='globe-app-builder/1.0 (educational map)'
def sparql(q):
  u='https://query.wikidata.org/sparql?format=json&query='+urllib.parse.quote(q)
  for a in range(8):
    r=subprocess.run(['curl','-s','--max-time','120','-A',UA,'-w','\n%{http_code}',u],capture_output=True,text=True)
    try:
      body,code=r.stdout.rsplit('\n',1)
      if code=='200':return json.loads(body)['results']['bindings']
    except Exception:pass
    time.sleep(3+a*4)
  return None
os.makedirs('wd',exist_ok=True)
ids=[c['id'] for c in json.load(open('../../countries.json'))]
iso={i:('XKX' if i=='UNK' else i) for i in ids}
if not os.path.exists('wd/countries.json'):
  b=sparql('SELECT ?c ?iso WHERE {?c wdt:P298 ?iso. FILTER NOT EXISTS{?c wdt:P31 wd:Q3024240}}')
  m={}
  for x in b:m.setdefault(x['iso']['value'],x['c']['value'].rsplit('/',1)[1])
  m['XKX']='Q1246';json.dump(m,open('wd/countries.json','w'))
CQ=json.load(open('wd/countries.json'))
FIELDS='''
  OPTIONAL{?u wdt:P625 ?co}
  OPTIONAL{?u wdt:P1082 ?pop}
  OPTIONAL{?u wdt:P18 ?img}
  OPTIONAL{?w schema:about ?u; schema:isPartOf <https://en.wikipedia.org/>; schema:name ?wt}
  OPTIONAL{?u p:P6 ?hs. ?hs ps:P6 ?h. FILTER NOT EXISTS{?hs pq:P582 ?e}
    OPTIONAL{?h wdt:P18 ?himg} OPTIONAL{?hw schema:about ?h; schema:isPartOf <https://en.wikipedia.org/>; schema:name ?hwt}
    OPTIONAL{?h wdt:P102 ?party. ?party rdfs:label ?partyL. FILTER(lang(?partyL)='en')}}
  OPTIONAL{?u wdt:P1313 ?off}
  OPTIONAL{?u wdt:P194 ?leg}
  OPTIONAL{?u wdt:P36 ?cap}
  OPTIONAL{?u wdt:P35 ?hst}
  SERVICE wikibase:label{bd:serviceParam wikibase:language "en,fr,es,de,pt,ru,ar,zh".
    ?u rdfs:label ?uL. ?u schema:description ?uD. ?h rdfs:label ?hL. ?off rdfs:label ?offL. ?leg rdfs:label ?legL. ?cap rdfs:label ?capL. ?hst rdfs:label ?hstL}
'''
SEL='SELECT ?p ?u ?uL ?uD ?co ?pop ?img ?wt ?h ?hL ?himg ?hwt ?partyL ?offL ?legL ?capL ?hstL WHERE {'
def lvl(parents):
  vals=' '.join('wd:'+p for p in parents)
  return sparql(SEL+'VALUES ?p {'+vals+'} ?p wdt:P150 ?u.'+FIELDS+'}')
def pack(b):
  out={}
  for x in b or []:
    q=x['u']['value'].rsplit('/',1)[1];g=lambda k:x[k]['value'] if k in x else None
    o=out.setdefault(q,{'q':q,'p':g('p').rsplit('/',1)[1],'n':g('uL'),'d':g('uD'),'co':g('co'),'pop':g('pop'),'img':g('img'),'wt':g('wt'),'off':g('offL'),'leg':g('legL'),'cap':g('capL'),'hst':g('hstL'),'heads':{}})
    if g('pop') and (not o['pop'] or float(g('pop'))>float(o['pop'])):o['pop']=g('pop')
    if g('h'):
      h=g('h').rsplit('/',1)[1];o['heads'].setdefault(h,{'q':h,'n':g('hL'),'img':g('himg'),'wt':g('hwt'),'party':g('partyL')})
  for o in out.values():o['heads']=list(o['heads'].values())
  return list(out.values())
for c in sys.argv[1:] or ids:
  i=iso[c];f='wd/%s.json'%c
  if os.path.exists(f):continue
  q=CQ.get(i)
  if not q:print('noqid',c,flush=True);continue
  l1=pack(lvl([q]))
  l2=[]
  P=[x['q'] for x in l1]
  for s in range(0,len(P),15):
    b=lvl(P[s:s+15])
    if b is None:print('fail l2',c,flush=True)
    l2+=pack(b)
  json.dump({'q':q,'l1':l1,'l2':l2},open(f,'w'),ensure_ascii=False)
  print(c,len(l1),len(l2),flush=True)
