# Instrument only the independent calendar. Compare decision states after all
# interrupted schedules are updated, before accepting and launching anything.
from pathlib import Path
from io import StringIO
import inspect,paper68
from paper68 import inf,Job
src=inspect.getsource(paper68.calc)
def signature(o,s,time,down,cut):
 out=[]
 for j in s:
  # all jobs due continuously once running: period <= runtime for helpers,
  # X (and Y,Z when present) never save, H has not completed yet
  assert j.due!=None and j.run is None
  if j.id.islower():assert j.period<=j.length
  else:assert not j.history
  age=lambda d:None if d is None else min(cut,time-down-d)
  out.append((j.id,j.index==1, j.n if j.id.islower()else min(15,j.n),min(2,j.solo),j.credit,j.gate,
     age(j.first),age(j.recent), None if j.first is None else min(cut,j.recent-j.first),
     j.duration,time-j.rank,max(j.hold-time,0),max(j.yield_at-time,0)))
 return tuple(out)
exec(src.replace('            time+=r;down+=r','            time+=r;down+=r\n            states_extra.append(signature(order,s,time,down,cut))'))
def check(o='abcXH',p=1800,d=2400,f=5,h=3595,r=300,n=125,v='g',full=False,ls=None,ofs=None):
    global states_extra
    states_extra=[]
    if ls is None:ls={c:d for c in o if c.islower()}
    a=calc('Z',o,faults=[int(f*1000)]+[30000 for c in o if c in 'YZ'],others={c:(p*1000,int(l*1000)+30) for c,l in ls.items()},D=h*1000,limit=n,variant=v,r=r,offset=ofs)
    if a.saves['H']: return 'saved', a.saves['H']
    matches={}
    for i,sig in enumerate(states_extra,1):
        if sig in matches:
            j=matches[sig]
            if full:
                print('orders',o,'p',p,'helper durations',ls,'fault',f,'H',h,'restart ms',r,'variant',v)
                print('states after crash',j,'and',i,'ms',a.deaths[j-1],a.deaths[i-1])
                print('sigs',sig)
                for a0 in (j,i):
                    print('after',a0,'untruncated counts',[(c,row[0],row[-2])for c,row in zip(o,a.states[a0-1])])
                for b in range(i):
                    t,x,pay,details=a.trace[b]
                    print('crash',b+1,t/1000,'trigger',x,'charged',pay,'ran ms',[details[c][0]for c in o],'new hold ms',[details[c][2]for c in o])
            return 'repeat',j,i, max(a.trace[b][3]['H'][0]or 0 for b in range(j,i)),max(a.trace[b][3]['H'][0]or 0 for b in range(j))
        matches[sig]=i
    return 'unknown'
if __name__=='__main__':
    print(check(full=True))
    for o in ['abcXH','abcXYH','abcXYZH']:
      for v in ['g','gs','gp','gsp','gb','ge','gu','g2','gq']:
        print('cross',o,v,check(o=o,v=v))
    for options in (dict(p=60),dict(p=1),dict(r=200),dict(r=400),dict(f=6),dict(f=30),dict(h=1800),dict(h=300),
                    dict(ls=dict(a=2310,b=2380,c=2445)),dict(ls=dict(a=2380,b=2400,c=2410)),dict(ofs=dict(a=0,b=200,c=250,X=300,H=500))):
        print('sensitivity',options,check(**options))
