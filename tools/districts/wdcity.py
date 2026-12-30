import json,subprocess,urllib.parse,time,os,sys
UA='globe-app-builder/1.0 (educational map)'
def sparql(q):
  u='https://query.wikidata.org/sparql'
  for a in range(8):
    r=subprocess.run(['curl','-s','--max-time','150','-A',UA,'-H','Accept: application/sparql-results+json','--data-urlencode','query='+q,'-w','\n%{http_code}',u],capture_output=True,text=True)
    try:
      body,code=r.stdout.rsplit('\n',1)
      if code=='200':return json.loads(body)['results']['bindings']
    except Exception:pass
    time.sleep(3+a*5)
  return None
LAB='''SERVICE wikibase:label{bd:serviceParam wikibase:language "en,fr,es,de,pt,ru,ar,zh,ja,it".
    ?u rdfs:label ?uL. ?u schema:description ?uD. ?h rdfs:label ?hL. ?off rdfs:label ?offL. ?pos rdfs:label ?posL}'''
F='''OPTIONAL{?u wdt:P625 ?co} OPTIONAL{?u wdt:P1082 ?pop} OPTIONAL{?u wdt:P18 ?img} OPTIONAL{?u wdt:P402 ?osm}
  OPTIONAL{?w schema:about ?u; schema:isPartOf <https://en.wikipedia.org/>; schema:name ?wt}
  OPTIONAL{?u p:P6 ?hs. ?hs ps:P6 ?h. FILTER NOT EXISTS{?hs pq:P582 ?e}
    OPTIONAL{?h wdt:P18 ?himg} OPTIONAL{?hw schema:about ?h; schema:isPartOf <https://en.wikipedia.org/>; schema:name ?hwt}
    OPTIONAL{?h wdt:P102 ?party. ?party rdfs:label ?partyL. FILTER(lang(?partyL)='en')}}
  OPTIONAL{?u wdt:P1313 ?off}'''
def pack(b,key):
  out={}
  for x in b or []:
    g=lambda k:x[k]['value'] if k in x else None
    q=g('u').rsplit('/',1)[1]
    o=out.setdefault(q,{'q':q,key:g(key),'n':g('uL'),'d':g('uD'),'co':g('co'),'pop':g('pop'),'img':g('img'),'osm':g('osm'),'wt':g('wt'),'off':g('offL'),'heads':{}})
    if g('pop') and (not o['pop'] or float(g('pop'))>float(o['pop'])):o['pop']=g('pop')
    if g('h'):
      h=g('h').rsplit('/',1)[1];o['heads'].setdefault(h,{'q':h,'n':g('hL'),'img':g('himg'),'wt':g('hwt'),'party':g('partyL')})
  for o in out.values():o['heads']=list(o['heads'].values())
  return out
CL=json.load(open('citylist.json'))
allc=[(cid,x) for cid,v in CL.items() for x in v]
only=set(sys.argv[1:])
os.makedirs('wdc',exist_ok=True)
for s in range(0,len(allc),40):
  chunk=[(cid,x) for cid,x in allc[s:s+40] if (not only or cid in only) and not os.path.exists('wdc/%s.json'%x['gid'])]
  if not chunk:continue
  vals=' '.join('"%s"'%x['gid'] for _,x in chunk)
  b=sparql('SELECT ?gid ?u ?uL ?uD ?co ?pop ?img ?osm ?wt ?h ?hL ?himg ?hwt ?partyL ?offL WHERE{VALUES ?gid{'+vals+'} ?u wdt:P1566 ?gid. '+F+LAB+'}')
  cities=pack(b,'gid')
  bygid={}
  for c in cities.values():bygid.setdefault(c['gid'],c)
  for cid,x in chunk:
    c=bygid.get(x['gid'])
    if not c:json.dump({'none':1},open('wdc/%s.json'%x['gid'],'w'));continue
    kids=pack(sparql('SELECT ?p ?u ?uL ?uD ?co ?pop ?img ?osm ?wt ?h ?hL ?himg ?hwt ?partyL ?offL WHERE{VALUES ?p{wd:'+c['q']+'} ?p wdt:P150 ?u. '+F+LAB+'}'),'p')
    c['kids']=list(kids.values())
    json.dump(c,open('wdc/%s.json'%x['gid'],'w'),ensure_ascii=False)
    print(cid,x['n'],len(c['kids']),sum(1 for k in c['kids'] if k['osm']),flush=True)
