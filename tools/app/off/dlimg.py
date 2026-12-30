import json,hashlib,subprocess,os,time
OFF=json.load(open('off_raw.json'))
urls={}
for k,o in OFF.items():
  for r,l in o.items():
    for x in l:
      if x.get('img'):urls[x['img']]=1
fails=[]
for u in urls:
  h=hashlib.md5(u.encode()).hexdigest()[:12];f='dl/'+h
  if os.path.exists(f) and os.path.getsize(f)>2000:continue
  src=u.replace('http://','https://')+'?width=250'
  for a in range(4):
    r=subprocess.run(['curl','-sL','-A','globe-app-builder/1.0 (educational map)','-o',f,'-w','%{http_code}',src],capture_output=True,text=True)
    if r.stdout=='200':break
    time.sleep(15*(a+1))
  else: fails.append((u,r.stdout))
  time.sleep(1.0)
print(len(urls),'fails',fails[:10],len(fails))
