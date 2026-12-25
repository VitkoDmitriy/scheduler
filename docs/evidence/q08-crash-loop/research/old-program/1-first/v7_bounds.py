#!/usr/bin/env python3
"""Exact calculations for Q08 v7: recurring 3-min crasher and finite upper bounds with k culprits."""

# 1. Recurring first-attempt crasher: period P = 180 s, crashes at 1 s on attempt 1, succeeds on attempt 2
crashes_per_day_3min = 86400 // 180
max_uninterrupted_3min = 180 - 1  # ~179 s (< 10 min = 600 s!)
print(f'3-min recurring crasher: {crashes_per_day_3min} crashes/day, max uninterrupted gap ~{max_uninterrupted_3min} s (10-min job = 600 s -> 0 completions)')

# 2. Finite per-schedule upper bound U with k independent staggered culprits
# Cycle length P = U + r + c (restart r=1 s, crash-after c=1 s).
# Evenly staggered k culprits: gap between consecutive crashes is (U + c - (k - 1)*r) / k = (P/k) - r.
def max_gap_staggered(U, k, r=1.0, c=1.0):
    P = U + r + c
    return P / k - r

def min_U_for_k(T_cmd, k, s=15.0, r=1.0, c=1.0):
    # Need (U + r + c)/k - r >= T_cmd + s  =>  U >= k*(T_cmd + s + r) - r - c
    return k * (T_cmd + s + r) - r - c

for label, T_cmd in [('1h default', 3600), ('24h max', 86400)]:
    U_single = T_cmd + 15
    print(f'\n--- {label} (T_cmd={T_cmd}s), naive cap U = T_cmd + 15 = {U_single}s ---')
    for k in [1, 2, 3]:
        g = max_gap_staggered(U_single, k)
        need = min_U_for_k(T_cmd, k)
        ok = g >= T_cmd + 15
        print(f'  k={k}: staggered max gap = {g:.1f}s ({g/60:.2f} min) -> fits T_cmd+15? {ok}; min U for k={k} = {need:.0f}s ({need/3600:.3f} h)')

# 3. Unbounded proportional wait (v6: wait = max(25, trouble)) with k=2 independent culprits
# Worst-case staggered geometric series: culprit 1 crashes at t_n, culprit 2 at midpoints.
# Over 24 h (86400 s), each culprit has 13 crashes -> 26 total crashes in 24 h.
# Wait intervals of one culprit: 25, 25, 50, 100, 200, 400, 800, 1600, 3200, 6400, 12800, 25600, 51200...
# Even if culprit 2 splits every interval in half, max gap in 24 h is >= 25600/2 = 12800 s (3.55 h), and grows without bound as t -> inf.
ts = [1.0]
t = 1.0
while t < 86400:
    trouble = t - ts[0]
    w = max(25.0, trouble)
    t = t + 1.0 + w + 1.0  # restart 1s + wait w + crash 1s
    if t < 86400:
        ts.append(t)
gaps_1 = [ts[i+1] - ts[i] - 1.0 for i in range(len(ts) - 1)]
print(f'\nProportional (v6) 1 culprit in 24h: {len(ts)} crashes, largest gap before 24h = {max(gaps_1):.0f}s ({max(gaps_1)/3600:.2f}h); trailing gap to 24h = {86400 - ts[-1] - 1:.0f}s')
print(f'With k=2 worst-case staggered proportional culprits: largest gap in [0, 24h] >= {max(gaps_1)/2:.0f}s ({max(gaps_1)/7200:.2f}h); reaches 24h uninterrupted within ~{2*86400/3600:.0f}h–{4*86400/3600:.0f}h.')
