import json,re
M=json.load(open('merged_raw.json'));GOV=json.load(open('../../../gov.json'));T=json.load(open('titles.json'))
TODAY='2026-12-26'
def P(x):
  n=x['n']
  if re.fullmatch(r'Q\d+',n or ''):n=x['w']
  return dict(n=n,w=x['w'],img=x['img'])
def t(title):
  if title not in T:raise SystemExit('no title '+title)
  return P(T[title])
def pick(lst,minstart=''):
  lst=[x for x in lst if x['start'] and minstart<=x['start']<=TODAY] if minstart else [x for x in lst if not x['start'] or x['start']<=TODAY]
  return sorted(lst,key=lambda x:x['start'] or '0000')[-1] if lst else None
OVR={ # (country, role): titles
 ('BDI','hog'):['Nestor Ntahontuye'],('BRB','hos'):['Jeffrey Bostic'],('COD','hog'):['Judith Suminwa'],('FJI','hos'):['Naiqama Lalabalavu'],
 ('IRQ','hos'):['Abdul Latif Rashid'],('MDG','hos'):['Michael Randrianirina'],('MMR','hos'):['Min Aung Hlaing'],('MMR','hog'):['Nyo Saw'],
 ('MUS','hog'):['Navin Ramgoolam'],('MWI','hos'):['Peter Mutharika'],('NPL','hog'):['Sushila Karki'],('SEN','hog'):['Ousmane Sonko'],
 ('SWZ','hog'):['Russell Dlamini'],('THA','hog'):['Anutin Charnvirakul'],('TUV','hog'):['Feleti Teo'],('UZB','hog'):['Abdulla Aripov'],
 ('VNM','hos'):['Lương Cường'],('VUT','hog'):['Jotham Napat'],('WSM','hog'):['Laʻauli Leuatea Schmidt'],('PSE','hog'):['Mohammad Mustafa'],
 ('CHE','hos'):['Guy Parmelin'],('GNB','hos'):['Horta Inta-A Na Man'],('TCD','hog'):['Allamaye Halina'],('UNK','hog'):['Albin Kurti'],
 ('SDN','hog'):['Kamil Idris'],('BIH','hos'):['Željko Komšić','Denis Bećirović','Željka Cvijanović'],('SMR','hog'):['Luca Beccari'],
 ('AND','hos'):['Emmanuel Macron','Josep-Lluís Serrano Pentinat'],('MEX','hos'):['Claudia Sheinbaum'],('ITA','hog'):['Giorgia Meloni'],
 ('HUN','hog'):['Péter Magyar'],('SRB','hos'):['Aleksandar Čupić'],('LBY','hog'):['Abdul Hamid Dbeibeh'],
 ('PRI','hos'):['Donald Trump'],('GRL','hos'):['Frederik X'],('FLK','hos'):['Charles III'],('NCL','hos'):['Emmanuel Macron'],('ATF','hos'):['Emmanuel Macron'],
 ('MYS','hos'):['Ibrahim Iskandar of Johor'],('PRK','hog'):['Pak Thae-song'],('LBY','leg'):['Aguila Saleh Issa'],
}
PARTY={'CHN':'Xi Jinping','VNM':'Tô Lâm','LAO':'Thongloun Sisoulith','CUB':'Miguel Díaz-Canel','PRK':'Kim Jong Un'}
SKIP={('SMR','hos'),('ATA','hos'),('ESH','hos'),('HTI','hos'),('GUY','hog')}
def norm(s):return re.sub(r'[^a-z ]','',s.lower().replace('the ',''))
OFF={}
for k,g in GOV.items():
  m=M.get(k,{});o={}
  for role in ('hos','hog'):
    if (k,role) in SKIP:continue
    if role=='hog' and not g['hog'] and k not in('AFG','VAT','ARE','LBY','YEM','PSE','PRK','SMR','SDN','MMR','IRN'):continue
    if (k,role) in OVR:o[role]=[t(x) for x in OVR[(k,role)]];continue
    p=pick(m.get(role,[]))
    if p:o[role]=[P(p)]
  if k in PARTY:o['party']=[t(PARTY[k])]
  # legislature
  if (k,'leg') in OVR:o['leg']=[t(x) for x in OVR[(k,'leg')]]
  else:
    cands=[x for x in m.get('ch',[])+m.get('leg',[]) if 'committee' not in x['body'].lower() or 'Standing Committee of the' in x['body']]
    res=[]
    byb={}
    for x in cands:
      if x['start'] and '2016'<=x['start']<=TODAY:
        if x['body'] not in byb or x['start']>byb[x['body']]['start']:byb[x['body']]=x
    top=sorted(byb.values(),key=lambda x:x['start'],reverse=True)[:2 if len(g['ch'])==2 else 1]
    for p in top:
      if all(r['w']!=p['w'] for r in res):res.append(P(p))
    if res:o['leg']=res
  # court
  cn=norm(g['court'] or '')
  cc=[x for x in m.get('jud',[]) if cn and (cn in norm(x['body']) or norm(x['body']) in cn)]
  p=pick(cc,'1990')
  if p:o['jud']=[P(p)]
  OFF[k]=o
