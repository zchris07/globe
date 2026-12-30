import json,hashlib,os,sys
from PIL import Image,ImageDraw,ImageFont,ImageOps
OFF=json.load(open('off_raw.json'))
FIX=json.load(open('fix.json')) if os.path.exists('fix.json') else {}   # name -> [cx,cy,side] fractions, or "drop"
C=68;COLS=20
people=[];idx={};NAME={}
for k,o in OFF.items():
  for r,l in o.items():
    for x in l:
      key=x['w'] or x['n']
      if x.get('img') and key not in idx and FIX.get(key)!='drop':
        NAME[key]=x['n']
        f='dl/'+hashlib.md5(x['img'].encode()).hexdigest()[:12]
        if os.path.exists(f) and os.path.getsize(f)>2500:
          try:Image.open(f).verify()
          except Exception:continue
          idx[key]=len(people);people.append((key,f))
rows=(len(people)+COLS-1)//COLS
sp=Image.new('RGB',(COLS*C,rows*C),(228,215,196))
for i,(key,f) in enumerate(people):
  im=ImageOps.exif_transpose(Image.open(f)).convert('RGB');w,h=im.size
  fx=FIX.get(key) or FIX.get(NAME.get(key,''))
  if fx: cx,cy,sd=fx;side=sd*min(w,h);cx*=w;cy*=h
  else:
    if h>=w*1.05: side=w*0.78;cx=w/2;cy=h*0.05+side/2
    else: side=h*0.82;cx=w/2;cy=h*0.04+side/2
  side=min(side,w,h);x0=max(0,min(w-side,cx-side/2));y0=max(0,min(h-side,cy-side/2))
  t=im.crop((int(x0),int(y0),int(x0+side),int(y0+side))).resize((C,C),Image.LANCZOS)
  sp.paste(t,((i%COLS)*C,(i//COLS)*C))
sp.save('../../../people.jpg',quality=82,optimize=True,progressive=True)
out={}
for k,o in OFF.items():
  oo={}
  for r,l in o.items():
    oo[r]=[[x['n'] if not x['n'].startswith('Q') or not x['n'][1:].isdigit() else (x['w'] or x['n']),x['w'],idx.get(x['w'] or x['n'])] for x in l]
  if oo:out[k]=oo
json.dump(out,open('../../../officials.json','w'),ensure_ascii=False,separators=(',',':'))
# review sheets with names, 40 per sheet
font=ImageFont.load_default()
for s in range(0,len(people),48):
  chunk=people[s:s+48];sh=Image.new('RGB',(8*150,6*170),'white');d=ImageDraw.Draw(sh)
  for j,(key,f) in enumerate(chunk):
    i=s+j;t=sp.crop(((i%COLS)*C,(i//COLS)*C,(i%COLS)*C+C,(i//COLS)*C+C)).resize((136,136))
    x,y=(j%8)*150,(j//8)*170;sh.paste(t,(x+7,y+4));d.text((x+4,y+144),('%d '%i)+key[:24],fill='black',font=font)
  sh.save('review_%02d.png'%(s//48))
print(len(people),'in sprite',rows,'rows')
