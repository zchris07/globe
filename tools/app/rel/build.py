# Writes religion.json from factbook.txt (CIA World Factbook text), overrides.txt and notes.txt.
# religion.json: ID -> {y: year, s: source if not the Factbook, n: note, l: groups under 1%, r: [[name, share, text, breakdown, colour family], ...]}
import json,re,sys
def read(f):return [l.rstrip('\n').split('|') for l in open(f) if l.strip() and l[0]!='#']
F={a[0]:[a[1],'',''] for a in read('factbook.txt')}
N=dict(read('notes.txt'))
WT=dict(read('wiki.txt')) # each country's 'Religion in ...' article
for a in read('overrides.txt'):F[a[0]]=a[1:4]
FIX=[('Qadiani/Ahmadi','Ahmadi'),('scheduled castes','Scheduled Caste Hindu'),('Latter Day Saints','Church of Jesus Christ'),('Church of Jesus Christ of Latter-Day Saints','Church of Jesus Christ'),('Judaism, other religions','Jewish, other religions'),('Historics','Historic Protestant'),
 ('Shar-fadinian','Sharfadin'),('Evangelic of Augsburg','Lutheran'),('Salutiste','Salvation Army'),('Awakening Churches/Christian Revival','Revival churches'),('Shaman ','Shamanist '),("Baha'i",'Baháʼí'),('Icelandic Ethical Humanist Association','Ethical Humanist Association'),
 ('ancestral, tribal, animist, or other traditional African religions','traditional African religions'),('African American Cults/Umbanda','Umbanda and other African-derived religions'),('African American/umbanda','Umbanda and other African-derived religions'),
 ('Zionist - a blend of Christianity and traditional African religions - 40%','Zionist 40%'),('other Christian 30% - includes Anglican, Methodist, Church of Jesus Christ, Jehovah\'s Witness','other Christian 30%'),
 ('31.9% Sunni, 31.2% Shia, smaller percentages of Alawites and Ismailis','Sunni 31.9%, Shia 31.2%'),('majority Coptic Orthodox, other Christians include Armenian Apostolic, Catholic, Maronite, Orthodox, and Anglican','mostly Coptic Orthodox'),
 ('overwhelmingly Roman Catholic with very small groups of Jehovah\'s Witnesses and Protestants','mostly Roman Catholic'),('overwhelmingly Sunni Muslim, small Shia Muslim and Ahmadiyya Muslim populations','mostly Sunni'),
 ('official; virtually all are citizens, an estimated 65% are Sunni and 35% are Shia','about 65% Sunni, 35% Shia'),('official; virtually all Sunni, <0.1% Shia','virtually all Sunni'),('Sunni 74% and Alawi, Ismaili, and Shia 13%','Sunni 74%, Alawi, Ismaili and Shia 13%'),
 ('majority Greek Orthodox, but some Greek and Roman Catholics, Syrian Orthodox, Coptic Orthodox, Armenian Orthodox, and Protestant denominations','mostly Greek Orthodox'),('majority Sunni','mostly Sunni'),('predominantly ','mostly '),('Evangelical - unspecified','other Evangelical'),('Evangelical - ',''),
 (" don't know/no response"," , don't know/no response"),('none or atheist','no religion or atheist'),('none/atheist','no religion or atheist'),
 ('[includes Adventist 2.7% and other Protestant religions 32.6%]',''),('93/1%','93.1%'),('other Christian, 2.8%','other Christian 2.8%'),('Muslim, 1.3%','Muslim 1.3%'),('believer, 0.2%.','believer 0.2%,'),('atheist, 0.4%','atheist 0.4%'),('other 1.2%, (includes','other 1.2% (includes'),
 ('unspecified 3.4%Roman','unspecified 3.4% ||Roman'),('89.5,','89.5%,'),('Evangelical 38.2,','Evangelical 38.2%,'),('Baptist 1.5,','Baptist 1.5%,'),('none/unspecified <0.1','none/unspecified <0.1%'),('other <0.1, unaffiliated <0.1','other <0.1%, unaffiliated <0.1%'),
 ('approximately ',''),(' - an estimated',''),('Indigenous religions .06%','Indigenous religions <0.1%'),('Baptist .3%','Baptist 0.3%'),('Spirtism','Spiritism'),('; note - Jewish about 3,000-3,500',''),('more than 90%','90%'),
 ('Shintoism','Shinto'),('Buddhism','Buddhist'),('Christianity','Christian'),('Animiste','Animist'),('not applicable','unspecified'),
 ('; less than 1%:',', LT'),('; less than 1 percent:',', LT'),('; official',' official')]
