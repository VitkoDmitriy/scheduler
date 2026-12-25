import json,pathlib,hashlib
def read(k):
 p=pathlib.Path('copies/live')/k
 r=json.load(open(p/'record.json'));a=r['anchor_s']*1000
 c=list(map(json.loads,open(p/'change.jsonl')));t=json.load(open(p/'final_tables.json'))
 return p,r,a,c,t
if __name__=='__main__':
 p,r,a,c,t=read("PA"); print(r['record_proof']); print(hashlib.sha256((p/'change.jsonl').read_bytes()).hexdigest())
 print(r['history']['fast'].keys());print(r['history']['fast']['attempts'][0]);print([x for x in c if x['tbl']=='attempt' and x['op']=='UPDATE'][0])
 for k in 'PC PB PD PE1 PE3 PE4 PF'.split():
  p,r,a,c,t=read(k)
  print(k,'kill',[(l['trigger'],l['t_s']) for l in r['kills']])
  for n,x in r['ledger'].items():
   if n.startswith('culprit') or k=='PC' or k=='PD' and n=='long':print(n,[(w[0],(int(w[1])-a)//1000,(int(w[2])-a)/1000) for w in x if n.startswith('culprit') or w[0]=='E'][:11])
  if k[1]=='E':print(r['e_stats'])
  if k=='PF':print(next(x for x in r['http_polls'] if x['waiting']))
