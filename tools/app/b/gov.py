import json,glob,re,html
C=json.load(open('../../../countries.json'))
byTld={}
for f in glob.glob('../dl/fb/factbook.json-master/*/*.json'):
    d=json.load(open(f))
    t=(d.get('Communications',{}).get('Internet country code',{}) or {}).get('text','')
    for m in re.findall(r'\.([a-z]{2})\b',t): byTld.setdefault(m,f)
fix={'gb':'uk','tl':'tl','ps':'ps'}
def T(x):
    if isinstance(x,dict): x=x.get('text','')
    x=re.sub(r'<[^>]+>',' ',x or '');return html.unescape(re.sub(r'\s+',' ',x)).strip()
def person(t):
    t=t.split(';')[0]
    t=re.sub(r'\(since[^)]*\)','',t)
    m=re.search(r"\b([A-Z][A-Za-z'\-]*\s+){0,3}?(?:[A-Z][A-ZÀ-Ý'\-]{1,}\b)",t)
    return t.strip()
out={};miss=[]
for c in C:
    f=byTld.get(fix.get(c['c2'],c['c2']))
    if not f: miss.append(c['id']);continue
    d=json.load(open(f));g=d.get('Government',{})
    ex=g.get('Executive branch',{}) or {}
    lb=g.get('Legislative branch',{}) or {}
    low=g.get('Legislative branch - lower chamber',{}) or {}; up=g.get('Legislative branch - upper chamber',{}) or {}
    jb=g.get('Judicial branch',{}) or {}
    out[c['id']]=dict(type=T(g.get('Government type')),hos=T(ex.get('chief of state')),hog=T(ex.get('head of government')),cab=T(ex.get('cabinet')),
      elec=T(ex.get('election/appointment process'))[:400],leg=T(lb.get('legislature name')),struct=T(lb.get('legislative structure')),
      low=T(low.get('chamber name')),up=T(up.get('chamber name')),court=T(jb.get('highest court(s)'))[:200],file=f.split('/')[-1])
json.dump(out,open('fbraw.json','w'),ensure_ascii=False)
print('missing',miss,len(out))