def split(s):
  out=[];d=0;c=''
  for ch in s:
    if ch in '([':d+=1
    if ch in ')]':d-=1
    if ch==',' and d==0:out.append(c);c=''
    else:c+=ch
  return [x.strip() for x in out+[c] if x.strip()]
NAME={'none':'No religion','unaffiliated':'No religion','no religion':'No religion','other or unspecified':'Other or not stated','atheists':'Atheist','other':'Other religions','other religion':'Other religions','other religions':'Other religions','islam':'Muslim','christians':'Christian',
 'jehovah witness':"Jehovah's Witness",'nothing in particular':'No religion','non-believers':'Non-believers','folk religions':'Folk religion','folk':'Folk religion','ethnic religionist':'Traditional religions','traditional':'Traditional religions','traditionalist':'Traditional religions','traditional/animist':'Traditional religions',
 'animist':'Traditional religions','african traditionalist':'Traditional religions','other or none':'Other or no religion','other or unaffiliated':'Other or no religion','other/none':'Other or no religion','other and unaffiliated':'Other or no religion','agnostics and other':'Other or agnostic',
 'other and unspecified':'Other or not stated','other/not stated':'Other or not stated','unspecified/none':'No religion or not stated','none or unspecified':'No religion or not stated','none/unspecified':'No religion or not stated','none or refused':'No religion or not stated',
 'evangelical and pentecostal':'Evangelical and Pentecostal','orthodox':'Orthodox','other christians':'Other Christian','other non-christian':'Other religions','church of jesus christ':'Latter-day Saints','jehovah\'s witness and church of jesus christ':"Jehovah's Witness and Latter-day Saints",
 'other believers belonging to a church or religious society':'Other churches','believers unaffiliated with a religious society':'Believers without a church','believer':'Believers without a church','believer but not belonging to a church':'Believers without a church',
 'other christians and traditions related to christ':'Other Christian','ancestral, tribal, animist, or other traditional african religions':'Traditional African religions','church of norway':'Church of Norway (Lutheran)','church of sweden':'Church of Sweden (Lutheran)',
 'evangelical lutheran church of iceland':'Church of Iceland (Lutheran)','evangelical lutheran':'Lutheran','church of jesus christ in madagascar/malagasy lutheran church/anglican church':'Reformed, Lutheran and Anglican','other/none/unspecified':'Other, none or not stated','indian- and nepali-influenced hinduism':'Hindu','lamaistic buddhist':'Buddhist',
 'other evangelical churches':'Evangelical','vodoun':'Vodun','catholic':'Catholic','other religions and traditional spirituality':'Other religions','maori':'Māori religions','agnostic or atheist':'Atheist or agnostic','agnostic/atheist':'Atheist or agnostic','nonbeliever/agnostic':'Non-believer or agnostic','non-believer/agnostic':'Non-believer or agnostic','atheists':'Atheist'}
def name(s):
  s=re.sub(r'\s+',' ',s).strip(' .;');k=s.lower()
  if re.fullmatch(r"(unspecified|unknown|not stated|no answer|no response|don't know.*|refused to answer|objected to answering|undeclared.*|unspecified/no answer)",k):return 'Not stated'
  return NAME.get(k,s[:1].upper()+s[1:])
