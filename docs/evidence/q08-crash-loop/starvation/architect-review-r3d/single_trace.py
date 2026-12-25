from pathlib import Path
exec(Path('alignment.py').read_text().split('\nfor o,f,D,p')[0])
for skip in [None,(22,'X')]:
 a=calc('Z','XYH',variant='g',faults=(5000,30000),offset={'Y':1807500},limit=100,skip=skip)
 print(skip,a.saves['H'])
 for i,r in enumerate(a.trace,1):
  if 18<=i<=26 or i>96:print(i,*r)
