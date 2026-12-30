import json,sys
from qinfo import sparql
qs=json.load(open(sys.argv[1]))
out={}
for s in range(0,len(qs),60):
  ch=qs[s:s+60]
  b=sparql('SELECT ?u ?h ?rank ?st WHERE{VALUES ?u{'+' '.join('wd:'+q for q in ch)+'} ?u p:P6 ?s. ?s ps:P6 ?h; wikibase:rank ?rank. FILTER NOT EXISTS{?s pq:P582 ?e} OPTIONAL{?s pq:P580 ?st}}') or []
  for x in b:
    u=x['u']['value'].rsplit('/',1)[1];h=x['h']['value'].rsplit('/',1)[1]
    r=2 if x['rank']['value'].endswith('PreferredRank') else 1 if x['rank']['value'].endswith('NormalRank') else 0
    out.setdefault(u,[]).append([h,r,x.get('st',{}).get('value','')])
# keep: preferred ones if any; else the latest start; ties keep all
keep={}
for u,L in out.items():
  mr=max(r for _,r,_ in L);L=[x for x in L if x[1]==mr]
  ms=max(st for _,_,st in L)
  keep[u]=[h for h,_,st in L if st==ms] if ms else [h for h,_,_ in L]
json.dump(keep,open(sys.argv[2],'w'))
print(len(keep),sum(1 for v in keep.values() if len(v)>1))
