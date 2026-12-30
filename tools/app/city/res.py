import json,urllib.request,urllib.parse,time,math,sys
G=json.load(open('../../../geo.json'));C={c['id']:c['n'] for c in json.load(open('../../../countries.json'))}
UA={'User-Agent':'globe-app-builder/1.0 (educational map)'}
def api(p):
  p.update(format='json',action='query',formatversion=2)
  u='https://en.wikipedia.org/w/api.php?'+urllib.parse.urlencode(p)
  import subprocess
  for a in range(60):
    try:
      r=subprocess.run(['curl','-s','--max-time','30','-A',UA['User-Agent'],'-w','\n%{http_code}',u],capture_output=True,text=True)
      body,code=r.stdout.rsplit('\n',1)
      if code!='200':raise Exception(code)
      return json.loads(body)
    except Exception as e:print("retry",repr(e)[:80],flush=True);time.sleep(min(20,2+a))
  raise SystemExit('api fail')
def km(a,b,c,d):
  p=math.pi/180;return 6371*math.hypot((d-b)*p*math.cos((a+c)/2*p),(c-a)*p)
want=[(k,i,ci) for k,v in G.items() for i,ci in enumerate(v.get('ci',[]))]
import os
out=json.load(open('res.json')) if os.path.exists('res.json') else {}
tried=set(json.load(open('tried.json'))) if os.path.exists('tried.json') else set()
def lookup(titles):
  r=api(dict(titles='|'.join(titles),redirects=1,prop='coordinates|pageimages|pageprops',piprop='thumbnail|name',pithumbsize=600,ppprop='disambiguation',colimit='max',pilimit='max'))
  m={}
  for n in r['query'].get('normalized',[])+r['query'].get('redirects',[]):m[n['from']]=n['to']
  pages={p['title']:p for p in r['query']['pages']}
  def get(t):
    t2=t
    for _ in range(3):t2=m.get(t2,t2)
    return pages.get(t2)
  return get
for round_ in range(3):
  todo=[w for w in want if f'{w[0]}/{w[1]}' not in out and f'{round_}:{w[0]}/{w[1]}' not in tried]
  print('round',round_,len(todo),flush=True)
  for s in range(0,len(todo),25):
    chunk=todo[s:s+25]
    cand=lambda w:[w[2][0],f'{w[2][0]}, {C[w[0]]}',f'{w[2][0]} (city)'][round_]
    get=lookup([cand(w) for w in chunk])
    for w in chunk:
      p=get(cand(w))
      if not p or p.get('missing') or 'disambiguation' in p.get('pageprops',{}):continue
      co=p.get('coordinates')
      if not co or km(co[0]['lat'],co[0]['lon'],w[2][1],w[2][2])>60:continue
      out[f'{w[0]}/{w[1]}']=dict(t=p['title'],img=p.get('thumbnail',{}).get('source'),file=p.get('pageimage'))
    for w in chunk:tried.add(f'{round_}:{w[0]}/{w[1]}')
    json.dump(out,open('res.json','w'),ensure_ascii=False);json.dump(sorted(tried),open('tried.json','w'))
    print('saved',len(out),flush=True);time.sleep(1)
json.dump(out,open('res.json','w'),ensure_ascii=False,indent=0)
miss=[f'{w[0]}/{w[1]} {w[2][0]}' for w in want if f'{w[0]}/{w[1]}' not in out]
print('resolved',len(out),'of',len(want),'with img',sum(1 for v in out.values() if v['img']));print(miss)
