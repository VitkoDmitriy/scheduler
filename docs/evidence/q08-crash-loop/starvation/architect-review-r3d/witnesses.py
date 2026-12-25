"""Check repeating states up to unimportant changes of saturated strike counters."""
from paper67 import calc
def example(faults,offsets,D,r=300,verbose=True):
 n=len(faults); order='XYZ'[:n]+'H'; opt=dict(variant='g',faults=[round(i*1000)for i in faults],offset={k:round(1000*t)for k,t in zip(order,offsets)},D=D*1000,r=r)
 a=calc('Z',order,limit=110,**opt)
 if a.saves['H']:return 'finished'
 # Once all are mature, compare strike increments within the fault set. H is never tied with them on duration.
 i=109-n
 s,t=a.states[i],a.states[-1]
 diff=[v[0]-u[0]for u,v in zip(s,t)]
 stable=diff==[1]*n+[0] and min(q[0]for q in s[:-1])>=13 and all(m[1:]==z[1:]and z[5]==3615000 for m,z in zip(s,t))
 stable=stable and all(row[-1][1]>max(y[1]for y in row[:-1])for row in a.states[i:]) and not a.fail
 if not stable:return 'open'
 if verbose:
    print('faults phase duration r',faults,offsets,D,r,'first cycle index counted from 0',next(x for x in range(110-n)if all(u[1:]==v[1:] for u,v in zip(a.states[x],s))and min(y[0]for y in a.states[x][:-1])>=13))
    print('maximum H time before death',max(t[3]['H'][0]or 0 for t in a.trace))
    for x,y in zip(a.trace[i:],a.states[i:]):print(*x[:3],*y)
 return 'repeated'
if __name__=='__main__':
 for f,off,d in [([600,5],[0,1807.5],3300),([30,30,30],[0,0,0],3595),([60,600,600],[0,1205,2410],2600)]:
    print(example(f,off,d))
    for r in (200,300,400):
        for delta in (-10,0,10):
            print('r, offset delta',r,delta,example(f,[max(0,t+i*delta) for i,t in enumerate(off)],d,r,False))
 print('check corrected first launch time')
 t=calc('Z','XH',variant='g',faults=[1000],rec=True,D=600000,limit=4)
 print(t.jobs['X'].launched,t.fail)
