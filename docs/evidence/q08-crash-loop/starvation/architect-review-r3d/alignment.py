from pathlib import Path
src=Path('paper67.py').read_text().split('if __name__')[0]
src=src.replace("limit=80,","limit=80,skip=None,").replace("z=max((k.hold-at", "if skip==(len(deaths),j.id):return z\n            z=max((k.hold-at")
exec(src)
for o,f,D,p in [('XYH',(600,5),3300,(0,1807.5)),('XYZH',(6,6,6),3595,(0,1205,2410)),('XYZH',(30,30,30),3595,(0,0,0)),('XYZH',(60,600,600),2600,(0,1205,2410)),('XYH',(5,6),3595,(0,1807.5))]:
 args=dict(variant='g',faults=[i*1000 for i in f],D=D*1000,offset={k:round(i*1000)for k,i in zip(o,p)},limit=100)
 a=calc('Z',o,**args); print(f,'baseline',a.saves['H'])
 first=False
 for j,t in enumerate(a.trace,1):
    if first:break
    for k in t[2]:
        b=calc('Z',o,skip=(j,k),**args)
        if bool(a.saves['H'])!=bool(b.saves['H']):
            print('one missed alignment',j,k,'at',t[0],t[3][k],'changed to',b.trace[j-1][3][k],'giving',b.saves['H'])
            first=True; break
