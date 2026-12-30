# review sheets: every image that will be bundled, small, numbered, so each can be looked at
import json,glob,hashlib,os,sys,math
from PIL import Image,ImageDraw,ImageOps
def path(u,w):return 'imgc/%s_%d.jpg'%(hashlib.md5(u.encode()).hexdigest(),w)
items=[]
for f in sorted(glob.glob('need/*.json')):
  n=json.load(open(f))
  for u in n['p']+n['cp']:items.append((u,500))
  for u in n['f']:items.append((u,120))
seen=set();L=[]
for u,w in items:
  p=path(u,w)
  if p in seen or not os.path.exists(p):continue
  seen.add(p);L.append(p)
os.makedirs('rev',exist_ok=True)
RV=set(json.load(open('rev/reviewed.json'))) if os.path.exists('rev/reviewed.json') else set()
L=[p for p in L if p not in RV]
for f in glob.glob('rev/*.png'):os.remove(f)
cols,rows,W,H=14,10,100,75
per=cols*rows;idx=[]
for s in range(0,len(L),per):
  sh=Image.new('RGB',(cols*W,rows*H),(255,255,255));d=ImageDraw.Draw(sh)
  for i,p in enumerate(L[s:s+per]):
    try:
      im=ImageOps.exif_transpose(Image.open(p)).convert('RGB');im.thumbnail((W-4,H-12))
      sh.paste(im,((i%cols)*W+2,(i//cols)*H+2))
    except Exception as e:pass
    d.text(((i%cols)*W+2,(i//cols)*H+H-11),str(s+i),fill=(200,0,0))
  sh.save('rev/s%03d.png'%(s//per))
json.dump(L,open('rev/index.json','w'))
print(len(L),'images',math.ceil(len(L)/per),'sheets')
