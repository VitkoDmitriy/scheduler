"""Calendar arithmetic, no simulation of any protection policy."""
from itertools import combinations
# Example, mature disruption, times on the service-up clock. One crash per
# culprit per hour with offsets. The 1s runtime is inside the cycle.
for k in [1,2,3,4,6]:
    offsets=range(0,3600,3600//k)
    ts=sorted(3600*t+x for t in range(24) for x in offsets)
    gap=max(b-a for a,b in zip(ts,ts[1:]+[86400]))
    print(k,'sources',len(ts),'crashes per 24 up hours, largest gap',gap,'s')
    assert gap==3600/k
print('3-minute period:',86400//180,'first starts/day if all due times launch')
# Independent finite check on integer phases. Each of m sources has
# exactly one crash per S service-up seconds. W=6 includes all overhead.
# Worst choice of phases minimizes the largest gap. Phase 0 by rotation.
W=6
for m in range(1,5):
    for S in [m*W,m*W+1]:
        def largest(c):
            p=(0,)+c+(S,)
            return max(b-a for a,b in zip(p,p[1:]))
        value=min(largest(c) for c in combinations(range(1,S),m-1))
        assert value==(S+m-1)//m
        print('m',m,'spacing',S,'smallest possible largest cyclic gap',value)
