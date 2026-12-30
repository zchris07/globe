import json,subprocess,time,math,re,unicodedata,sys
W=json.load(open('w.json'))
UA='globe-app-builder/1.0 (educational map)'
def sparql(q):
  for a in range(5):
    r=subprocess.run(['curl','-s','-A',UA,'-H','Accept: application/sparql-results+json','--data-urlencode','query@-','https://query.wikidata.org/sparql'],input=q,capture_output=True,text=True)
    try:return json.loads(r.stdout)['results']['bindings']
    except Exception:time.sleep(5*(a+1))
  return None
def dist(a,b,c,d):
  p=math.pi/180;return 6371*math.acos(min(1,math.sin(a*p)*math.sin(c*p)+math.cos(a*p)*math.cos(c*p)*math.cos((b-d)*p)))
def norm(s):
  s=unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower()
  return re.sub(r'[^a-z0-9 ]',' ',s)
STOP=set('the of and national park lake lakes mount mountain mountains falls waterfall river valley island islands bay desert cave caves canyon gorge reserve forest beach coast plateau hills range sea'.split())
def toks(s):return set(norm(s).split())
def score(name,lab):
  a,b=toks(name),toks(lab)
  if not a or not b:return 0
  ka,kb=a-STOP,b-STOP
  j=len(a&b)/len(a|b)
  if ka and ka<=b: j+=0.5
  return j
def esc(s):return s.replace('\\','\\\\').replace('"','\\"')
def variants(n):
  v={n,n.title(),n[0].upper()+n[1:]}
  v|={re.sub(r'\s*\(.*\)','',x) for x in v}
  return v
res={}
FIELDS='''OPTIONAL{?it wdt:P18 ?img} OPTIONAL{?it wdt:P625 ?co} OPTIONAL{?it schema:description ?d FILTER(lang(?d)='en')}'''
# pass 1: label lookup
for s in range(0,len(W),40):
  chunk=W[s:s+40];vals=' '.join('"%s"@en'%esc(v) for w in chunk for v in variants(w['n']))
  q='SELECT ?lab ?it ?art ?img ?co ?d WHERE { VALUES ?lab {%s} ?it rdfs:label ?lab . ?art schema:about ?it ; schema:isPartOf <https://en.wikipedia.org/> . %s }'%(vals,FIELDS)
  b=sparql(q) or []
  for w in chunk:
    vs={v.lower() for v in variants(w['n'])};best=None
    for x in b:
      if x['lab']['value'].lower() not in vs:continue
      dd=9e9
      if 'co' in x:
        m=re.match(r'Point\(([-\d.e]+) ([-\d.e]+)\)',x['co']['value'])
        if m:dd=dist(w['lat'],w['lon'],float(m.group(2)),float(m.group(1)))
      if dd>800:continue
      cand=(dd,x)
      if best is None or (('img' in x)-('img' in best[1]))*1000+best[0]-dd>0:best=cand
    if best:
      x=best[1];res['%s/%d'%(w['k'],w['i'])]=dict(src='label',dist=round(best[0]),art=x['art']['value'],img=x.get('img',{}).get('value'),d=x.get('d',{}).get('value'),lab=x['lab']['value'])
  print('label',s,len(res),file=sys.stderr);time.sleep(1)
json.dump(res,open('m1.json','w'),ensure_ascii=False,indent=0)
# pass 2: geo search
for w in W:
  key='%s/%d'%(w['k'],w['i'])
  if key in res and res[key]['img']:continue
  q='''SELECT ?it ?lab ?art ?img ?co ?d ?dist WHERE { SERVICE wikibase:around { ?it wdt:P625 ?co . bd:serviceParam wikibase:center "Point(%f %f)"^^geo:wktLiteral . bd:serviceParam wikibase:radius "60" . bd:serviceParam wikibase:distance ?dist . }
   ?art schema:about ?it ; schema:isPartOf <https://en.wikipedia.org/> . ?it rdfs:label ?lab FILTER(lang(?lab)='en') OPTIONAL{?it wdt:P18 ?img} OPTIONAL{?it schema:description ?d FILTER(lang(?d)='en')} }'''%(w['lon'],w['lat'])
  b=sparql(q) or []
  best=None
  for x in b:
    sc=score(w['n'],x['lab']['value'])-float(x['dist']['value'])/600+(0.05 if 'img' in x else 0)
    if best is None or sc>best[0]:best=(sc,x)
  if best and best[0]>0.3:
    x=best[1];old=res.get(key)
    if not old or (x.get('img') and score(w['n'],x['lab']['value'])>=0.5):
      res[key]=dict(src='geo',sc=round(best[0],2),dist=round(float(x['dist']['value'])),art=x['art']['value'],img=x.get('img',{}).get('value'),d=x.get('d',{}).get('value'),lab=x['lab']['value'])
  time.sleep(0.5)
json.dump(res,open('m.json','w'),ensure_ascii=False,indent=0)
print('done',len(res),sum(1 for v in res.values() if v['img']),file=sys.stderr)
