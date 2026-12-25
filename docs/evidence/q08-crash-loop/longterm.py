"""Calculation, no service. What do limits for the next attempt of a problematic occurrence allow over a long time?
A culprit crashes the service `fault` s after its launch. The service is back after 1 s, and this second does not count
for the rule (criterion v6). Places are free.
Each rule is used up completely: the next launch is as late as the rule allows. L = last crash - first crash of the occurrence.
A service may launch earlier, so this is the best case for quiet time and the worst case for the culprit."""
RULES = {'25 s after each crash': lambda L: 25, '15 min after each crash': lambda L: 900, '1 h after each crash': lambda L: 3600,
         'max(25 s, L)': lambda L: max(25, L), 'max(25 s, L), at most 1 h': lambda L: min(3600, max(25, L)),
         'max(25 s, L), at most 24 h': lambda L: min(86400, max(25, L))}
def crashes(rule, first, fault, end):
    out = [first + fault]
    while out[-1] <= end: out.append(out[-1] + 1 + rule(out[-1] - out[0] - (len(out) - 1)) + fault)
    return out
def done(times, D, start=0):
    """When is a healthy command of D s saved, that is due at `start` and starts again 1.1 s after each crash?"""
    t = start
    for c in times:
        if c <= t: t = max(t, c + 1.1); continue
        if t + D + .1 <= c: return t + D + .1
        t = c + 1.1
    return None
DAY = 86400; END = 12 * DAY; h = lambda s: 'never' if s is None else f'{s:.0f} s' if s < 600 else f'{s/60:.0f} min' if s < 7200 else f'{s/3600:.1f} h'
for n, r in RULES.items():
    one = crashes(r, 0, 1, END)
    print(f'\n{n}\n  crashes in 24 h: one culprit {sum(c <= DAY for c in one)}')
    # two culprits: the second begins with an offset. The highest value among 480 offsets, not a proven maximum
    offs = [0.5 * k for k in range(0, 60)] + [30 * 1.02 ** k for k in range(0, 420)]
    two = [sorted(one + crashes(r, o, 1.5, END)) for o in offs]
    print(f'  crashes in 24 h: two culprits, at most {max(sum(c <= DAY for c in t) for t in two)}')
    for D, name in ((10, '10 s'), (600, '10 min'), (3600, '1 h'), (10800, '3 h'), (86400, '24 h')):
        w = [done(t, D) for t in two]
        print(f'  healthy command of {name:6}: saved after {h(done(one, D)):8} | two culprits, highest found {"never" if None in w else h(max(w))}')
    # Repaired T after the first crash, at any moment and with any earlier waits that the rule allows:
    # last crash c <= T and L <= T, so the next launch is at most rule(T) after the repair.
    print('  cause repaired after 1 min / 1 h / 24 h: next attempt after at most', ' / '.join(h(r(T)) for T in (60, 3600, DAY)))
