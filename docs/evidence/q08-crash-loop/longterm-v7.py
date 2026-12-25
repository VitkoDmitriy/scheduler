"""Calculation, no service. The limit of v7 used up completely: wait = min(max(25, k x (T + 15)), max(25, trouble of the schedule)) seconds.
One service, one clock u that stops during a restart (1 s). Wall time = u + 1 s for each crash before.
A culprit crashes the service 1 s after a start. A crash interrupts every culprit that is running. Free places.
All culprits owe their due time 0, their first starts are spread at random over 4,000 s.
lasting:   every start crashes.   recurring: the first start of each due time (every 180 s of wall time) crashes, the recovery takes 2 s and succeeds.
T = longest time limit of the active schedules. A healthy command of D s starts 0.1 s after a crash and needs 0.1 s to save."""
import random
DAY = 86400; random.seed(1)
def crashes(kind, k, T, offs, days, cap=True, per='schedule', fault=1, period=180):
    C = max(25, k * (T + 15)) if cap else 1e18
    nxt = {i: o for i, o in enumerate(offs)}; wall = {}; now = 0; first = {}; run = {}; out = []; owed = set()   # out: crash times in u
    end = days * DAY
    while True:
        for x, d in wall.items(): nxt[x] = max(now, d - len(out))   # due times follow the wall clock
        i = min(nxt, key=nxt.get) if nxt else None; ts = nxt[i] if nxt else 1e18
        j = min(run, key=lambda x: run[x][0]) if run else None; te = run[j][0] if run else 1e18
        if min(ts, te) + len(out) > end: return out
        now = min(ts, te)
        if ts < te:                                                   # a start
            del nxt[i]; wall.pop(i, None); rec = kind == 'recurring' and i in owed; run[i] = (ts + (2 if rec else fault), rec); continue
        if run[j][1]:                                                 # a recovery that succeeds. The latest due time follows
            del run[j]; owed.discard(j); w = te + len(out); start = (w // period) * period
            last_due[j] = start if start > last_due.get(j, -1) else start + period; wall[j] = last_due[j]; continue
        out.append(te)                                                # a crash
        for x in list(run):
            if per == 'occurrence' and not run[x][1]: first.pop(x, None)
            first.setdefault(x, te); nxt[x] = te + min(C, max(25, te - first[x])); owed.add(x)
        run.clear()
def saved(cs, D):
    t = 0
    for n, c in enumerate(cs):
        if t + D + .1 <= c: return t + D + .1 + n
        t = c + .1
h = lambda s: 'NEVER' if s is None else f'{s:.0f} s' if s < 120 else f'{s/60:.0f} min' if s < 7200 else f'{s/3600:.1f} h'
if __name__ == '__main__':
    last_due = {}
    print('Check against architect-review: one lasting culprit, 3,595 s saved after', round(saved(crashes('lasting', 1, 3600, [0], 2), 3595), 1), 's (10,517.2 expected)')
    print('T = 1 h, one week. Highest value among 200 random starts of the culprits, not a proven maximum')
    for name, kind, kw in (('v6', 'recurring', dict(cap=False, per='occurrence')), ('v7', 'recurring', {}), ('v6', 'lasting', dict(cap=False)), ('v7', 'lasting', {})):
        for k in (1, 2, 3):
            v = {600: [], 3595: []}; n1 = []; n7 = []
            for _ in range(200 if k > 1 else 1):
                last_due.clear(); offs = [0] + [random.uniform(0, 4000) for _ in range(k - 1)]
                if kind == 'recurring': last_due.update({i: 0 for i in range(k)})
                cs = crashes(kind, k, 3600, offs, 7, **kw); wall = [c + n for n, c in enumerate(cs)]
                n1.append(sum(c <= DAY for c in wall)); n7.append(sum(c > 6 * DAY for c in wall))
                for d in v: v[d].append(saved(cs, d))
            m = {d: None if None in x else max(x) for d, x in v.items()}
            print(f'  {kind:9} {name} k={k}  crashes day 1: {max(n1):4}, day 7: {max(n7):4} | 10 min: {h(m[600]):7} | 3,595 s: {h(m[3595]):7}')
    print('T = 24 h, one lasting culprit: command of 23.9 h saved after', h(saved(crashes('lasting', 1, DAY, [0], 30), 86040)))
