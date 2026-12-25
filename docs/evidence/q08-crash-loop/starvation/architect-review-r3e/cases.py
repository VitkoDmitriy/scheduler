from paper68 import calc,short
def five(v='g',limit=200):
 setups=[('XYH',[600,5],[0,1807.5],3300),('XYZH',[30]*3,[0]*3,3595),('XYZH',[60,600,600],[0,1205,2410],2600)]
 for o,f,off,d in setups:
    yield calc('Z',o,faults=[z*1000 for z in f],offset={k:int(z*1000)for k,z in zip(o,off)},D=d*1000,variant=v,limit=limit)
 for p,f,t,x,h in [(3660,100,[1000,5000,9000,20000,40000,90000],140,0),(4100,600,[4710000,4710400,4710800,4716200,4726600,4747000,4777900,4839400,4962100,5207200,5697100,6676600],0,4709)]:
    yield calc('Z','XH',variant=v,faults=[f*1000],rec=True,offset={'X':x*1000,'H':h*1000},warm=t,period=p*1000,limit=limit)
if __name__=='__main__':
 for v in ('g','gs','gp','gsp','g2','ge','gb','gu'):
  short(v)
  for i,a in enumerate(five(v)):
   print(v,i+1,'save',a.saves['H'],'deaths',len(a.trace),'max',max(a.waits,default=None),'late',len(a.fail),'last',a.states[-1])
   if v=='g' and not a.saves['H']:
    for r in a.trace[-5:]:print(r)
