from pathlib import Path
def data(f):return Path(f).read_text().splitlines()
def count(f):return sum(bool(s.strip())for s in data(f))
def scale(f):return sum(len(s)>120 for s in data(f))
root='frozen/'
s=data(root+'harness.py');h={i+1 for i,x in enumerate(s)if x.strip()}
core=0
for n in ['check.py','rights.sql','record.sql','export.sql']:
 print(n,count(root+n),'>120',scale(root+n));core+=count(root+n)
print('core',core)
base='47-49 140-142 175-229 331-341 363-371 514-538 559-571 610-611 665-672'
def span(a):
 return {i for r in a.split()for i in range(int(r.split('-')[0]),int(r.split('-')[-1])+1)}
taken=set()
for a,t in [(base,'claimed, including literal script delimiters and E retry loop'),
 ('113-115','derive half RTT and offset used to translate confirmations, uptime and polls'),
 ('455-463 467','status filter, success and open projections, first_with_recv deciding owes()'),
 ('591-594','choose first final up instant from health HTTP rather than final history'),
 ('82-94 385-389','infer active debts from ledger and inject missing trigger, directly feeds owes()'),
 ('504-513','origin, cutoff and first failed contact for E'),
 ('547 551-553','selection and termination of fixed window'),
 ('653','declare allowed schema'),
 ('788 799','convert and attribute Docker deaths to service')]:
 idx=span(a)&h;assert not idx&taken;taken|=idx;print(a,len(idx),core+len(taken),t)
print('total',core+len(taken),'harness counted',len(taken),'of',len(h),'left',len(h-taken))
for n in ['run_batches.py','verify_all.py','build_u_and_x.py']:print(n,count(root+n))
print('outside tree, scenarios',count('previous/cases.md'))
print('Historical reduction experiment, prior convention')
for n,d in [('check-976',170),('check',134),('check-D',134),('check-B',134),('check-C',131)]:
 print(n,count('size/'+n+'.py')+97+d)
