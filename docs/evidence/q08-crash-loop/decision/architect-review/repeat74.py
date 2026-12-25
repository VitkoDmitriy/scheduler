"""Only plug the five input periods and lengths into paper67.py, and record crash states."""
import sys,inspect
sys.path.insert(0,'../architect-review-q08-paper67')
from paper67 import calc,inf,Job
trace=[]
def state(jobs,t,down,cap):
    def row(j):
        assert j.run is None and j.due!=None
        assert j.period<=j.length if j.id in 'abc' else not j.history
        age=lambda d:None if d is None else min(cap,t-down-d)
        return (j.id,j.index==1,j.n,j.gate,age(j.first),age(j.recent),None if j.first is None else min(cap,j.recent-j.first),j.duration,t-j.rank,max(j.hold-t,0),max(j.yield_at-t,0))
    trace.append(tuple(row(j) for j in jobs))
text=inspect.getsource(calc)
needle='    offsets=offset or {}'
add="    specs.update({k:(1800000,1000*u+30) for k,u in zip('abc',(2300,2500,2400))})\n"
text=text.replace(needle,add+needle)
step='            time+=r;down+=r'
text=text.replace(step,step+'\n            state(s,time,down,cut)')
exec(text)
z=calc('Z','abcXH',faults=[5000],D=3595000,T=3600000,variant='g',limit=101)
print('H saves',z.saves['H'],'a,b,c saved',[(k,len(z.saves[k])) for k in 'abc'])
print('i death, paid, actual run and strikes per command, idle to next crash')
for i,((t,tr,pay,row),nxt) in enumerate(zip(z.trace,z.deaths[1:]),1):
 if i<20 or i%20==0:print(i,t,pay,[(k,U[0],U[1])for k,U in row.items()],nxt-t)
print('runtime H (ms)',sorted(set(r[-1]['H'][0] for r in z.trace if r[-1]['H'][0]!=None)))
def normalized(j):return j[:2]+(min(j[2],15),)+j[3:]
def key(s):return tuple(normalized(q) for q in s)
for n,x in enumerate(trace,1):
 if n in (14,15,16,17,20):
  print('after',n,'id/first/n/gate/firstAge/latestAge/span/duration/rankAge/hold/gateRemaining',*x,sep='\n')
 if n<len(trace) and all(key(s)==key(x) for s in trace[n:]):
  print('stable at crash',n)
  print('shift of counts',[[b[2]-a[2] for a,b in zip(trace[i],trace[i+1])]for i in [n-1,n,98]])
  break
print('last 3 attempts per command')
for k in 'abcXH':print(k,[(due,at-z.deaths[-2])for due,at in z.jobs[k].launched[-3:]])
