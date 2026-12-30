import json,os,hashlib,urllib.parse,subprocess,time
from qinfo import sparql
caps=json.load(open('../caps.json'));O='../cap/'
IM={}
for c in 'AUS BLZ BOL BRA CIV FSM GMB KAZ KWT LIE NGA PAK PHL PLW SMR TTO TZA USA ZAF'.split():
  f='wdc/%s.json'%caps[c][4]
  if os.path.exists(f):IM[c]=json.load(open(f)).get('img')
q={'CHE':'Q70','MLT':'Q23800','NRU':'Q31026','PSE':'Q132883','ZAF2':'Q37701'}
T={'CHE':'Bern','MLT':'Valletta','NRU':'Yaren District','PSE':'Ramallah','ZAF2':'Bloemfontein','GNQ':'Ciudad de la Paz','LIE':'Vaduz'}
b=sparql('SELECT ?t ?i WHERE{VALUES ?t{'+' '.join('"%s"@en'%t for t in T.values())+'} ?a schema:name ?t; schema:isPartOf <https://en.wikipedia.org/>; schema:about ?x. ?x wdt:P18 ?i.}') or []
for x in b:
  for k,t in T.items():
    if t==x['t']['value']:IM.setdefault(k,x['i']['value'])
IM['PLW']=None
json.dump(IM,open(O+'src.json','w'),ensure_ascii=False);print({k:bool(v) for k,v in IM.items()},flush=True)
def thumb(u,w):
  n=urllib.parse.unquote(u.rsplit('/',1)[1]).replace(' ','_');h=hashlib.md5(n.encode()).hexdigest();q=urllib.parse.quote(n)
  return 'https://upload.wikimedia.org/wikipedia/commons/thumb/%s/%s/%s/%dpx-%s'%(h[0],h[:2],q,w,q)
for k,u in sorted(IM.items(),key=lambda x:x[0]!='USA'):
  if not u or os.path.exists(O+k+'.jpg'):continue
  for a in range(2):
    r=subprocess.run(['curl','-s','-m','30','-A','globe-app-builder/1.0 (educational map)','-o',O+k+'.tmp','-w','%{http_code} %header{retry-after}',thumb(u,500)],capture_output=True,text=True).stdout.split()
    if r[0]=='200':os.rename(O+k+'.tmp',O+k+'.jpg');break
    if r[0]!='429':break
    time.sleep(int(r[1])+3 if len(r)>1 and r[1].isdigit() else 30)
  print(k,r,flush=True);time.sleep(24)
print('done',flush=True)
