from paper67 import calc,short
def show(o,f,**opt):
 a=calc('Z',o,faults=f,**opt)
 print(o,f,opt,'events',len(a.trace),a.saves['H'],a.fail[:1])
 for r,row in zip(a.trace[-8:],a.states[-8:]): print(*r[:3],*row)
if __name__=='__main__':
 for v in ('g','gp','gs','gsp','gspq','g1','g2','g3',''):
  short(v)
 short('g',r=660)
 for n in [2,3]:
  o='XYZ'[:n]+'H'
  for test in ('sync','spread'):
    off={} if test=='sync' else {k:i*3615000//n for i,k in enumerate(o[:-1])}
    for d in [1800,2700,3000,3300,3500,3595,3599]:
     fails=[]
     for f in (5,6,10,14,15,18,30,45,60,90,120,180,240,300,480,600):
      p=calc('Z',o,faults=[1000*f]*n,D=d*1000,offset=off,variant='g')
      if not p.saves['H']:fails.append(f)
     print(o,test,d,fails)
 for o,f in [('XYH',[6000]*2),('XYZH',[300000]*3),('XYZH',[600000]*3)]:
    show(o,f,variant='g')
