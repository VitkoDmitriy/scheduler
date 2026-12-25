# keeps the meaning of the order rule: an unknown order is unclear only if it matters
t=open('check.py').read(); n=lambda x: sum(1 for l in x.split('\n') if l.strip()); b=n(t)
i=t.index("        order = sorted(txs, key=int)"); j=t.index("        versions[s], launches[s]")
t=t[:i]+"""        def saw(v, u):
            return any(sees(c['seen'], u) for c in txs[v])
        rest, order = sorted(txs, key=lambda t: (txs[t][0]['commit_ms'], int(t))), []
        while rest:
            order.append(next((v for v in rest if not any(saw(v, u) for u in rest if u != v)), rest[0]))
            rest.remove(order[-1])
        unseen = [(u, v) for j, v in enumerate(order) for u in order[:j] if not saw(v, u)]
        def turned(u, v):
            i, j = order.index(u), order.index(v)
            before = [k for k in order[i + 1:j] if saw(v, k)]
            return order[:i] + before + [v, u] + [k for k in order[i + 1:j] if k not in before] + order[j + 1:]
        vers, nl_a, ns_a, ad_a, ni_a, e_a, ac_t = replay_sched(s, txs, order)
        known = all(bool(e_a) == bool(replay_sched(s, txs, turned(u, v))[5]) for u, v in unseen)
        rule('The order of the transactions is known or does not matter', True if known else None, s, unseen[:3])
        for tx, name, due, ev, res in e_a:
            rule(name, res if known else None, s, f'due {due}, {ev}')
"""+t[j:]
open('check-D.py','w').write(t); print('lines',b,'->',n(t),'over 120:',sum(len(l)>120 for l in t.split('\n')),'counted total',n(t)+97+134)
o=open('check-976.py').read(); a=o.index("        is_d = isinstance(o, dict)\n"); b=o.index("        rule('A restart takes at most 15 s'"); x=t
i=x.index("        late, okind, die = o.get("); j=x.index("        rule('A restart takes at most 15 s'"); x=x[:i]+o[a:b]+x[j:]
x=x.replace("if d_iv and u_iv else None)\n","if (d_iv is not None and d_iv[0] is not None and u_iv is not None) else None)\n",1); open('cmp-D.py','w').write(x)
