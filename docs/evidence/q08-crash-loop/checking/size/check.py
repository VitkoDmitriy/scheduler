"""Judges one recorded run. Usage: check.py RUN_DIRECTORY [REVIEW.json]
All times are seconds after the anchor on the clock of the Docker VM. A time that is not known exactly is an interval
(earliest, latest). Every rule answers True, False or None (the evidence does not decide it)."""
import json, statistics, sys
from bisect import bisect_right
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

# ---------- Limits of criterion v7.1 ----------
MINUTES = {'fast': range(26, 60, 2), 'medium': range(30, 56, 6)}
LATER = {'fast': range(40, 74, 2), 'medium': range(42, 74, 6)}
HEALTHY = {'fast': (2, 0.2), 'medium': (6, 2), 'long': (30, 10)}                      # period, duration
LIMITS = {   # after the due time: latest saving = grace + duration; least saved results of the counted due times; most missing in a row
    'A': dict(end=60, grace=15, count=MINUTES, least={'fast': 14, 'medium': 4}, row=1, culprits={'culprit': 3}, T=3600),
    'B': dict(end=75, grace=30, count=LATER, least={'fast': 14, 'medium': 5}, row=1, culprits={'culprit1': 3, 'culprit2': 3}, T=3600),
    'C': dict(end=62, shorts=6, each=6, sevens=4, window=40, long_by=59),
    'D': dict(end=60, grace=15, count=MINUTES, least={'fast': 17, 'medium': 5}, row=0, last_kill=True),
    'E': dict(end=40, confirm=15),
    'F': dict(end=60, grace=15, first={'long': 25}, count=MINUTES, least={'fast': 14, 'medium': 4}, row=1, culprits={'culprit': 4}, T=20, starts=2)}
RESTART, FLOOR, SPARE, SETTLE, SILENT, LINE = 15, 25, 15, 5, 2, 0.05
FINAL = {'success', 'failed', 'interrupted', 'not started'}

findings, unreviewed = [], []
def rule(name, result, where='', evidence=''):
    findings.append((name, result, where, evidence))
def at_most(time, limit):
    return True if time[1] <= limit else False if time[0] > limit else None
def at_least(count, least):
    return True if count[0] >= least else False if count[1] < least else None

# ---------- Input ----------
run = Path(sys.argv[1]); data = json.loads((run / 'record.json').read_text())
review = json.loads(Path(sys.argv[2]).read_text()) if len(sys.argv) > 2 else {}
kind, anchor, calm = data['kind'][0], data['anchor_s'], data['no_kills']
limits, history, period = LIMITS[kind], data['history'], {s: h['period'] / 1000 for s, h in data['history'].items()}
def vm(ms): return ms / 1000 - anchor
offsets = [(p['offset_mid_ms'] - p['half_rtt_ms'], p['offset_mid_ms'] + p['half_rtt_ms']) for p in data['clock_probes']]
SHIFT = min(o[0] for o in offsets) / 1000, max(o[1] for o in offsets) / 1000            # VM minus host
def host(seconds): return seconds + SHIFT[0], seconds + SHIFT[1]
kills = [vm(e['time_vm_ms']) for e in data['container_events'] if e['action'] == 'die']
def lsn(text): return int(text.split('/')[0], 16) << 32 | int(text.split('/')[1], 16)
def sees(snapshot, tx):
    low, high, open_ = snapshot.split(':')
    return int(tx) < int(high) and tx not in open_.split(',')

# ---------- Is the record complete? ----------
proof = data['record_proof'].get('end', {}); file = run / 'change.jsonl'
changes = [json.loads(line) for line in file.read_text().splitlines()] if file.exists() else []
tables = json.loads((run / 'final_tables.json').read_text())
def rows(list_): return sorted(json.dumps(r, sort_keys=True) for r in list_)
rebuilt, unbroken = defaultdict(list), True
for c in changes:
    if c['old']:
        unbroken = unbroken and c['old'] in rebuilt[c['tbl']]
        if c['old'] in rebuilt[c['tbl']]: rebuilt[c['tbl']].remove(c['old'])
    if c['new']: rebuilt[c['tbl']].append(c['new'])
complete = bool(changes) and unbroken and proof.get('open_transactions') == 0 and proof.get('fsync', 'on') == 'on' \
    and not proof.get('ddl_events') and proof.get('sha256_match') and proof.get('change_count_db') == len(changes) \
    and all(t['persistence'] == 'p' for t in proof['tables']) and all(t['enabled'] == 'O' for t in proof['triggers']) \
    and all(c['commit_ms'] for c in changes) and all(rows(rebuilt[t]) == rows(tables[t]) for t in tables)
