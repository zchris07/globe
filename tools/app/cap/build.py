import json,glob,os,urllib.parse,re
from PIL import Image
D='../../../';G=json.load(open(D+'geo.json'));S=json.load(open('src.json'));F=sorted(glob.glob('*.jpg'))
o=Image.new('RGB',(440,264*len(F)))
for g in G.values():
  for q in g.get('k',[]):q.pop('im',None);q.pop('f',None)
for i,f in enumerate(F):
  k=f[:-4];m=Image.open(f).convert('RGB');r=max(440/m.width,264/m.height);m=m.resize((max(440,round(m.width*r)),max(264,round(m.height*r))),Image.LANCZOS)
  x,y=(m.width-440)//2,(m.height-264)//2;o.paste(m.crop((x,y,x+440,y+264)),(0,264*i))
  q=G[k[:3]]['k'][1 if k=='ZAF2' else 0];assert 'n' in q;q['im']=i;q['f']=urllib.parse.unquote(S[k].rsplit('/',1)[1])
o.save(D+'cities/caps.jpg',quality=80,optimize=True,progressive=True)
json.dump(G,open(D+'geo.json','w'),ensure_ascii=False,separators=(',',':'))
s=open(D+'index.html').read();s=re.sub(r'const CAPN=\d+','const CAPN=%d'%len(F),s);open(D+'index.html','w').write(s);print(len(F))