def fam(n):
  k=n.lower()
  for f,p in [('u',r'not stated$|none or not'),('n',r'^no religion|agnostic|atheist|non-believer|humanist'),('o',r'^other (religion|or)|non-christian'),('m',r'muslim|shia|sunni|bektashi'),('h',r'hindu'),('b',r'buddh'),('j',r'jewish'),('s',r'sikh'),
    ('t',r'tradition|kirat|christian rationalism|ancestral|african-derived|sharfadin|folk|animis|shinto|taois|vod[uo]|badimo|winti|rasta|inuit|shaman|chondo|umbanda|spiritism|pagan|modekngei|customary|indigenous|māori|druze|bah[aá]')]:
    if re.search(p,k):return f
  return 'c'
def num(t):
  a=[float(x) for x in re.findall(r'\d+(?:\.\d+)?',t)];return round(sum(a)/len(a),2)
out={};bad=[]
for i,(t,src,note) in F.items():
  for a,b in FIX:t=t.replace(a,b)
  e={}
  if '||' in t:e['y']='2023';t=t.split('||')[0]
  m=re.search(r'\((\d{4}(?:-\d{2})?)(?: est\.?)?\)\s*\.?\s*$',t)
  if m:e['y']=m.group(1).replace('-','–');t=t[:m.start()]
  t=re.sub(r'(%\)?|%) +(?=(other|none|Seventh|Roman)\b)',r'\1, ',t) if i in('CMR','ISL','TJK','ECU','BHS') else t
  R=[];lt=[];small=False
  for p in split(t):
    if p.startswith('LT'):small=True;p=p[2:]
    par=re.findall(r'\((?:[^()]|\([^()]*\))*\)',p);q=p
    for x in par:q=q.replace(x,' ')
    v=re.search(r'(<\s*)?\d+(?:\.\d+)?(?:\s*-\s*\d+(?:\.\d+)?)?\s*%',q)
    nm=name((q[:v.start()]+q[v.end():]) if v else q)
    if i in('NOR','SWE','ISL') and nm.startswith('Church of'):par=[]
    sub='' 
    for x in par:
      x=x[1:-1]
      if re.search(r'\d',x):sub=re.sub(r'^(includes|official; includes) ','',x)
      elif re.search(r'predominantly|mostly|overwhelmingly|majority|virtually',x):sub=re.sub(r'^official; ','',x)
    if small or (v and v.group(1)):lt.append(nm);continue
    if not v and i in F and not src and '%' in t:continue
    if nm=='Not stated' or fam(nm)!='c':pass
    dup=next((r for r in R if r[0]==nm),None)
    if dup and v:dup[1]=round(dup[1]+num(v.group(0)),2);dup[2]='%g%%'%dup[1];continue
    R.append([nm,num(v.group(0)) if v else None,re.sub(r'(\.\d*?)0+(?=%)',lambda m:m.group(1).rstrip('.'),re.sub(r'\s*-\s*','–',v.group(0))) if v else '',re.sub(r'(?<=\d) ?- ?(?=\d)','–',re.sub(r'  +',' ',sub[:1].upper()+sub[1:])).strip(' ,'),fam(nm)])
  tail=lambda r:{'u':3,'o':2,'n':1}.get(r[4],0) if r[4] in 'uo' else 0
  R.sort(key=lambda r:(tail(r),-(r[1] or 0)))
  if R:e['r']=R
  if lt:e['l']=[x for x in dict.fromkeys(lt) if x not in('Not stated','Not specified') and x not in [r[0] for r in R]]
  if src:e['s']=src
  if note or N.get(i):e['n']=note or N[i]
  if i in WT:e['w']=WT[i]
  out[i]=e;s=sum(r[1] or 0 for r in R)
  if R and not 97<=s<=102:bad.append((i,round(s,1)))
json.dump(out,open('../../../religion.json','w'),ensure_ascii=False,separators=(',',':'))
C=[c['id'] for c in json.load(open('../../../countries.json'))]
print(len(out),'missing',[c for c in C if c not in out],'sum off',bad)
if len(sys.argv)>1:
  for i in C:print(i,out[i].get('y'),out[i].get('s',''),' ; '.join('%s %s[%s]%s'%(r[0],r[2],r[4],' {'+r[3][:70]+'}' if r[3] else '') for r in out[i].get('r',[])),'LT:'+', '.join(out[i]['l']) if 'l' in out[i] else '')
