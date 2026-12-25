"""In C, the paper58 trigger has equal periods and no 50s mark, so only the 300ms interrupted-work reserve applies."""
from pathlib import Path
src=Path('paper67.py').read_text().split("if __name__")[0]
src=src.replace('j.n+=1;j.gate=j.n>=2','j.n+=0;j.gate=False').replace('j.hold=time+r+min(allowance(j)-5000,delay(j,time+r,cohort))','j.hold=time+r+300')
exec(src)
for r in [200,300]:
 results={}
 for ix in combinations(range(8),2):
    o=''.join('UV'[ix.index(i)] if i in ix else 'abcdef'[i-sum(x<i for x in ix)]for i in range(8))
    t=calc('C',o,r=r)
    results[o]=t.counts
 print(r,'failed C counts:',[(o,q)for o,q in results.items() if min(q)<6 or sum(i>=7 for i in q)<4])
