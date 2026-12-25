from paper67 import calc
def show(o,f,**opt):
 a=calc('Z',o,faults=f,**opt)
 print(o,f,opt,'events',len(a.trace),a.saves['H'],a.fail[:1])
 for r in a.trace[-7:]:print(*r)
if __name__=='__main__':
 for align in ('prior','group','both'):
  for n in [2,3]:
   o='XYZ'[:n]+'H'
   for test in ('sync','spread'):
    off={} if test=='sync' else {k:i*3615000//n for i,k in enumerate(o[:-1])}
    for d in [1800,3000,3500,3595,3599]:
     fails=[]
     for f in (5,6,10,14,15,18,30,45,60,90,120,180,240,300,480,600):
      p=calc('Z',o,faults=[1000*f]*n,D=d*1000,offset=off,align=align)
      if not p.saves['H']:fails.append(f)
     print(align,o,test,d,fails)
 show('XYZH',[300000]*3)