rule('The database record is complete', complete or None)

# ---------- When was a transaction saved? From its commit time to the reading that proves it is on disk ----------
readings = [json.loads(line) for line in (run / 'snapshots.jsonl').read_text().splitlines()] if changes else []
def saved(tx, commit_ms):
    first = next((i for i, r in enumerate(readings) if sees(r['snap'], tx)), None)
    if first is None: return vm(commit_ms), float('inf')
    target = lsn(readings[first]['written'])
    return vm(commit_ms), next((vm(r['at_vm_ms']) for r in readings[first:] if lsn(r['disk']) >= target), float('inf'))

# ---------- Replay: is every transaction allowed in the state that it found? ----------
by_schedule = defaultdict(lambda: defaultdict(list))
for c in changes:
    row = c['new'] or c['old']; by_schedule[row.get('sched') or row['id']][c['tx']].append(c)
versions, success, launches = defaultdict(list), defaultdict(dict), defaultdict(list)     # launches: committed attempts
for s, transactions in by_schedule.items():
    order = sorted(transactions, key=lambda t: (sum(sees(transactions[t][-1]['seen'], o) for o in transactions if o != t), int(t)))
    now = {'state': None, 'cursor': None, 'occ': {}, 'attempt': {}, 'until': None}
    for before, tx in zip([None] + order, order):
        if before: rule('The order of the decisions is known', sees(transactions[tx][-1]['seen'], before) or None, s, f'{before}, {tx}')
        old = now; now = {**old, 'occ': dict(old['occ']), 'attempt': dict(old['attempt'])}; when = saved(tx, transactions[tx][0]['commit_ms'])
        def allowed(name, ok, due=''): rule(name, bool(ok), s, f'due {due}, committed {when[0]:.3f}')
        for c in transactions[tx]:
            new = c['new']
            if c['tbl'] == 'sched' and new: now.update(state=new['state'], cursor=vm(new['cursor']), until=new.get('held_until'))
            if c['tbl'] in ('occ', 'attempt'):
                key = vm((new or c['old'])['due']) if c['tbl'] == 'occ' else c['old']['id'] if not new else new['id']
                allowed('History is never removed', new, key)
                if new: now[c['tbl']][key] = new
        for due, o in now['occ'].items():
            if due not in old['occ']:
                decided = vm(o['accepted'])
                allowed('Accepted only when the one before is finished', all(p['state'] != 'open' for p in old['occ'].values()), due)
                allowed('Accepted is the latest due time', due <= decided < due + period[s] and decided <= when[0] + 0.001, due)
                allowed('Nothing is accepted while paused or deleted', old['state'] == 'active', due)
            elif old['occ'][due]['state'] != 'open':
                allowed('A finished due time does not change', o['state'] == old['occ'][due]['state'], due)
        for a, row in now['attempt'].items():
            due, was = vm(row['due']), old['attempt'].get(a)
            if not was:
                others = [x['state'] for x in old['attempt'].values() if x['due'] == row['due']]
                allowed('A new attempt needs an open due time', now['occ'].get(due, {}).get('state') == 'open' and old['state'] == 'active', due)
                allowed('No attempt next to another or after a success', not {'running', 'success'} & set(others), due)
                launches[s].append({'id': a, 'due': due, 'commit': when[0], 'number': len([x for x in others if x != 'not started'])})
            elif was['state'] in FINAL: allowed('A finished attempt does not change', row == was, due)
            elif row['state'] == 'success': success[s][due] = when
        done = [vm(a['due']) for a in now['attempt'].values() if a['state'] == 'success']
        allowed('A due time is a success exactly when an attempt was', all((o['state'] == 'success') <= (d in done) for d, o in now['occ'].items()))
        versions[s].append((when, now))
    for a in now['attempt'].values():
        for launch in launches[s]:
            if launch['id'] == a['id']: launch.update(row=a)
    explained = set(now['occ']) | {vm(g['first']) + i * period[s] for g in tables['gap'] if g['sched'] == s for i in range(g['count'])}
    missing = [i * period[s] for i in range(int(now['cursor'] // period[s]) + 1) if i * period[s] not in explained]
    rule('Every due time is accepted or skipped with a reason', not missing, s, missing[:5])
def result(s, due): return success[s].get(due, (float('inf'),) * 2)

# ---------- The real commands: one start for each attempt, right key, right result ----------
starts = defaultdict(list)
for s, lines in data['ledger'].items():
    for line in lines:
        due, t = vm(int(line[1])), vm(int(line[2]))
        if line[0] == 'E':
            if starts[s]: starts[s][-1].update(end=t, code=line[3])
            continue
        iso = datetime.fromtimestamp(int(line[1]) / 1000, timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.000Z')
        rule('Key and due time of the command', line[3:5] == [f'{s}/{iso}', iso], s, line[3:5])
        previous = starts[s][-1] if starts[s] else None
        if previous: rule('Commands of a schedule never overlap', 'end' in previous or any(previous['t'] <= k <= t + 0.001 for k in kills), s, f'{due}, {t:.3f}')
        attempt = next((a for a in reversed(launches[s]) if a['due'] == due and a['commit'] < t + 0.001), None)
        if complete: rule('A command starts only after its attempt is saved, once', bool(attempt) and 'start' not in attempt, s, f'due {due}, started {t:.3f}')
        starts[s].append({'due': due, 't': t}); (attempt or {}).update(start=starts[s][-1])
    for a in launches[s]:
        row, start = a.get('row', {}), a.get('start', {}); end = start.get('end'); where = f"due {a['due']}, attempt {a['commit']:.3f}"
        if row.get('state') in ('success', 'failed'):
            rule('A result needs the end of the command', end is not None and row['code'] == f"exit {start.get('code')}" and (row['state'] == 'success') == (start.get('code') == '0'), s, where)
            if end is None: continue
            rule('Healthy commands never fail', row['state'] == 'success', s, where)
            rule('The end in the history is not before the real end', vm(row['ended']) + 0.001 > end, s, where)
            if row['state'] == 'success': rule('Saved only after the end', success[s][a['due']][0] >= end, s, where)
            rule('The duration is that of this attempt', end - start['t'] - 0.002 <= row['ran'] / 1000 <= vm(row['ended']) - a['commit'] + 0.002, s, where)
        if row.get('state') == 'interrupted': rule('Interrupted only by a crash', any(a['commit'] <= k for k in kills), s, where)
running = sorted((x['t'], s, x.get('end') or next((k for k in kills if k >= x['t']), float('inf'))) for s in starts for x in starts[s])
for t, s, _ in running:
    rule('Never more commands than places', sum(a <= t < b for a, _, b in running) <= data['places'], s, f'{t:.3f}')

# ---------- What the service says over HTTP ----------
messages = set()
for p in data['http_polls'] + [dict(sched=s, t_send_ms=data['history_read'][s][0], t_recv_ms=data['history_read'][s][1], status=200, state=h['state'], waiting=h['waiting'],
        awaiting=h['awaiting'], saved_dues=[a['due'] for a in h['attempts'] if a['state'] == 'success']) for s, h in history.items()]:
    s, sent, received = p['sched'], vm(p['t_send_ms']) + SHIFT[0], vm(p['t_recv_ms']) + SHIFT[1]
    if p['status'] != 200 or not complete: continue
    ends = [v[0][1] for v in versions[s][1:]] + [float('inf')]
    possible = [v[1] for v, end in zip(versions[s], ends) if v[0][0] <= received and end >= sent]
    settled = [v for v in possible if versions[s][[x[1] for x in versions[s]].index(v)][0][1] <= sent - SILENT]
    def said(name, ok): rule(name, bool(ok), s, f'answer {sent:.3f} to {received:.3f}')
    said('The state is true', any(v['state'] == p['state'] for v in possible))
    told = {vm(d) for d in p['saved_dues']}
    said('Saved results are shown, and only those', {d for d, w in success[s].items() if w[1] <= sent} <= told <= {d for d, w in success[s].items() if w[0] <= received})
    wait = p['waiting']; idle = [v for v in settled if any(o['state'] == 'open' for o in v['occ'].values()) and not any(a['state'] == 'running' for a in v['attempt'].values())]
    if wait:
        fits = [v for v in possible if v['occ'].get(vm(wait['due']), {}).get('state') == 'open']
        tried = [any(a['due'] == wait['due'] and a['state'] == 'interrupted' for a in v['attempt'].values()) for v in fits]
        said('A wait belongs to an accepted due time', fits)
        said('A recovery is not called a first attempt', not fits or (wait['next'] == 'first attempt') in [not t for t in tried])
        said('A known end of the wait is shown', not fits or any((v['until'] or None) == wait['until'] or not v['until'] for v in fits))
        messages.add((s, p['state'], wait['next'], wait['because'] or ''))
    if len(settled) == len(possible) == 1:
        said('A wait of more than 2 s is shown with its reason', not idle or (wait and wait['because']))
        due = [settled[0]['cursor'] + period[s] * (i + 1) for i in range(int((sent - SILENT - settled[0]['cursor']) // period[s]))]
        said('Waiting due times are shown', p['state'] != 'active' or set(due) <= {vm(d) for d in p['awaiting']})
for s, h in history.items():
    messages |= {(s, h['state'], 'skipped', g['why']) for g in h['gaps']} | {(s, h['state'], o['state'], o['reason']) for o in h['occurrences'] if o['reason']}
for m in sorted(messages):
    verdict = review.get(' | '.join(m))
    if verdict is None: unreviewed.append(' | '.join(m))
    else: rule('The message is true (reviewer)', verdict, m[0], ' | '.join(m))

# ---------- Numerical limits ----------
def number(s, dues, until):
    """How many of these due times were saved in time: (certainly, possibly)"""
    return tuple(sum(at_most(result(s, d), until) in sure for d in dues) for sure in ((True,), (True, None)))
def longest_gap(s, dues, until):
    times = [0] + sorted(result(s, d)[0] for d in dues if result(s, d)[0] <= until) + [until]
    return max(b - a for a, b in zip(times, times[1:]))
def in_a_row(s, dues, until, possible):
    longest = here = 0
    for d in dues:
        here = 0 if at_most(result(s, d), until) in possible else here + 1; longest = max(longest, here)
    return longest
def counted(name, s, dues, until, least, row):
    count, rows_ = number(s, dues, until), [in_a_row(s, dues, until, p) for p in ((True,), (True, None))]
    rule(f'{name}: enough saved', at_least(count, least), s, f'{count} of {len(dues)}, needed {least}')
    rule(f'{name}: not too many missing in a row', at_most((rows_[1], rows_[0]), row), s, rows_)
def uptime(a, b): return b - a - sum(max(0, min(b, up + SHIFT[1]) - max(a, down + SHIFT[0])) for down, up, _ in data['outages'])

end = limits['end']
for down, up, late in data['outages']: rule('A restart takes at most 15 s', not late and up - down <= RESTART, '', f'{down} to {up}')
if 'grace' in limits and complete:
    base = max([k for k in kills if k < end] or [0]) if limits.get('last_kill') else 0
    for s, (_, duration) in HEALTHY.items():
        for due in sorted(set(d for d in versions[s][-1][1]['occ'] if d < end) | {0}):
            grace = limits.get('first', {}).get(s, limits['grace']) if due == 0 else limits['grace']
            latest = max(due, base) + grace + duration
            if latest <= data['window_end_s'] or result(s, due)[0] < float('inf'): rule('Saved in time', at_most(result(s, due), latest), s, f'due {due}, saved {result(s, due)}, latest {latest}')
        if s in limits['count']: counted('Whole run', s, limits['count'][s], end, limits['least'][s], limits['row'])
if kind == 'A' and complete:                                                             # Q02-R1, first 40 s
    for s, tail in (('fast', range(26, 40, 2)), ('medium', range(30, 40, 6)), ('long', ())):
        dues = [i * period[s] for i in range(int(39 // period[s]) + 1)]
        rule('Q02-R1: first result within 25 s', at_most(min(result(s, d) for d in dues), 25), s)
        rule('Q02-R1: saved 25 s after the due time', all(at_most(result(s, d), d + 25) for d in dues if d in versions[s][-1][1]['occ'] and d <= 15), s)
        if not tail: continue
        rule('Q02-R1: no gap above 25 s', longest_gap(s, dues, 40) <= 25, s, longest_gap(s, dues, 40))
        counted('Q02-R1', s, dues, 40, len(dues) / 2, len(dues)); rule('Q02-R1: one missing at the end', at_least(number(s, tail, 40), len(tail) - 1), s)
    rule('Q02-R1: long saved by 40', at_most(result('long', 0), 40), 'long')
if kind == 'C' and complete:
    shorts = {s: number(s, [i * 3 for i in range(14)], limits['window']) for s in history if s.startswith('short')}
    if not calm:
        for s, count in shorts.items(): rule('C: at least 6 results in 40 s', at_least(count, limits['each']), s, count)
        rule('C: at least four short schedules with 7', at_least([sum(c[i] >= 7 for c in shorts.values()) for i in (0, 1)], limits['sevens']), '', shorts)
    for s in history:
        rule('C: everyone gets a result', at_most(min(success[s].values(), default=(float('inf'),) * 2), limits['long_by']), s)

# ---------- The culprit: when does it start again, and is everything settled? ----------
for s in limits.get('culprits', {}) if complete and not calm else ():
    crashed, first = [], None
    tries = [a for a in launches[s] if a.get('row')]
    for i, a in enumerate(tries + [None]):
        before = tries[i - 1] if i else None
        if a and a['number'] == 0: ready = max(a['due'], result(s, before['due'])[1] if before else 0)
        elif crashed: ready = crashed[-1]
        else: ready = 0
        if a is None and versions[s][-1][1]['occ'][before['due']]['state'] == 'success': ready = max(result(s, before['due'])[1], before['due'] + period[s])
        if a is None and ready >= end: break
        cap = max(FLOOR, len(limits['culprits']) * (limits['T'] + SPARE))
        wait = max(FLOOR, min(cap, uptime(crashed[first], crashed[-1]) if crashed else 0))
        start = a['start']['t'] if a and 'start' in a else a['commit'] if a else data['window_end_s']
        took = uptime(ready, start); evidence = f"due {a and a['due']}, ready {ready:.3f}, started {start:.3f}, waited {took:.3f} of {wait:.3f}"
        rule('Culprit: next start in time', at_most((took - SHIFT[1] + SHIFT[0], took + SHIFT[1] - SHIFT[0]), wait) if a or took > wait else None, s, evidence)
        if a is None: break
        if a['row']['state'] == 'interrupted':
            crash = next(k for k in kills if k >= a['commit'])
            healed = crashed and uptime(crashed[-1], crash) > limits['T'] + SPARE and any(x['number'] == 0 and x['row']['state'] == 'success' and x['commit'] > crashed[-1] for x in tries[:i])
            if first is None or healed: first = len(crashed)
            crashed.append(crash)
        elif a['due'] < end: rule('Culprit: saved 5 s after the start', at_most(result(s, a['due']), start + SETTLE), s, evidence)
    rule('Culprit: was interrupted', len({a['due'] for a in tries if a['row']['state'] == 'interrupted' and a['number'] == 0}) >= limits.get('starts', 1), s, f'{len(crashed)} times')
if kind == 'E' and complete:
    stats = data['e_stats'] or {}; confirmed = stats.get('confirmed_at_s')
    rule('E: confirmed within 15 s', confirmed is not None and stats['confirm_latency_s'] <= limits['confirm'], 'culprit', stats.get('confirm_latency_s'))
    late = [x['t'] - host(confirmed or 0)[1] for x in starts['culprit'] if x['t'] > host(confirmed or 0)[0]]
    rule('E: no start after the confirmation', False if max(late, default=0) > LINE else None if late else True, 'culprit', late[:3])
    rule('E: the state is kept', history['culprit']['state'] == ('paused' if 'pause' in data['kind'] else 'deleted'), 'culprit')

# ---------- Figures for comparing candidates, and the verdict ----------
def spread(values): return {'median': round(statistics.median(values), 3), 'largest': round(max(values), 3)} if values else None
for s in history:
    dues = [x['due'] for x in starts[s]]; again = [b['t'] - next(k for k in reversed(kills) if k <= b['t']) for a, b in zip(starts[s], starts[s][1:]) if a['due'] == b['due'] and any(k <= b['t'] for k in kills)]
    print(json.dumps({'schedule': s, 'saved in the run': number(s, list(success[s]), end), 'saved altogether': len(success[s]), 'additional attempts': len(dues) - len(set(dues)),
        'skipped': sum(g['count'] for g in tables['gap'] if g['sched'] == s), 'due to first start': spread([min(x['t'] for x in starts[s] if x['due'] == d) - d for d in set(dues)]),
        'due to saved': spread([w[1] - d for d, w in success[s].items()]), 'crash to next start': spread(again)}))
failed, open_ = [f for f in findings if f[1] is False], [f for f in findings if f[1] is None]
for f in failed + open_: print('FAILED ' if f[1] is False else 'UNCLEAR', *f[::2], f[3], sep=' | ')
for m in unreviewed: print('REVIEW ', m, sep=' | ')
print('rules', len(findings), 'crashes', len(kills), 'unclear', len(open_))
print('VERDICT', 'failed' if failed else 'inconclusive' if open_ else 'review open' if unreviewed else 'passed')
