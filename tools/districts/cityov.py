import json,subprocess,os,sys,time,re
UA='globe-app-builder/1.0 (educational map)'
MIR=['https://overpass.private.coffee/api/interpreter','https://overpass.kumi.systems/api/interpreter','https://maps.mail.ru/osm/tools/overpass/api/interpreter']
def ov(q,out):
  for a in range(9):
    m=MIR[(a+OFF)%len(MIR)]
    r=subprocess.run(['curl','-s','--max-time','200','-A',UA,'--data-urlencode','data=[out:json][timeout:180];'+q,'-o',out,'-w','%{http_code}',m],capture_output=True,text=True)
    if r.stdout=='200':
      try:json.load(open(out));return json.load(open(out))
      except Exception:pass
    time.sleep(4+a*3)
  return None
os.makedirs('ovc',exist_ok=True)
CL=json.load(open('citylist.json'))
OFF=int(sys.argv[1]);only=set(sys.argv[2:]);TMP='tmp_ov%d.json'%OFF
for cid,v in CL.items():
  if only and cid not in only:continue
  for x in v:
    gid=x['gid'];f='ovc/%s.geojson'%gid
    if os.path.exists(f) or os.path.exists(f+'.none'):continue
    if not os.path.exists('wdc/%s.json'%gid):continue
    c=json.load(open('wdc/%s.json'%gid))
    if c.get('none'):open(f+'.none','w').close();continue
    ids=[k['osm'] for k in c.get('kids',[]) if k.get('osm') and k['osm'].isdigit()]
    crel=c.get('osm') if (c.get('osm') or '').isdigit() else None
    src='wd'
    if not crel:
      d=ov('is_in(%f,%f)->.a;rel(pivot.a)[boundary=administrative];out tags;'%(x['lat'],x['lon']),TMP)
      if d:
        cand=[e for e in d['elements'] if e.get('tags',{}).get('wikidata')==c['q']]
        if cand:crel=str(cand[0]['id'])
    if len(ids)<3 and crel:
      src='osm'
      d=ov('rel(%s)->.c;.c map_to_area->.a;rel(area.a)[boundary=administrative][admin_level];out tags;.c out tags;'%crel,TMP)
      ids=[]
      if d:
        cl=[int(e['tags'].get('admin_level','0') or 0) for e in d['elements'] if str(e['id'])==crel]
        cl=cl[0] if cl else 6
        by={}
        for e in d['elements']:
          try:l=int(e['tags'].get('admin_level'))
          except Exception:continue
          if l>cl and str(e['id'])!=crel:by.setdefault(l,[]).append(str(e['id']))
        for l in sorted(by):
          if 3<=len(by[l])<=150:ids=by[l];break
    if len(ids)<3:open(f+'.none','w').close();print(cid,x['n'],'no kids',flush=True);continue
    q='rel(id:%s);out geom;'%(','.join(ids+([crel] if crel else [])))
    d=ov(q,TMP)
    if not d:print(cid,x['n'],'FAIL geom',flush=True);continue
    r=subprocess.run(['node','o2g.js',TMP,f],capture_output=True,text=True)
    if r.returncode:print('o2g err',r.stderr[-300:]);continue
    g=json.load(open(f))
    print(cid,x['n'],src,len(ids),'polys',len(g['features']),os.path.getsize(f)//1024,'KB',flush=True)
