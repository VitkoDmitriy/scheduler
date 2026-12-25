from pathlib import Path
from collections import Counter
def lines(f):return Path(f).read_text().splitlines()
def n(f):return sum(1 for x in lines(f) if x.strip())
base=['frozen/'+f for f in 'check.py export.sql record.sql rights.sql'.split()]
print('counted:',[(f,n(f))for f in base])
num=sum(n(f)for f in base)
print('base',num)
audit={'harness.py':{'sampling SQL':[(174,175)],'start check and proof of settlement':[(213,259)],'rights / setup assertions':[(381,389)],'restart test':[(441,450),(701,702)],'success or lost response predicates':[(574,575),(590,592),(595,596)],'observation endpoint / debts':[(94,97),(618,663)]},
'verify_all.py':{'comparison figures':[(182,209)]}}
for file,groups in audit.items():
 data=lines('frozen/'+file);total=sum(1 for x in data if x.strip());taken=0
 for label,pairs in groups.items():
  stats=sum(1 for lo,hi in pairs for line in data[lo-1:hi] if line.strip())
  taken+=stats;num+=stats;print(file,label,pairs,stats,'cumulative',num)
 print(file,'remaining',total-taken)
print('frozen fixture builders, runners',n('frozen/build_u_and_x.py'),n('frozen/run_batches.py'))
print('external harness limits.py',n('limits.py'),'case definitions',n('cases.py'),'fixture app',sum(n(x)for x in Path('fixture-app').glob('*.mjs')))
