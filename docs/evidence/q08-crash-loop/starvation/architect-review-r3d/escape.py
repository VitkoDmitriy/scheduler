from pathlib import Path
# Add a recurring period and administrative restarts preceding the claimed repeating interval, no intervening change of mechanism.
src=Path('paper67.py').read_text().split('if __name__')[0]
src=src.replace('limit=80,','limit=80,warm=(),').replace('180000,2030','3660000,2030').replace("fixed=iter({'C'","fixed=iter(warm or {'C'")
exec(src)
def trace(warm,h,x):
 a=calc('Z','XH',variant='g',faults=[100000],rec=True,offset={'X':x,'H':h},warm=warm,limit=30)
 print('WARM',warm,'offsets',x,h,'save',a.saves['H'],'missed limits',a.fail)
 for r in a.trace[:20]+a.trace[-4:]: print(*r)
 return a
if __name__=='__main__':
 a=trace([1000,5000,9000,20000,40000,90000],0,140000)
 print("separate warmup to put both commands on probation")
 start=4900000;warm=[start];h=start-1000
 for i in range(9):
  j=calc('Z','XH',variant='g',faults=[100000],rec=True,offset={'X':0,'H':h},warm=warm,limit=3+i)
  warm.append(warm[-1]+300+j.trace[-1][3]['H'][2]+1000)
 print('earliest last at 1s',warm)
 # Last is chosen so H is released just after X's first start, at 7320 s
 warm.append(6136000)
 b=trace(warm,h,0)
