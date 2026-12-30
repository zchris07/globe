import json,os,glob
from PIL import Image
# packs full/ into the ../../d bundles the app loads, few enough files for a Claude artifact (512 at most)
SRC='full';OUT='../../d'
ids=json.load(open(SRC+'/index.json'))
for f in glob.glob(OUT+'/*'):os.remove(f)
F={};IM={}
def packs(keys,target,prefix):
  cur=[];sz=0;n=0;groups=[]
  for k in keys:
    s=os.path.getsize(SRC+'/'+k+'.json')
    if cur and sz+s>target:groups.append(cur);cur=[];sz=0
    cur.append(k);sz+=s
  if cur:groups.append(cur)
  for i,g in enumerate(groups):
    name='%s%d'%(prefix,i);o={}
    for k in g:o[k]=json.load(open(SRC+'/'+k+'.json'));F[k]=name
    json.dump(o,open(OUT+'/'+name+'.json','w'),separators=(',',':'),ensure_ascii=False)
  return len(groups)
core=[i+s for i in ids for s in ('-m','-1') if os.path.exists(SRC+'/'+i+s+'.json')]
deep=[i+s for i in ids for s in ('-2','-c') if os.path.exists(SRC+'/'+i+s+'.json')]
nc=packs(core,560_000,'a');nd=packs(deep,850_000,'b')
imgs=sorted(os.path.basename(p)[:-4] for p in glob.glob(SRC+'/*.jpg'))
groups=[];cur=[];sz=0
for k in imgs:
  s=os.path.getsize(SRC+'/'+k+'.jpg')
  if cur and sz+s>700_000:groups.append(cur);cur=[];sz=0
  cur.append(k);sz+=s
if cur:groups.append(cur)
for gi,g in enumerate(groups):
  ims=[Image.open(SRC+'/'+k+'.jpg') for k in g]
  W=max(i.width for i in ims);H=sum(i.height for i in ims);assert H<65000,H
  sh=Image.new('RGB',(W,H),(228,215,196));y=0;name='i%d'%gi
  for k,im in zip(g,ims):sh.paste(im,(0,y));IM[k]=[name,y];y+=im.height
  for k in g:IM[k]+= [W,H]
  sh.save(OUT+'/'+name+'.jpg',quality=74,optimize=True,progressive=True)
json.dump({'ids':ids,'f':F,'im':IM},open(OUT+'/index.json','w'),separators=(',',':'))
print('core',nc,'deep',nd,'img',len(groups),'files',len(os.listdir(OUT)))
