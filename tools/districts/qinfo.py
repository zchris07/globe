import json,subprocess,time,os
UA='globe-app-builder/1.0 (educational map)'
CACHE='qcache.json'
def sparql(q):
  for a in range(8):
    r=subprocess.run(['curl','-s','--max-time','150','-A',UA,'-H','Accept: application/sparql-results+json','--data-urlencode','query='+q,'-w','\n%{http_code}','https://query.wikidata.org/sparql'],capture_output=True,text=True)
    try:
      body,code=r.stdout.rsplit('\n',1)
      if code=='200':return json.loads(body)['results']['bindings']
    except Exception:pass
    time.sleep(3+a*5)
  return None
F='''OPTIONAL{?u wdt:P625 ?co} OPTIONAL{?u wdt:P1082 ?pop} OPTIONAL{?u wdt:P18 ?img}
  OPTIONAL{?w schema:about ?u; schema:isPartOf <https://en.wikipedia.org/>; schema:name ?wt}
  OPTIONAL{?u p:P6 ?hs. ?hs ps:P6 ?h. FILTER NOT EXISTS{?hs pq:P582 ?e}
    OPTIONAL{?h wdt:P18 ?himg} OPTIONAL{?hw schema:about ?h; schema:isPartOf <https://en.wikipedia.org/>; schema:name ?hwt}
    OPTIONAL{?h wdt:P102 ?party. ?party rdfs:label ?partyL. FILTER(lang(?partyL)='en')}}
  OPTIONAL{?u wdt:P1313 ?off} OPTIONAL{?u wdt:P194 ?leg} OPTIONAL{?u wdt:P35 ?hst}
  SERVICE wikibase:label{bd:serviceParam wikibase:language "en,fr,es,de,pt,ru,ar,zh,ja,it".
    ?u rdfs:label ?uL. ?u schema:description ?uD. ?h rdfs:label ?hL. ?off rdfs:label ?offL. ?leg rdfs:label ?legL. ?hst rdfs:label ?hstL}'''
def qinfo(qids):
  C=json.load(open(CACHE)) if os.path.exists(CACHE) else {}
  need=[q for q in dict.fromkeys(qids) if q and q not in C]
  for s in range(0,len(need),60):
    ch=need[s:s+60]
    b=sparql('SELECT ?u ?uL ?uD ?co ?pop ?img ?wt ?h ?hL ?himg ?hwt ?partyL ?offL ?legL ?hstL WHERE{VALUES ?u{'+' '.join('wd:'+q for q in ch)+'} '+F+'}')
    if b is None:continue
    for q in ch:C[q]={'n':None,'heads':[]}
    for x in b:
      g=lambda k:x[k]['value'] if k in x else None
      q=g('u').rsplit('/',1)[1];o=C[q]
      for k,kk in (('n','uL'),('d','uD'),('co','co'),('img','img'),('wt','wt'),('off','offL'),('leg','legL'),('hst','hstL')):
        if g(kk) and not o.get(k):o[k]=g(kk)
      if g('pop') and (not o.get('pop') or float(g('pop'))>float(o['pop'])):o['pop']=g('pop')
      if g('h'):
        h=g('h').rsplit('/',1)[1]
        if h not in [y['q'] for y in o['heads']]:o['heads'].append({'q':h,'n':g('hL'),'img':g('himg'),'wt':g('hwt'),'party':g('partyL')})
    json.dump(C,open(CACHE,'w'),ensure_ascii=False)
  return {q:C.get(q) for q in qids if q}
