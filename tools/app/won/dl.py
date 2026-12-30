import json,hashlib,subprocess,os,time,sys
m=json.load(open('m3.json'))
urls=sorted({v['img'] for v in m.values() if v['img']})
fails=[]
for n,u in enumerate(urls):
  f='wdl/'+hashlib.md5(u.encode()).hexdigest()[:12]
  if os.path.exists(f) and os.path.getsize(f)>4000:continue
  src=u.replace('http://','https://')+'?width=500'
  for a in range(12):
    r=subprocess.run(['curl','-sL','-A','globe-app-builder/1.0 (educational map)','-o',f,'-w','%{http_code}',src],capture_output=True,text=True)
    if r.stdout=='200':break
    time.sleep(2+a)
  else:fails.append(u)
  time.sleep(1.0)
  if n%25==0:print(n,len(urls),len(fails),flush=True)
print('done',len(urls),'fails',len(fails),flush=True)
