import json,hashlib,subprocess,os,time
m=json.load(open('res.json'))
urls=sorted({v['img'] for v in m.values() if v.get('img')})
fails=[]
for n,u in enumerate(urls):
  f='cdl/'+hashlib.md5(u.encode()).hexdigest()[:12]
  if os.path.exists(f) and os.path.getsize(f)>4000:continue
  for a in range(10):
    r=subprocess.run(['curl','-sL','--max-time','40','-A','globe-app-builder/1.0 (educational map)','-o',f,'-w','%{http_code}',u],capture_output=True,text=True)
    if r.stdout=='200':break
    time.sleep(2+a)
  else:fails.append(u)
  time.sleep(.6)
  if n%25==0:print(n,len(urls),len(fails),flush=True)
print('done',len(urls),'fails',len(fails),flush=True)
