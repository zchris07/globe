import glob,json
from PIL import Image,ImageDraw
F=sorted(glob.glob('*.jpg'));o=Image.new('RGB',(1500,190*((len(F)+5)//6)),'white');d=ImageDraw.Draw(o)
for i,f in enumerate(F):
  m=Image.open(f).convert('RGB');m.thumbnail((245,170));o.paste(m,(i%6*250,i//6*190));d.text((i%6*250,i//6*190+172),f,fill='red')
o.save('sheet.png')
s=json.load(open('src.json'));print({f[:-4]:s[f[:-4]].rsplit('/',1)[1] for f in F})
