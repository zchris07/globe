import json
exec(open('res.py').read().split('want=')[0])
T={'AGO/1':"N'dalatando",'ATG/0':"St. John's, Antigua and Barbuda",'BLZ/2':'Orange Walk Town','BTN/1':'Punakha','COG/1':'Pointe-Noire','COG/2':'Dolisie','DJI/1':'Ali Sabieh','DZA/1':'Boumerdès','ERI/2':'Massawa','FSM/2':'Colonia, Yap','GIN/0':'Conakry','GRC/2':'Patras','HTI/1':'Port-de-Paix','JOR/2':'Ajloun','KHM/1':'Takéo','KWT/0':'Ahmadi, Kuwait','KWT/1':'Hawalli','KWT/2':'Jahra','MHL/1':'Ebeye','MNG/2':'Darkhan (city)','OMN/2':'Salalah','PHL/2':'Davao City','QAT/1':'Al Khor','QAT/2':'Al-Shahaniya','RWA/1':'Huye','TJK/2':'Kulob','TON/1':'Neiafu','YEM/2':'Taiz'}
r=api(dict(titles='|'.join(T.values()),redirects=1,prop='coordinates|pageimages|pageprops',piprop='thumbnail|name',pithumbsize=600,ppprop='disambiguation',colimit='max',pilimit='max'))
m={}
for n in r['query'].get('normalized',[])+r['query'].get('redirects',[]):m[n['from']]=n['to']
pages={p['title']:p for p in r['query']['pages']}
out=json.load(open('res.json'))
for k,t in T.items():
  t2=t
  for _ in range(3):t2=m.get(t2,t2)
  p=pages.get(t2)
  c,i=k.split('/');ci=G[c]['ci'][int(i)]
  if not p or p.get('missing') or 'disambiguation' in p.get('pageprops',{}):print('MISS',k,t);continue
  co=p.get('coordinates');d=km(co[0]['lat'],co[0]['lon'],ci[1],ci[2]) if co else -1
  print(k,p['title'],round(d),bool(p.get('thumbnail')))
  if d>100 or (d<0 and k not in ('COG/1','COG/2','ERI/2','HTI/1','YEM/2')):continue
  out[k]=dict(t=p['title'],img=p.get('thumbnail',{}).get('source'),file=p.get('pageimage'))
json.dump(out,open('res.json','w'),ensure_ascii=False);print(len(out))
