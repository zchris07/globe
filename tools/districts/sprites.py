import json,glob,hashlib,os,sys,math
from PIL import Image,ImageOps
OUT='full';os.makedirs(OUT,exist_ok=True)
def path(u,w):return 'imgc/%s_%d.jpg'%(hashlib.md5(u.encode()).hexdigest(),w)
def cover(im,W,H,top=False):
  im=ImageOps.exif_transpose(im).convert('RGB')
  r=max(W/im.width,H/im.height);im=im.resize((max(W,round(im.width*r)),max(H,round(im.height*r))),Image.LANCZOS)
  x=(im.width-W)//2;y=0 if top else (im.height-H)//2
  if top and im.height>H:y=int((im.height-H)*.12)
  return im.crop((x,y,x+W,y+H))
for f in sorted(glob.glob('need/*.json')):
  c=os.path.basename(f)[:-5];n=json.load(open(f))
  for key,cols,W,H,w,top in (('p',8,400,240,500,False),('cp',8,400,240,500,False),('f',10,68,68,120,True)):
    L=n[key]
    out='%s/%s-%s.jpg'%(OUT,c,key)
    if not L:
      if os.path.exists(out):os.remove(out)
      continue
    rows=math.ceil(len(L)/cols)
    sh=Image.new('RGB',(cols*W,rows*H),(228,215,196))
    for i,u in enumerate(L):
      try:sh.paste(cover(Image.open(path(u,w)),W,H,top),((i%cols)*W,(i//cols)*H))
      except Exception as e:print('miss',c,key,i,e)
    sh.save(out,quality=72,optimize=True,progressive=True)
print('ok')
