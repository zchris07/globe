import json,math
from collections import defaultdict
w=json.load(open('world.json'));R=json.load(open('rivers.json'))
sx,sy=w['transform']['scale'];tx,ty=w['transform']['translate']
ids=set()
def walk(x):
  if isinstance(x,int):ids.add(x if x>=0 else ~x)
  elif isinstance(x,list):[walk(y) for y in x]
o=w['objects']['land']
for g in o.get('geometries',[o]):walk(g.get('arcs',[]))
B=defaultdict(list)
for a in [w['arcs'][i] for i in ids]:
  x=y=0
  for dx,dy in a:x+=dx;y+=dy;p=(x*sx+tx,y*sy+ty);B[(int(p[0]//1),int(p[1]//1))].append(p)
def km(a,b):
  p=math.pi/180;return 6371*math.hypot((a[0]-b[0])*p*math.cos((a[1]+b[1])/2*p),(a[1]-b[1])*p)
def dcoast(q):
  best=1e9
  for r in range(0,8):
    for i in range(-r,r+1):
      for j in range(-r,r+1):
        if max(abs(i),abs(j))!=r:continue
        for p in B.get((int(q[0]//1)+i,int(q[1]//1)+j),()):best=min(best,km(p,q))
    if best<1e8 and best<r*80:break
  return best
def d(a,b):return math.hypot(a[0]-b[0],a[1]-b[1])
n=0
for k,L in R.items():
  ends=[l[0] for l in L]+[l[-1] for l in L]
  dc=[dcoast(e) for e in ends];i=min(range(len(ends)),key=lambda i:dc[i]);m=ends[i]
  if dc[i]>250 or max(dc)<2*dc[i]:continue
  n+=1
  for j,l in enumerate(L):
    if km(l[0],m)<km(l[-1],m):L[j]=l[::-1]
  # the piece ending nearest the mouth goes last: the renderer reads the mouth from it
  b=min(range(len(L)),key=lambda j:km(L[j][-1],m));L.append(L.pop(b))
print('oriented',n,'of',len(R))
for k in ['Amazonas','Paraná','Loire','Seine','Nile','Mississippi','Red','Thjórsá']:
  if k in R:print(k,R[k][-1][0],R[k][-1][-1])
json.dump(R,open('rivers.json','w'),separators=(',',':'))
