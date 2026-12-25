from paper67 import calc
from itertools import product
from test67 import show
pairs=[]
for n in [2,3]:
 cases=[]
 for tup in product([5,6,20,60,120,300,600],repeat=n):
  if n==3 and not(tup[0]<=tup[1]<=tup[2]):continue
  for phase in ['sync','spread']:
   ids='XYZ'[:n]
   off={} if phase=='sync'else {k:i*3615000//n for i,k in enumerate(ids)}
   p=calc('Z',ids+'H',variant='g',faults=[1000*x for x in tup],offset=off,limit=110)
   if p.saves['H']:continue
   rec=p.trace[-25:]
   peak=max([v[3]['H'][0]or 0 for v in p.trace])
   low=max([v[3]['H'][0]or 0 for v in rec])
   cases.append((peak,low,tup,phase))
 print(len(cases),'unsaved in 110',n,sorted(cases)[:9])
 if cases:
  peak,low,tup,phase=min(cases)
  off={}if phase=='sync'else {k:i*3615000//n for i,k in enumerate(ids)}
  show(ids+'H',[1000*x for x in tup],D=peak+1000,variant='g',offset=off,limit=110)
show('XYZH',[30000]*3,variant='g')
show('XYH',[6000]*2)
