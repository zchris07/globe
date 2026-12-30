# downloads the photos listed in need/*.json, slowly: Wikimedia limits how many it serves. Safe to stop and rerun.
import json,glob,hashlib,os,subprocess,time,urllib.parse
UA='globe-app-builder/1.0 (educational map)'
def path(u,w):return 'imgc/%s_%d.jpg'%(hashlib.md5(u.encode()).hexdigest(),w)
def thumb(u,w):
  name=urllib.parse.unquote(u.rsplit('/',1)[1]).replace(' ','_')
  h=hashlib.md5(name.encode()).hexdigest();q=urllib.parse.quote(name)
  ext=name.rsplit('.',1)[-1].lower()
  suf='.png' if ext=='svg' else '.jpg' if ext in ('tif','tiff','pdf') else ''
  return 'https://upload.wikimedia.org/wikipedia/commons/thumb/%s/%s/%s/%dpx-%s%s'%(h[0],h[:2],q,w,q,suf)
os.makedirs('imgc',exist_ok=True)
f_,cp_,p_=[],[],[]
for f in sorted(glob.glob('need/*.json')):
  n=json.load(open(f));f_+=[(u,120) for u in n['f']];cp_+=[(u,500) for u in n['cp']];p_+=[(u,500) for u in n['p']]
jobs=list(dict.fromkeys(f_+cp_+p_))
todo=[j for j in jobs if not os.path.exists(path(*j)) and not os.path.exists(path(*j)+'.bad')]
print('todo',len(todo),flush=True)
time.sleep(int(os.environ.get('WAIT','0')))
delay=1.5;got=0;t0=time.time()
for u,w in todo:
  p=path(u,w)
  for a in range(8):
    r=subprocess.run(['curl','-s','--max-time','60','-A',UA,'-o',p+'.tmp','-w','%{http_code} %{content_type}',thumb(u,w)],capture_output=True,text=True)
    code=r.stdout.split(' ')[0]
    if code=='200' and 'image' in r.stdout:
      os.rename(p+'.tmp',p);got+=1;break
    if code in('404','400','403'):open(p+'.bad','w').write(r.stdout);break
    time.sleep(8+a*4)
  time.sleep(2.5)
  if got%50==0:print(got,'in',int(time.time()-t0),'s delay',round(delay,1),flush=True)
print('done',got,flush=True)
