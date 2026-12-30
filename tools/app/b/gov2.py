import json,re
d=json.load(open('fbraw.json'))
TW=set("""President Prime Minister King Queen Emperor Sultan Emir Amir Chancellor Premier Governor-General Governor General Grand Duke Prince Princess Crown Pope Supreme Leader Chairman Chairperson Chair Secretary State Regent Regents Captains Co-prince Taoiseach Acting Sr. Gen. Lt. Col. Interim Transitional Vice the of and for Council Presidency Federal Swiss Confederation Ministers Head Sheikh Shaykh Dr. Field Marshal Taliban Commander Sovereign Overall overall Brig. Maj. Colonel Lieutenant Major Gen Captain Brigadier Army Military Transition National Committee Restoration Republic Cabinet Executive Union Paramount Chief Yang di-Pertuan Agong Ruler Mswati Tunku Sultan Abdullah Hasan Bolkiah Mullah Deputy Senior Gens. Gens Second First Vice-President Vice-Chairman Chief Interior Foreign Affairs Political Defense Pontifical Commission Governorate City Vatican Seri Paduka Baginda Haji Majesty His""".split())
def parse(t):
    t0=t
    t=t.split(';')[0]
    t=re.sub(r'\([^)]*\)','',t).strip().rstrip(',')
    toks=t.split()
    caps=[i for i,w in enumerate(toks) if re.fullmatch(r"[A-ZÀ-ÝŞĞ'\-\.]{2,}[,]?",w) and w.strip('.,') not in ('II','III','IV','VI','XIV','XVI','US','UN','DR')]
    if not caps: return (t,'')
    i=caps[0]; j=i
    while j>0 and toks[j-1][0].isupper() and toks[j-1] not in TW and i-j<3: j-=1
    title=' '.join(toks[:j]).strip(' ,'); name=' '.join(toks[j:])
    name=' '.join(w if not re.fullmatch(r"[A-ZÀ-ÝŞĞ'\-]{2,}",w) or w in ('II','III','IV','VI','XIV','XVI') else '-'.join(p.capitalize() for p in w.split('-')) for w in name.split())
    return (title,name.strip(' ,'))
out={}
for k,v in d.items():
    hs=parse(v['hos']) if v['hos'] else ('','');hg=parse(v['hog']) if v['hog'] else ('','')
    out[k]=dict(type=v['type'],hos=hs,hog=hg,leg=v['leg'],struct=v['struct'],low=v['low'],up=v['up'],court=re.split(r'\s*\(|;',v['court'])[0] if v['court'] else '')
json.dump(out,open('gov2.json','w'),ensure_ascii=False)
for k,v in out.items():
    print(k,'|',v['hos'][0],'/',v['hos'][1],'||',v['hog'][0],'/',v['hog'][1],'||',v['leg'] or v['low'],'|',v['court'][:40])
