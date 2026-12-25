import ast,pathlib,subprocess as sp,json,collections
p=pathlib.Path
ass=next(x for x in ast.parse(p('frozen/verify_all.py').read_text()).body if isinstance(x,ast.Assign) and x.targets[0].id=='INTENDED')
rules=ast.literal_eval(ass.value)
e=p('all139');e.mkdir()
counts=collections.Counter()
with open('rejudge.tsv','w') as m:
 for line in p('cases.md').read_text().splitlines()[5:]:
  if not line.startswith('| '):continue
  cid,sc,svc,defect,rule,exp,reason,src=map(str.strip,line.strip('|').split('|'))
  loc=p('copies')/('live' if svc.startswith('live ') else 'ux')/cid
  r=sp.run(['python3','-B','frozen/check.py',str(loc),'frozen/review_benign.json'],capture_output=True,text=True)
  (e/(cid+'.out')).write_text(r.stdout);(e/(cid+'.err')).write_text(r.stderr)
  v=next((l[8:] for l in r.stdout.splitlines() if l.startswith('VERDICT ')),'missing')
  msg=[l for l in r.stdout.splitlines() if l.startswith(('FAILED ','UNCLEAR ','REVIEW '))]
  hit=next((l for l in msg if l.split(' | ')[1] in rules.get(cid,[])),msg[0] if msg else '')
  mark='open' if v=='review open' else ('ok' if exp==v and (exp=='passed' or (hit and hit.split(' | ')[1] in rules.get(cid,[]))) else 'check')
  print(cid,sc,rule,exp,v,mark,hit,reason,sep='\t',file=m,flush=True)
  counts[mark]+=1
print(counts)
