import collections
from importlib import import_module
f=import_module('c-floor')
for a,b in ((.15,.25),(.25,1.0),(1.0,2.0)):
    N=20000; c=collections.Counter(min(f.run(50000+k,a+(b-a)*k/N)) for k in range(N))
    print(f'{a:4.2f}-{b:4.2f} s, {N} runs: ',' '.join(f'{n}: {c[n]}' for n in sorted(c)),flush=True)
