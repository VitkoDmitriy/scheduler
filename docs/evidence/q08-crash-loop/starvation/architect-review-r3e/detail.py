import sys
from hard import hard
from paper68 import calc
def get(i):
 return next((o,q)for t,(o,q)in enumerate(hard(i),1)if t==i)
def show(o,q,N,rows=10,variant='g'):
 a=calc('Z',o,**q,limit=N,variant=variant)
 print(o,q)
 print('saved', {k:len(j.history)for k,j in a.jobs.items()})
 for i in range(max(0,len(a.trace)-rows),len(a.trace)):
    t,x,p,d=a.trace[i]
    print(i+1,t/1000,x,p,' '.join(f"{k}{(d[k][0]or 0)/1000:g}/{d[k][1]}/{a.states[i][j][-2]}/{a.states[i][j][-1]}->{d[k][2]/1000:g}"for j,k in enumerate(o)))
 return a
if __name__=='__main__':
 show(*get(int(sys.argv[1])),int(sys.argv[2]),int(sys.argv[3]))
