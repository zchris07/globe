# Writes riverinfo.json and rivers/*.jpg from blurbs.txt, pick.json (article and photo per river) and downloaded photos.
# Usage: python3 build.py <folder of photos, each named by the md5 of its Commons file name>
import json,hashlib,os,re,sys,unicodedata
from PIL import Image,ImageOps
D='../../../';R=json.load(open('pick.json'));B=dict(l.rstrip('\n').split('|',1) for l in open('blurbs.txt') if '|' in l)
os.makedirs(D+'rivers',exist_ok=True);out={};used={};no=[]
for k,b in B.items():
  r=R[k];im=None;f=r['c'][0] if r['c'] else None
  if f:
    p=sys.argv[1]+'/'+hashlib.md5(f.replace(' ','_').encode()).hexdigest()+'.jpg'
    if f in used:im=used[f]
    elif os.path.exists(p):
      im=re.sub(r'[^a-z0-9]+','-',unicodedata.normalize('NFKD',k.replace('ı','i')).encode('ascii','ignore').decode().lower()).strip('-')
      while im in used.values():im+='-2' # Río Grande and Rio Grande are different rivers
      m=ImageOps.exif_transpose(Image.open(p)).convert('RGB');W,H=500,300;s=max(W/m.width,H/m.height)
      m=m.resize((max(W,round(m.width*s)),max(H,round(m.height*s))),Image.LANCZOS);x=(m.width-W)//2;y=round((m.height-H)*r.get('y',.5))
      m.crop((x,y,x+W,y+H)).save(D+'rivers/'+im+'.jpg',quality=80,optimize=True,progressive=True);used[f]=im
  if not im:no.append(k)
  out[k]=[r['t'],b]+([im,f] if im else [])
keep={v+'.jpg' for v in used.values()}
for f in os.listdir(D+'rivers'):
  if f not in keep:os.remove(D+'rivers/'+f)
json.dump(out,open(D+'riverinfo.json','w'),ensure_ascii=False,separators=(',',':'))
print(len(out),'rivers',len(used),'photos; without:',', '.join(no))
