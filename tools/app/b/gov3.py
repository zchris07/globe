import json,re
raw=json.load(open('fbraw.json'));g2=json.load(open('gov2.json'))
def clean(s):
    s=re.split(r'\s+\(|\s+or\s+|;|,\s|\s+-\s+',s or '')[0].strip()
    s=re.sub(r'^the\s+','',s); s=re.sub(r'^regionally,\s*','',s)
    return s[:1].upper()+s[1:] if s else s
def title(t,dflt):
    t=(t or '').strip(' ,')
    t=re.sub(r'\b(Dr\.|Sr\.|Gen\.|Col\.|Capt\.|Lt\.)','',t).strip()
    t=re.sub(r'\s+',' ',t)
    return t if 2<len(t)<60 else dflt
SYS={}
for k in 'CHN LAO VNM CUB PRK'.split():SYS[k]='party'
for k in 'OMN QAT SAU SWZ BRN'.split():SYS[k]='absmon'
for k in 'BHR KWT JOR MAR LIE MCO'.split():SYS[k]='execmon'
for k in 'MMR SDN NER BFA MLI GNB MDG'.split():SYS[k]='military'
SPEC={'CHE':'directorial','IRN':'iran','AFG':'emirate','VAT':'vatican','ARE':'uae','LBY':'divided','YEM':'divided','ATA':'treaty','ESH':'disputed','PSE':'palestine','ATF':'territory','GRL':'territory','FLK':'territory','NCL':'territory','PRI':'territory','BIH':'parlrep','SMR':'parlrep','MYS':'parlmon'}
PARTY={'CHN':"Chinese Communist Party",'VNM':"Communist Party of Vietnam",'LAO':"Lao People's Revolutionary Party",'CUB':"Communist Party of Cuba",'PRK':"Workers' Party of Korea"}
OV={ # hos, hog overrides (None = same as hos)
'COG':('President',None),'ESP':('King','Prime Minister (President of the Government)'),'FRA':('President','Prime Minister'),'GNQ':('President','Prime Minister'),
'IRN':('Supreme Leader','President'),'IRQ':('President','Prime Minister'),'UNK':('President','Prime Minister'),'MDG':('President (military-led transition)','Prime Minister'),
'MRT':('President','Prime Minister'),'NER':('President (leader of the military junta)','Prime Minister'),'PHL':('President',None),'PLW':('President',None),
'SDN':('Chair of the Sovereign Council (army chief)','Prime Minister'),'SMR':('Captains Regent (two, 6-month term)','Secretary of State for Foreign and Political Affairs'),
'STP':('President','Prime Minister'),'SYR':('President (transitional)',None),'TGO':('President (ceremonial)','President of the Council of Ministers'),'TJK':('President','Prime Minister'),
'VAT':('Pope','President of the Governorate'),'WSM':('Head of State (O le Ao o le Malo)','Prime Minister'),'YEM':('Chair of the Presidential Leadership Council','Prime Minister'),
'ZWE':('President',None),'GMB':('President',None),'PRK':('President of State Affairs (party General Secretary)','Premier'),'KNA':('King','Prime Minister'),
'CHE':('Federal Council (7 members; rotating President)',None),'ARE':('President (chosen by the Federal Supreme Council of the seven emirs)','Prime Minister'),
'MYS':('King (Yang di-Pertuan Agong, rotates among nine sultans)','Prime Minister'),'BRN':('Sultan (also Prime Minister)',None),'OMN':('Sultan (also Prime Minister)',None),
'MMR':('Acting President (armed forces commander-in-chief)','Prime Minister'),'GNB':('Interim President (military)','Interim Prime Minister'),'BFA':('Transitional President (military)','Prime Minister'),
'MLI':('Transition President (military)','Transition Prime Minister'),'BHR':('King','Prime Minister (Crown Prince)'),'SAU':('King','Prime Minister (Crown Prince)'),'QAT':('Amir','Prime Minister'),
'PRI':('President of the United States','Governor'),'GRL':('King of Denmark','Premier'),'FLK':('King of the United Kingdom','Governor and Chief Executive'),'NCL':('President of France','President of the Government'),
'ATF':('President of France','Prefect and Senior Administrator'),'HTI':('Presidency (vacant)','Prime Minister'),'BIH':('Presidency (three members, rotating chair)','Chair of the Council of Ministers'),
'AND':('Co-princes (President of France, Bishop of Urgell)','Head of Government'),'LBY':('Presidential Council','Prime Minister (Government of National Unity)'),'AFG':('Supreme Leader (Amir al-Mu\'minin)','Prime Minister'),
'VEN':('Interim President',None),'TWN':('President','Premier'),'MCO':('Prince','Minister of State'),'LIE':('Prince','Prime Minister'),'LUX':('Grand Duke','Prime Minister'),
'NLD':('King','Prime Minister'),'KGZ':('President','Chairman of the Cabinet of Ministers'),'ESH':('',''),'PSE':('President','Prime Minister'),'ATA':('',''),'CYP':('President',None),
'SYC':('President',None),'IRL':('President','Taoiseach (Prime Minister)'),
}
COURT={'AFG':'Supreme Court (Taliban-appointed)','SOM':'Supreme Court','LBY':'Supreme Court','BIH':'Constitutional Court','PSE':'Supreme Constitutional Court','ATG':'Eastern Caribbean Supreme Court','DMA':'Eastern Caribbean Supreme Court','GRD':'Eastern Caribbean Supreme Court','KNA':'Eastern Caribbean Supreme Court','LCA':'Eastern Caribbean Supreme Court','VCT':'Eastern Caribbean Supreme Court','DEU':'Federal Constitutional Court','GRL':'High Court of Greenland'}
LEG={'BGD':'Parliament (Jatiya Sangsad)','KWT':'National Assembly (suspended since 2024)','AFG':'','SDN':'','LBY':'House of Representatives and High Council of State (rival bodies)','DEU':'Bundestag and Bundesrat','PSE':'Palestinian Legislative Council (inactive since 2007)'}
wgi={}
for f,key in [('cc','cc'),('VA','va'),('GE','ge'),('RL','rl'),('PV','pv')]:
    d=json.load(open('../dl/%s.json'%f))
    for x in d[1]:
        if x['value'] is not None: wgi.setdefault(x['countryiso3code'],{})[key]=round(x['value'])
