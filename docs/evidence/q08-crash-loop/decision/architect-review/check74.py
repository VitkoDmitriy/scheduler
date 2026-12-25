from itertools import permutations
import sys
sys.path.insert(0,'../architect-review-q08-paper67')
from paper67 import calc
for r in (646,647,650,660,1200):
 x=[(o,calc('A',o,r=r,variant='g')) for o in map(''.join,permutations('XLMH'))]
 print(r,'miss',sum(bool(q.fail) for _,q in x),'max',(max((s.saves['M'].get(0),o) for o,s in x)))
