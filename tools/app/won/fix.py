import json,subprocess,time
from urllib.parse import quote
UA='globe-app-builder/1.0 (educational map)'
T={"ALB/2":"Theth National Park","AND/2":"Engolasters Lake","ARE/0":"Liwa Oasis","ARE/2":"Hajar Mountains","ARM/2":"Vorotan River",
"AUT/2":"Hallstätter See","AZE/2":"Shahdag National Park","BDI/0":"Lake Tanganyika","BDI/1":"Karera Falls","BEL/0":"High Fens",
"BEN/2":"Atakora Mountains","BFA/0":"Sindou Peaks","BFA/1":"Karfiguéla Falls","BFA/2":"Domes of Fabedougou","BHR/2":"Jebel Dukhan",
"BLR/1":"Braslaw Lakes National Park","BLR/2":"Lake Narach","BRA/1":"Iguazu Falls","CAF/0":"Dzanga-Sangha Special Reserve","CAF/1":"Boali Falls",
"CAN/1":"Banff National Park","CHL/0":"Torres del Paine National Park","CHN/0":"Zhangjiajie National Forest Park","CMR/1":"Lobé Falls",
"COD/0":"Mount Nyiragongo","COD/1":"Livingstone Falls","CUB/1":"Zapata Swamp","CYP/1":"Petra tou Romiou","DJI/1":"Lake Abbe",
"DMA/1":"Trafalgar Falls","EGY/1":"First Cataract of the Nile","ESH/2":"Dakhla Bay","ESP/2":"Doñana National Park","EST/1":"Soomaa National Park",
"FJI/2":"Bouma National Heritage Park","FLK/2":"Stone run","FRA/1":"Verdon Gorge","GEO/0":"Mount Kazbek","GMB/1":"Kiang West National Park",
"GRD/1":"Grand Anse Beach","HRV/0":"Plitvice Lakes National Park","HRV/1":"Krka National Park","HUN/2":"Aggtelek National Park",
"IDN/1":"Raja Ampat Islands","IRN/2":"Hyrcanian forests","KAZ/1":"Kolsai Lakes","KHM/2":"Irrawaddy dolphin","LBY/1":"Ubari Lakes",
"LUX/0":"Little Switzerland (Luxembourg)","LUX/2":"Schiessentümpel","LVA/1":"Venta Rapid","MCO/2":"Jardin Exotique de Monaco",
"MDA/0":"Orheiul Vechi","MDA/1":"Codri","MDG/2":"Ranomafana National Park","MDV/1":"Hanifaru","MEX/1":"Cenote","MKD/2":"Mavrovo National Park",
"MLT/1":"Dingli Cliffs","MNG/0":"Khongoryn Els","MOZ/2":"Lake Malawi","MWI/1":"Mount Mulanje","MYS/2":"Taman Negara","NCL/2":"Heart of Voh",
"NGA/1":"Yankari National Park","NIC/1":"Masaya Volcano","NZL/2":"Tongariro National Park","NZL/0":"Milford Sound","OMN/1":"Jebel Akhdar (Oman)",
"OMN/2":"Wadi Shab","PAK/2":"Deosai National Park","PNG/1":"Sepik River","PRI/1":"Mosquito Bay","PRI/2":"Río Camuy Cave Park","PRK/1":"Kumgangsan",
"PRY/2":"Ybycuí National Park","QAT/0":"Khor Al Adaid","QAT/1":"Zekreet","QAT/2":"Purple Island (Qatar)","ROU/1":"Bicaz Canyon",
"RUS/1":"Volcanoes of Kamchatka","SAU/0":"Jebel Fihrayn","SDN/0":"Sanganeb","SDN/1":"Jebel Marra","SEN/0":"Lake Retba","SLV/2":"Lake Coatepeque",
"SOM/0":"Laas Geel","SRB/0":"Đerdap National Park","SRB/2":"Uvac Special Nature Reserve","SSD/0":"Sudd","SUR/2":"Galibi Nature Reserve",
"SWE/2":"Abisko National Park","SYR/0":"Euphrates","TGO/0":"Fazao Malfakassa National Park","TLS/1":"Mount Ramelau","TON/0":"Hunga Tonga–Hunga Haʻapai",
"TON/1":"Vavaʻu","USA/1":"Yellowstone National Park","USA/2":"Yosemite Valley","VCT/2":"Dark View Falls","VNM/1":"Phong Nha-Kẻ Bàng National Park",
"WSM/0":"To Sua Ocean Trench","CHN/2":"Li River","IRQ/2":"Rawanduz Canyon","UKR/2":"Khortytsia","MLT/2":"Blue Lagoon (Malta)","FRA/2":"Étretat"}
DROP=["BRN/2","ESH/0","ESH/1","GIN/2","KWT/1","LCA/2","NRU/1","PLW/2","SMR/1","VUT/2","WSM/2"]
def sparql(q):
  for a in range(5):
    r=subprocess.run(['curl','-s','-A',UA,'-H','Accept: application/sparql-results+json','--data-urlencode','query@-','https://query.wikidata.org/sparql'],input=q,capture_output=True,text=True)
    try:return json.loads(r.stdout)['results']['bindings']
    except Exception:time.sleep(5*(a+1))
  return []
url=lambda t:'https://en.wikipedia.org/wiki/'+quote(t.replace(' ','_'),safe="(),'_-.:")
vals=' '.join('<%s>'%url(t) for t in set(T.values()))
b=sparql('SELECT ?art ?it ?img ?d WHERE { VALUES ?art {%s} ?art schema:about ?it . OPTIONAL{?it wdt:P18 ?img} OPTIONAL{?it schema:description ?d FILTER(lang(?d)="en")} }'%vals)
got={x['art']['value']:x for x in b}
m=json.load(open('m.json'))
miss=[]
for k,t in T.items():
  x=got.get(url(t))
  if x:m[k]=dict(src='title',art=url(t),img=x.get('img',{}).get('value'),d=x.get('d',{}).get('value'),lab=t)
  else:miss.append((k,t))
for k in DROP:m.pop(k,None)
json.dump(m,open('m2.json','w'),ensure_ascii=False,indent=0)
print('resolved',len(T)-len(miss),'missing',miss)
