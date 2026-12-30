import json,re,subprocess,time,html,sys
from urllib.parse import quote
M=json.load(open('merged_raw.json'));GOV=json.load(open('../../../gov.json'))
def pick(lst):
  lst=[x for x in lst if not x['start'] or x['start']<='2026-12-26']
  return sorted(lst,key=lambda x:x['start'] or '0000')[-1] if lst else None
cases=[]
for k,g in GOV.items():
  for role in ('hos','hog'):
    if role=='hog' and not g['hog']:continue
    p=pick(M.get(k,{}).get(role,[]))
    if p and p['start']>='2026-01-15':cases.append((k,role,p))
out={}
for k,role,p in cases:
  if not p['w']:print(k,role,p['n'],'NO ARTICLE');continue
  f='pg_'+re.sub(r'\W','_',p['w'])+'.html'
  subprocess.run(['curl','-s','-A','globe-app-builder/1.0 (educational map)','-o',f,'https://en.wikipedia.org/wiki/'+quote(p['w'].replace(' ','_'))])
  s=open(f,encoding='utf-8',errors='ignore').read()
  m=re.search(r'<table class="infobox.*?</table>',s,re.S)
  t=re.sub(r'<[^>]+>',' ',m.group(0)) if m else ''
  t=html.unescape(re.sub(r'\s+',' ',t))
  i=t.find('Incumbent')
  print(k,role,p['n'],p['start'],'||',t[max(0,i-140):i+60] if i>=0 else 'NO INCUMBENT: '+t[:160])
  time.sleep(.7)