wgi['UNK']=wgi.get('XKX',{})
out={}
for k,v in raw.items():
    t=v['type']
    s=SYS.get(k) or SPEC.get(k)
    if not s:
        if 'semi-presidential' in t: s='semipres'
        elif 'presidential' in t or k=='USA' or 'authoritarian' in t: s='pres'
        elif 'monarchy' in t: s='parlmon'
        elif 'parliamentary' in t or 'Commonwealth' in t: s='parlrep'
        else: s='?'
    realm='Commonwealth realm' in t or (g2[k]['hos'][1]=='Charles III' and k not in('GBR','FLK'))
    hos,hog=OV.get(k,(title(g2[k]['hos'][0],'Head of state'),'__'))
    if hog=='__':
        a,b=g2[k]['hos'],g2[k]['hog']
        hog=None if (a[1] and a[1]==b[1]) else title(b[0],'Head of government')
    e=v['elec'].lower()
    presBy='leg' if re.search(r'indirectly elected|elected by (an |a |the )?(electoral college|parliament|national assembly|house|hellenic|federal|nitijela|legislative)|appointed by the national assembly|winning party|by a 300-member',e) else 'voters'
    if k=='USA':presBy='voters'
    leg=LEG.get(k, clean(v['leg']) if v['leg'] else (clean(v['low']) if v['low'] else ''))
    ch=[clean(x) for x in (v['up'],v['low']) if x] if v['struct']=='bicameral' else []
    r=dict(sys=s,type=t.split(';')[0],hos=hos,hog=hog,leg=leg,ch=ch,court=COURT.get(k,clean(v['court'])),presBy=presBy,realm=realm,w=wgi.get(k,{}))
    if k in PARTY:r['party']=PARTY[k]
    out[k]=r
json.dump(out,open('../../../gov.json','w'),ensure_ascii=False,separators=(',',':'))
import collections;print(collections.Counter(x['sys'] for x in out.values()))
print('no wgi',[k for k,x in out.items() if not x['w']])
for k in ['USA','GBR','DEU','CHN','FRA','IRN','CAN','ZAF','JPN','IND','BRA','SAU','CHE','MEX','ESP','ITA']:print(k,json.dumps(out[k],ensure_ascii=False))
