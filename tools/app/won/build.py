import json,hashlib,os,re
from urllib.parse import unquote
from PIL import Image,ImageOps,ImageDraw,ImageFont
W=json.load(open('w.json'));m=json.load(open('m3.json'))
FIX=json.load(open('wfix.json')) if os.path.exists('wfix.json') else {}  # key -> "drop" or [cx,cy] focus fractions
CW,CH=440,264
BADD=re.compile(r'^(delet|geographical object|human settlement|building|place in|village|commune|town|city|district|department|administrative|municipality|parish|quarter of)',re.I)
os.makedirs('../../../wonders',exist_ok=True)
for f in os.listdir('../../../wonders'):os.remove('../../../wonders/'+f)
by={}
for w in W:by.setdefault(w['k'],[]).append(w)
out={};review=[]
for k,ws in sorted(by.items()):
  row=[];strip=Image.new('RGB',(CW*3,CH),(228,215,196));has=False
  for w in ws:
    key='%s/%d'%(k,w['i']);v=m.get(key)
    if not v:row.append([None,None,0,None]);continue
    title=unquote(v['art'].rsplit('/wiki/',1)[1]).replace('_',' ')
    d=v.get('d');d=None if (not d or len(d)<12 or BADD.search(d)) else d
    im=0;fl=None
    if v.get('img') and FIX.get(key)!='drop':
      f='wdl/'+hashlib.md5(v['img'].encode()).hexdigest()[:12]
      try:
        img=ImageOps.exif_transpose(Image.open(f)).convert('RGB')
        fx,fy=FIX.get(key,[.5,.45])
        iw,ih=img.size
        if iw/ih>CW/CH: nw,nh=ih*CW/CH,ih
        else: nw,nh=iw,iw*CH/CW
        x0=max(0,min(iw-nw,fx*iw-nw/2));y0=max(0,min(ih-nh,fy*ih-nh/2))
        cell=img.crop((int(x0),int(y0),int(x0+nw),int(y0+nh))).resize((CW,CH),Image.LANCZOS)
        strip.paste(cell,(w['i']*CW,0));im=1;has=True
        fl=unquote(v['img'].rsplit('FilePath/',1)[1])
        review.append((key,w['n'],title,cell))
      except Exception as e: pass
    row.append([title,d,im,fl])
  out[k]=row
  if has:strip.save('../../../wonders/%s.jpg'%k,quality=74,optimize=True,progressive=True)
json.dump(out,open('../../../wonders.json','w'),ensure_ascii=False,separators=(',',':'))
font=ImageFont.load_default()
import glob
for f in glob.glob('wrev_*.png'):os.remove(f)
seen=set(json.load(open('reviewed.json'))) if os.path.exists('reviewed.json') else set()
review=[r for r in review if r[0] not in seen]
json.dump([r[0] for r in review],open('pending_review.json','w'))
for s in range(0,len(review),30):
  sh=Image.new('RGB',(6*224,5*160),'white');d=ImageDraw.Draw(sh)
  for j,(key,n,t,cell) in enumerate(review[s:s+30]):
    x,y=(j%6)*224,(j//6)*160;sh.paste(cell.resize((220,132)),(x+2,y+2));d.text((x+3,y+136),key+' '+n[:28],fill='black',font=font);d.text((x+3,y+147),'> '+t[:34],fill=(90,90,90),font=font)
  sh.save('wrev_%02d.png'%(s//30))
print(len(review),'images',sum(os.path.getsize('../../../wonders/'+f) for f in os.listdir('../../../wonders'))//1024,'KB')
