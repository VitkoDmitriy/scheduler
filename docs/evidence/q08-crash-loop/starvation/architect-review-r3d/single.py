from pathlib import Path
exec(Path('alignment.py').read_text().split('\nfor o,f,D,p')[0])
for f in [(5,30),(6,60),(5,120),(120,6),(300,6),(600,120),(5,5,5),(6,30,30),(30,120,300),(120,300,60),(6,120,6),(120,600,600),(60,600,6),(60,300,300),(60,5,5),(5,60,5),(6,5,15)]:
 n=len(f);o='XYZ'[:n]+'H'
 for D in [3595,3300,2800]:
  args=dict(variant='g',faults=[i*1000 for i in f],D=D*1000,offset={k:3615000*i//n for i,k in enumerate(o[:-1])},limit=100)
  a=calc('Z',o,**args)
  if not a.saves['H']:continue
  for j,t in enumerate(a.trace,1):
    for k in t[2]:
        if t[3][k][2]<10000:continue
        b=calc('Z',o,skip=(j,k),**args)
        if not b.saves['H']:
            print(f,D,'baseline',a.saves['H'],'missed',j,k,'at',t[0],t[3][k],'changed to',b.trace[j-1][3][k],'giving',b.saves['H'])
            print(*b.states[-1]);print(*b.states[-1-n])
            raise SystemExit
print('no adverse witness here')
