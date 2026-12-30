import json
from collections import defaultdict
def load(r):
  try:return json.load(open('r_%s.json'%r))['results']['bindings']
  except:return []
M=defaultdict(lambda:defaultdict(list))
for role in ['hos','hog','leg','ch','jud','leg2','ch2','jud2']:
  for b in load(role):
    iso=b['iso']['value'];iso='UNK' if iso=='XKX' else iso
    g=lambda k:b.get(k,{}).get('value')
    art=g('art');title=art.split('/wiki/')[-1] if art else None
    from urllib.parse import unquote
    rec=dict(q=g('p').split('/')[-1],n=g('pLabel'),img=g('img'),w=unquote(title).replace('_',' ') if title else None,start=(g('start') or '')[:10],body=g('bodyLabel') or '',off=g('offLabel') or '')
    M[iso][role.rstrip('2')].append(rec)
json.dump(M,open('merged_raw.json','w'),ensure_ascii=False,indent=0)
for k in sorted(M):
  v=M[k]
  def s(r):
    xs=sorted({(x['start'],x['n'],x['body'][:25]) for x in v.get(r,[])},reverse=True)[:4]
    return '; '.join('%s %s%s'%(n,st[:4],(' @'+b) if b else '') for st,n,b in xs)
  print(k,'|H',s('hos'),'|G',s('hog'),'|L',s('leg'),'|C',s('ch'),'|J',s('jud'))