json.dump(OFF,open('off_raw.json','w'),ensure_ascii=False,indent=0)
people={}
for k,o in OFF.items():
  for r,l in o.items():
    for x in l:people[x['w'] or x['n']]=x
DROP={('ARE','leg'):'*',('GBR','jud'):'*',('EGY','jud'):'*',('GRD','jud'):'*',('ISL','jud'):'*',('PAK','jud'):'*',
 ('MNG','leg'):'*',('NER','leg'):'*',('BOL','leg'):'*',('BRB','leg'):'*',('BTN','leg'):'*',('KEN','leg'):'*',('LBR','leg'):'*',('MUS','leg'):'*',
 ('NPL','leg'):'*',('SLB','leg'):'*',('SUR','leg'):'*',('TLS','leg'):'*',('VEN','leg'):'*',('BLZ','leg'):'*',('GAB','leg'):'*',('GTM','leg'):'*',
 ('BDI','leg'):'*',('COM','leg'):'*',('PLW','leg'):'Hokkons Baules',('PRY','leg'):'*',('SOM','leg'):'Abdi Hashi Abdilahi',('DZA','leg'):'Saleh Qojil',
 ('THA','leg'):'*',('JOR','leg'):'*',('FIN','leg'):'*',('GRL','leg'):'*',('PSE','leg'):'*',('CHE','leg'):'Andrea Caroni',('BGR','leg'):'*',
 ('MDG','leg'):'*',('URY','leg'):'Sebastián Andújar',('VUT','leg'):'*',('CIV','leg'):'*'}
for (k,r),who in DROP.items():
  if r in OFF[k]:
    OFF[k][r]=[] if who=='*' else [x for x in OFF[k][r] if x['n']!=who]
    if not OFF[k][r]:del OFF[k][r]
OFF['IND']['leg']=[dict(n='C. P. Radhakrishnan',w='C. P. Radhakrishnan',img='http://commons.wikimedia.org/wiki/Special:FilePath/Shri%20C%20P%20Radhakrishnan%2C%20Honourable%20Vice%20President%20of%20India.jpg')]+[x for x in OFF['IND']['leg'] if x['n']!='Piyush Goyal']
people={}
for k,o in OFF.items():
  for r,l in o.items():
    for x in l:people[x['w'] or x['n']]=x
OFF['USA']['jud']=[dict(n='John Roberts',w='John Roberts',img='http://commons.wikimedia.org/wiki/Special:FilePath/Official%20roberts%20CJ.jpg')]
OFF['KWT']['hog']=[dict(n='Ahmad Abdullah Al-Ahmad Al-Sabah',w='Ahmad Abdullah Al-Ahmad Al-Sabah',img=None)]
json.dump(OFF,open('off_raw.json','w'),ensure_ascii=False)
print(len(people),'people',sum(1 for x in people.values() if x['img']),'with img')
for k in ['USA','GBR','FRA','CAN','IND','JPN','CHN','DEU','BRA','RUS','ESP','ROU','AUS']:print(k,{r:[x['n'] for x in l] for r,l in OFF[k].items()})
print('no-art',[x['n'] for x in people.values() if not x['w']])
