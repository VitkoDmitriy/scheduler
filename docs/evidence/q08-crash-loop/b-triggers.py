# Who triggers the crashes in B? Starts per culprit, faults 1 s and 1.5 s after a start, restart 1 s, kills until 75.
def sim(next_start, faults=(1, 1.5), end=75):
    t = [next_start(i, None, 0) for i in (0, 1)]; run = {}; log = []; n = 0
    while True:
        i = min((0, 1), key=lambda x: t[x] if t[x] is not None else 1e9); ts = t[i] if t[i] is not None else 1e9
        j = min(run, key=lambda x: run[x] + faults[x]) if run else None; tc = run[j] + faults[j] if run else 1e9
        if min(ts, tc) >= end: return log
        if ts < tc: run[i] = ts; t[i] = None; continue
        log.append((round(tc, 1), j + 1, [x + 1 for x in sorted(run)])); n += 1
        for x in list(run): t[x] = next_start(x, tc, n)
        run.clear()
u = sim(lambda i, c, n: 0 if c is None else c + 1)
print('recovery at once:', len(u), 'crashes, triggered by culprit 1:', sum(j == 1 for _, j, _ in u), ', by culprit 2:', sum(j == 2 for _, j, _ in u))
T = {0: [0, 6, 22, 47, 76], 1: [0, 3, 19, 44, 76]}; pos = [0, 0]
def table(i, c, n):
    if c is not None: pos[i] += 1
    return T[i][pos[i]]
a = sim(table); print('timetable:', a)
last = {}
for i in (0, 1):   # waits against max(25, trouble), counted without restarts
    cr = [c for c, j, r in a if i + 1 in r]; st = T[i]
    for c, s in zip(cr, st[1:]):
        down = sum(1 for x, _, _ in a if c <= x < s); print(' culprit', i + 1, 'crash', c, 'next start', s, 'counted wait', s - c - down, 'allowed', max(25, c - cr[0] - sum(1 for x, _, _ in a if cr[0] <= x < c)))
