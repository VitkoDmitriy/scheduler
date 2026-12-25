"""Calculation, no service. Can waits have an upper limit, and still every healthy command completes?
k schedules crash the service, each 1 s after a start. After its own crash a schedule waits w, then its recovery SUCCEEDS (2 s),
and its next due time (every 180 s) crashes again. The service is back after 1 s. A healthy command of D s starts again after each crash.
T = longest time limit of the active schedules, C = T + 15 s."""
import random
def run(k, D, wait, offs, end, period=180, first_only=True):
    ev = [(o, i) for i, o in enumerate(offs)]; first = [None]*k; last = [None]*k; crashes = []
    import heapq; heapq.heapify(ev)
    while ev:
        t, i = heapq.heappop(ev)
        if t > end: break
        c = t + 1; crashes.append(c)
        if first[i] is None or c - last[i] > wait.reset: first[i] = c     # a long time without a crash ends the trouble
        last[i] = c
        r = c + 1 + wait(c - first[i])                                     # recovery, succeeds after 2 s
        nxt = r + 2 if first_only else r
        if first_only: nxt = max(nxt, (int(nxt // period)) * period if (nxt // period) * period > t else ((nxt // period) + 1) * period)
        heapq.heappush(ev, (nxt, i))
    cs = sorted(crashes); t = 0
    for c in cs:
        if t + D + .1 <= c: return t + D, cs
        t = max(t, c + 1.1)
    return None, cs
class W:
    def __init__(s, f, reset): s.f, s.reset = f, reset
    def __call__(s, L): return s.f(L)
H = 3600; T = H; C = T + 15; END = 30 * 86400; random.seed(1)
h = lambda x: 'NEVER in 30 days' if x is None else f'{x/60:.0f} min' if x < 7200 else f'{x/H:.1f} h'
print('Your example: one schedule, every 3 min, the first attempt crashes, the recovery succeeds. Healthy command of 10 min, limit 1 h')
for n, w in (('recovery at once', W(lambda L: 0, 1e18)), ('v6: trouble per occurrence, so at most 25 s', W(lambda L: 25, 1e18)),
             ('trouble per schedule, at most T + 15 s', W(lambda L: min(C, max(25, L)), C + 200))):
    d, cs = run(1, 600, w, [0], END); print(f'  {n:46} {sum(c <= 86400 for c in cs):4} crashes on day 1, {len(cs)/30:6.1f} a day over 30 days, healthy: {h(d)}')
print('k schedules, waits at the cap, evenly spread or random starts. Healthy command of 1 h (3,595 s)')
for k in (1, 2, 3, 5):
    for name, cap in (('T + 15 s', C), ('k x (T + 15 s)', k * C)):
        worst = 0; bad = 0; n = 300
        for j in range(n):
            offs = [i * cap / k for i in range(k)] if j == 0 else [random.uniform(0, cap) for _ in range(k)]
            d, cs = run(k, 3595, W(lambda L: cap, 1e18), offs, END / 3, first_only=False)
            bad += d is None; worst = max(worst, d or 0)
        print(f'  k={k} cap {name:15} never completes in {bad:3} of {n} patterns, otherwise at the latest after {h(worst)} (2 x cap = {h(2*cap)})')
