# Size experiment by architect: how many lines can go without dropping a check? Not the program itself.
t=open('check-976.py').read(); n=lambda x: sum(1 for l in x.split('\n') if l.strip())
def cut(a,b,new,name):
    global t
    i=t.index(a); j=t.index(b,i); before=n(t); t=t[:i]+new+t[j:]; print(f'{name}: {before-n(t)}')
# 1. one order by visibility; a pair that cannot see each other makes the schedule unclear
cut("    def topo(nodes, vis, extra=None):","    by_sched = defaultdict(lambda","",'permutation helper')
cut("        nodes = sorted(txs,","        versions[s], launches[s]","""        order = sorted(txs, key=int)
        order.sort(key=lambda t: sum(any(sees(c['seen'], u) for c in txs[t]) for u in order if u != t))
        seen_all = all(any(sees(c['seen'], u) for c in txs[v]) for i, v in enumerate(order) for u in order[:i])
        rule('The order of the transactions is known', True if seen_all else None, s)
        vers, nl_a, ns_a, ad_a, ni_a, e_a, ac_t = replay_sched(s, txs, order)
        for tx, name, due, ev, res in e_a:
            rule(name, res if seen_all else None, s, f'due {due}, {ev}')
""",'order')
open('check.py','w').write(t); print('check.py now',n(t))
