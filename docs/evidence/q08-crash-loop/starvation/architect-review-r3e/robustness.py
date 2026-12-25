from cycle import check
from itertools import permutations,product
for d in ((2399,2400,2401),(2310,2380,2445),(2300,2400,2500),(2399.99,2400,2400.01),(2400,2450,2510),(2400,2401,2402),(2300,2301,2302),(2410,2460,2520)):
    for l in permutations(d):
        print(l,check(ls=dict(zip('abc',l)),n=160))
