from pathlib import Path
src=Path('escape.py').read_text().rsplit('if __name__',1)[0]
exec(src.replace("3660000,2030","4100000,2030").replace("100000]","600000]"))
# X first launches 0,4100,8200,12300 etc. H first interrupted at 4710. Next joint death at 8800.
warm=[4710000];h=4709000
for i in range(11):
 a=calc('Z','XH',variant='g',faults=[600000],rec=True,offset={'X':0,'H':h},warm=warm,limit=3+i)
 warm.append(warm[-1]+300+a.trace[-1][3]['H'][2]+100)
print(warm)
b=trace(warm,h,0)
