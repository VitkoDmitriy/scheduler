"""Use a deadline for each independent calculation. The caller holds measuring.lock."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import subprocess as sp, sys, time, math
start=time.monotonic()
out=Path('calculation')
out.mkdir()
def command(label,cmd,timeout):
    with open(out/(label+'.txt'),'x') as log:
        x=sp.run(cmd,stdout=log,stderr=sp.STDOUT,timeout=timeout)
    print(label,x.returncode,round(time.monotonic()-start,2),flush=True)
    return x.returncode
def sim(i):
    return command('part'+str(i),[str(exe),str(i)],45)
exe=Path('verify').resolve()
assert not exe.exists()
assert command('build',['clang++','-std=c++17','-O3','verify.cpp','-o',str(exe)],25)==0
try:
    with ThreadPoolExecutor(max_workers=3) as pool:
        err=list(pool.map(sim,range(3)))
    assert err==[0,0,0],err
finally:
    exe.unlink(missing_ok=True)
rows=[]
for i in range(3):
    for line in (out/('part%d.txt'%i)).read_text().splitlines():
        rows.append(tuple(map(int,line.split()[:8])))
assert len(rows)==35 and len(set(v[:2] for v in rows))==35
def upper95(k,n):
    z=1.64485362695
    p=k/n;return 100*(p+z*z/(2*n)+z*math.sqrt(p*(1-p)/n+z*z/(4*n*n)))/(1+z*z/n)
with open('summary.tsv','x') as file:
    print('lo_ms hi_ms trials all7 one6 two6 min_reject combined_reject min_pct combined_pct min_upper_pct combined_upper_pct'.replace(' ','\t'),file=file)
    for x in sorted(rows):
        a,b,n,_,_,_,l,c=x
        print(*x,round(100*l/n,4),round(100*c/n,4),round(upper95(l,n),4),round(upper95(c,n),4),sep='\t',file=file)
print('total runs',sum(x[2] for x in rows))
