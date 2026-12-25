import csv,ast,collections
from pathlib import Path
src=Path('rejudge')
d={};idchecks=collections.Counter()
out=open('verdicts.tsv','w');print('set','id','target','actual','intended','target evidence or pending review',sep='\t',file=out)
expect={x[0]:x[1] for x in csv.reader(open('previous/first-disposition.tsv'),delimiter='\t')}
for x in csv.reader(open(src/'runs.tsv'),delimiter='\t'):
 k,n,exp,v,rule,reason,triggered,names,has=x
 lines=(src/(k+'-'+n+'.out')).read_text().splitlines()
 issue='FAILED' if exp=='failed' else 'UNCLEAR'
 matching=[s for s in lines if s.startswith(issue) and (','+s.split(' | ')[1]+',') in (','+names+',')]
 if k in ['live','ux']:
  assert n not in d
  d[n]=exp
  if v==exp and v!='passed':assert matching,(k,n,v)
  elif v!=exp:assert v=='review open'
 if k=='targeted':exp='history only'
 if k=='live-norec':exp='summary'
 if v=='review open':
  matching=[s for s in lines if s.startswith('REVIEW')]
 if not matching:matching=[s for s in lines if s.startswith(('FAILED','UNCLEAR'))]
 print(k,n,exp,v,rule,' // '.join(matching[:3]),sep='\t',file=out)
 idchecks[k,v]+=1
print('distinct 139',len(d),'original predictions',collections.Counter(d.values()))
print(idchecks)
print('Old expectations unchanged',len(expect))
