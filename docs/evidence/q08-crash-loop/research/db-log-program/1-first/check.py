"""Judge one recorded Q08 run (criterion v7.1 + method draft 4). Usage: check.py RUN_DIR [REVIEW.json]"""
import hashlib, json, statistics, sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

MINUTES = {'fast': range(26, 60, 2), 'medium': range(30, 56, 6)}
LATER = {'fast': range(40, 74, 2), 'medium': range(42, 74, 6)}
HEALTHY = {'fast': (2, 0.2), 'medium': (6, 2), 'long': (30, 10)}
LIMITS = {
    'A': dict(end=60, grace=15, count=MINUTES, least={'fast': 14, 'medium': 4}, row=1, culprits={'culprit': 3}, T=3600),
    'B': dict(end=75, grace=30, count=LATER, least={'fast': 14, 'medium': 5}, row=1,
              culprits={'culprit1': 3, 'culprit2': 3}, T=3600),
    'C': dict(end=62, each=6, sevens=4, window=40, long_by=59),
    'D': dict(end=60, grace=15, count=MINUTES, least={'fast': 17, 'medium': 5}, row=0, last_kill=True),
    'E': dict(end=40, confirm=15),
    'F': dict(end=60, grace=15, first={'long': 25}, count=MINUTES, least={'fast': 14, 'medium': 4}, row=1,
              culprits={'culprit': 4}, T=20, starts=2),
}
RESTART, FLOOR, SPARE, SETTLE, SILENT = 15, 25, 15, 5, 2
FINAL, EXPECTED_TABLES = {'success', 'failed', 'interrupted', 'not started'}, {'attempt', 'gap', 'occ', 'sched'}
INF = float('inf')

findings, unreviewed = [], []
def rule(name, result, where='', evidence=''):
    findings.append((name, result, where, evidence))
def iv_le(a, b):
    return True if a[1] <= b[0] else False if a[0] > b[1] else None
def at_most(time, limit):
    return iv_le(time, (limit, limit))
def at_least(count, least):
    return True if count[0] >= least else False if count[1] < least else None

# ---------- Input and clock bounds ----------
run = Path(sys.argv[1])
data = json.loads((run / 'record.json').read_text())
review = json.loads(Path(sys.argv[2]).read_text()) if len(sys.argv) > 2 else {}
kind, anchor, calm = data['kind'][0], data['anchor_s'], data.get('no_kills', False)
limits, history = LIMITS[kind], data['history']
period = {s: h['period'] / 1000 for s, h in history.items()}
def vm(ms):
    return ms / 1000 - anchor
probes = data.get('clock_probes') or []
offs = [(p['offset_mid_ms'] - p['half_rtt_ms'], p['offset_mid_ms'] + p['half_rtt_ms']) for p in probes]
SHIFT = (min(o[0] for o in offs) / 1000, max(o[1] for o in offs) / 1000) if offs else (0.0, 0.0)
def host(s):
    return (s + SHIFT[0], s + SHIFT[1])
kills = sorted(vm(e['time_vm_ms']) for e in data.get('container_events', []) if e['action'] == 'die')
def lsn(text):
    hi, lo = text.split('/')
    return (int(hi, 16) << 32) | int(lo, 16)
def sees(snapshot, tx):
    _, high, open_ = snapshot.split(':')
    return int(tx) < int(high) and str(tx) not in open_.split(',')

# ---------- Completeness of database record and external ledger ----------
p_start = data.get('record_proof', {}).get('start', {})
proof = data.get('record_proof', {}).get('end', {})
ch_file, tbl_file, snap_file = run / 'change.jsonl', run / 'final_tables.json', run / 'snapshots.jsonl'
ch_bytes = ch_file.read_bytes() if ch_file.exists() else b''
changes = [json.loads(line) for line in ch_bytes.decode().splitlines() if line.strip()]
tables = json.loads(tbl_file.read_text()) if tbl_file.exists() else {}
snap_lines = snap_file.read_text().splitlines() if snap_file.exists() else []
readings = [json.loads(line) for line in snap_lines if line.strip()]
def rows(list_):
    return sorted(json.dumps(r, sort_keys=True) for r in list_)
rebuilt, unbroken = defaultdict(list), True
for c in changes:
    if c['old']:
        unbroken = unbroken and (c['old'] in rebuilt[c['tbl']])
        if c['old'] in rebuilt[c['tbl']]:
            rebuilt[c['tbl']].remove(c['old'])
    if c['new']:
        rebuilt[c['tbl']].append(c['new'])
sha_ok = bool(proof.get('change_sha256_db')) and hashlib.sha256(ch_bytes).hexdigest() == proof.get('change_sha256_db')
v4 = data.get('format_version') == 'method-v4'
start_ok = (p_start.get('installed') and p_start.get('sched_rows_before') == 0 and p_start.get('fsync') == 'on'
            and {t['name'] for t in p_start.get('tables', [])} == EXPECTED_TABLES
            and all(t.get('persistence') == 'p' for t in p_start.get('tables', []))
            and len(p_start.get('triggers', [])) == 4 and all(t['enabled'] == 'O' for t in p_start.get('triggers', []))
            and (not v4 or p_start.get('extra_objects') == 0))
end_ok = (proof.get('open_transactions') == 0 and proof.get('prepared_xacts', 0) == 0 and not proof.get('ddl_events')
          and sha_ok and proof.get('change_count_db') == len(changes)
          and {t['name'] for t in proof.get('tables', [])} == EXPECTED_TABLES
          and all(t.get('persistence') == 'p' for t in proof.get('tables', []))
          and len(proof.get('triggers', [])) == 4 and all(t['enabled'] == 'O' for t in proof.get('triggers', [])))
tables_ok = set(tables) == EXPECTED_TABLES and set(rebuilt) <= EXPECTED_TABLES
chain_ok = unbroken and tables_ok and all(rows(rebuilt[t]) == rows(tables[t]) for t in EXPECTED_TABLES)
complete = bool(changes and readings and start_ok and end_ok and chain_ok and all(c.get('commit_ms') for c in changes))
rule('The database record is complete', True if complete else None, '',
     f'start={start_ok} end={end_ok} chain={chain_ok}')
ledger_ok = all(s in data.get('ledger', {}) and data['ledger'][s] is not None for s in history)
rule('Independent ledger is complete', True if ledger_ok else None, '', f'schedules={len(history)}')

# ---------- Saving interval: commit_ms to first reading where WAL flush reaches insert LSN at first seen ----------
def saved(tx, commit_ms):
    first = next((i for i, r in enumerate(readings) if sees(r['snap'], tx)), None)
    if first is None:
        return (vm(commit_ms), INF)
    target = lsn(readings[first]['written'])
    disk = next((vm(r['at_vm_ms']) for r in readings[first:] if lsn(r['disk']) >= target), INF)
    return (vm(commit_ms), disk)

# ---------- Replay transactions per schedule with partial-order ambiguity check ----------
def step_tx(s, old, tx_cs, when, prev_close):
    now = {**old, 'occ': dict(old['occ']), 'attempt': dict(old['attempt'])}
    errs, new_launches, new_success, closed_at = [], [], {}, prev_close
    for c in tx_cs:
        new = c['new']
        if c['tbl'] == 'sched' and new:
            now.update(state=new['state'], cursor=vm(new['cursor']), until=new.get('held_until'))
            if (kind != 'E' or s != 'culprit') and new['state'] != 'active':
                errs.append(('No healthy schedule is paused or deleted', '', new['state']))
        if c['tbl'] in ('occ', 'attempt'):
            key = vm((new or c['old'])['due']) if c['tbl'] == 'occ' else (new or c['old'])['id']
            if not new:
                errs.append(('History is never removed', key, c['tbl']))
            else:
                now[c['tbl']][key] = new
    for due, o in now['occ'].items():
        if due not in old['occ']:
            decided = vm(o['accepted'])
            if not all(p['state'] != 'open' for p in old['occ'].values()):
                errs.append(('Accepted only when the one before is finished', due, f'decided {decided:.3f}'))
            latest_ok = due <= decided < due + period[s] and prev_close <= decided + 0.001
            if not (latest_ok and decided <= when[0] + 0.001):
                errs.append(('Accepted is the latest due time', due, f'decided {decided:.3f}, prev {prev_close:.3f}'))
            if old['state'] != 'active':
                errs.append(('Nothing is accepted while paused or deleted', due, old['state']))
        elif old['occ'][due]['state'] != 'open':
            if o['state'] != old['occ'][due]['state']:
                errs.append(('A finished due time does not change', due, o['state']))
        elif o['state'] != 'open':
            closed_at = max(closed_at, when[0])
            if now['state'] == 'active' and o['state'] == 'unknown':
                errs.append(('An accepted occurrence is not abandoned', due, o.get('reason')))
    for a, row in now['attempt'].items():
        due, was = vm(row['due']), old['attempt'].get(a)
        if not was:
            others = [x['state'] for x in old['attempt'].values() if x['due'] == row['due']]
            if not (now['occ'].get(due, {}).get('state') == 'open' and old['state'] == 'active'):
                errs.append(('A new attempt needs an open due time', due, old['state']))
            if {'running', 'success'} & set(others):
                errs.append(('No attempt next to another or after a success', due, others))
            new_launches.append({'id': a, 'due': due, 'commit': when[0], 'commit_ms': tx_cs[0]['commit_ms'],
                                 'number': sum(x != 'not started' for x in others)})
        elif was['state'] in FINAL:
            if row != was:
                errs.append(('A finished attempt does not change', due, f"{was['state']}->{row['state']}"))
        elif row['state'] == 'success':
            new_success[due] = when
    done = {vm(a['due']) for a in now['attempt'].values() if a['state'] == 'success'}
    if not all((o['state'] == 'success') <= (d in done) for d, o in now['occ'].items()):
        errs.append(('A due time is a success exactly when an attempt was', '', ''))
    return now, errs, new_launches, new_success, closed_at

by_sched = defaultdict(lambda: defaultdict(list))
for c in changes:
    row = c['new'] or c['old']
    by_sched[row.get('sched') or row['id']][c['tx']].append(c)
versions, success, launches = defaultdict(list), defaultdict(dict), defaultdict(list)
for s, txs in by_sched.items() if complete else ():
    order = sorted(txs, key=lambda t: (sum(sees(txs[t][0]['seen'], o) for o in txs if o != t), int(t)))
    now = {'state': None, 'cursor': None, 'occ': {}, 'attempt': {}, 'until': None}
    prev_tx, prev_state, prev_close, prev_close_before = None, None, -INF, -INF
    for tx in order:
        when = saved(tx, txs[tx][0]['commit_ms'])
        nxt, errs, nl, ns, next_close = step_tx(s, now, txs[tx], when, prev_close)
        if prev_tx and not sees(txs[tx][0]['seen'], prev_tx) and not sees(txs[prev_tx][0]['seen'], tx):
            w_prev = saved(prev_tx, txs[prev_tx][0]['commit_ms'])
            s1, e1, _, _, c1 = step_tx(s, prev_state, txs[tx], when, prev_close_before)
            _, e2, _, _, _ = step_tx(s, s1, txs[prev_tx], w_prev, c1)
            if bool(errs) != bool(e1 + e2):
                rule('The order of concurrent transactions is material', None, s, f'{prev_tx}, {tx}')
                errs = []
        for name, due, ev in errs:
            rule(name, False, s, f'due {due}, {ev}')
        launches[s].extend(nl)
        success[s].update(ns)
        versions[s].append((when, nxt))
        prev_tx, prev_state, prev_close_before, now, prev_close = tx, now, prev_close, nxt, next_close
    for a in now['attempt'].values():
        for ln in launches[s]:
            if ln['id'] == a['id']:
                ln['row'] = a
    gaps = [g for g in tables.get('gap', []) if g['sched'] == s]
    p_ms = round(period[s] * 1000)
    bad_g = [g for g in gaps if g['count'] < 1 or round(g['last'] - g['first']) != (g['count'] - 1) * p_ms]
    rule('Gap records are well formed', not bad_g, s, bad_g[:2])
    explained = set(now['occ']) | {vm(g['first']) + i * period[s] for g in gaps for i in range(max(0, g['count']))}
    max_i = int(now['cursor'] // period[s]) if now['cursor'] is not None and now['cursor'] >= 0 else -1
    missing = [i * period[s] for i in range(max_i + 1) if i * period[s] not in explained]
    rule('Every due time is accepted or skipped with a reason', not missing, s, missing[:5])

# ---------- External commands, container lives, keys, overlap, duration, DB-API agreement ----------
starts, end_by_due = defaultdict(list), defaultdict(dict)
for s, lines in data.get('ledger', {}).items():
    if lines is None:
        continue
    for line in lines:
        due_ms, t_ms = int(line[1]), int(line[2])
        due, t = vm(due_ms), vm(t_ms)
        if line[0] == 'E':
            if starts[s]:
                starts[s][-1].update(end=t, end_ms=t_ms, code=line[3])
                end_by_due[s][due] = t
            continue
        iso = datetime.fromtimestamp(due_ms / 1000, timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.000Z')
        rule('Key and due time of the command', line[3:5] == [f'{s}/{iso}', iso], s, line[3:5])
        prev = starts[s][-1] if starts[s] else None
        if prev:
            ok_ov = 'end' in prev or any(prev['t'] <= k <= t + 0.001 for k in kills)
            rule('Commands of a schedule never overlap', ok_ov, s, f'due {due}, t={t:.3f}')
        life = max((k for k in kills if k <= t), default=-INF)
        att = next((a for a in reversed(launches[s]) if a['due'] == due and life < a['commit'] < t + 0.001), None)
        if complete:
            rule('A command starts only after its attempt is saved, once', bool(att) and 'start' not in att, s,
                 f'due {due}, t={t:.3f}')
            if due in success[s]:
                rule('No start after a saved success', t + 0.001 <= success[s][due][0], s, f'due {due}, t={t:.3f}')
        entry = {'due': due, 't': t, 't_ms': t_ms}
        starts[s].append(entry)
        if att is not None and 'start' not in att:
            att['start'] = entry
    if complete:
        for due, o in versions[s][-1][1]['occ'].items():
            for d_prev, e_prev in end_by_due[s].items():
                if d_prev < due:
                    ev_ord = f'{due} vs {e_prev:.3f}'
                    rule('Accepted only after predecessor ended', vm(o['accepted']) >= e_prev, s, ev_ord)
    for a in launches[s]:
        row, st = a.get('row', {}), a.get('start', {})
        end, where = st.get('end'), f"due {a['due']}, commit {a['commit']:.3f}"
        if row.get('state') in ('success', 'failed'):
            c_ok = row['code'] == f"exit {st.get('code')}"
            ok_res = end is not None and c_ok and (row['state'] == 'success') == (st.get('code') == '0')
            rule('A result needs the end of the command', ok_res, s, where)
            if end is None:
                continue
            rule('Healthy commands never fail', row['state'] == 'success', s, where)
            rule('The end in the history is not before the real end', row['ended'] >= st['end_ms'], s, where)
            if row['state'] == 'success':
                rule('Saved only after the end', success[s][a['due']][0] >= end, s, where)
            dur_ok = (st['end_ms'] - st['t_ms'] - 100) <= row['ran'] <= (row['ended'] - a['commit_ms'] + 2)
            rule('The duration is that of this attempt', dur_ok, s, f"{where}, ran={row['ran']}")
        if row.get('state') == 'interrupted':
            rule('Interrupted only by a crash', any(a['commit'] <= k for k in kills), s, where)
    h_atts = history.get(s, {}).get('attempts', [])
    hr = data.get('history_read', {}).get(s)
    h_cut = vm(hr[0]) + SHIFT[0] - 0.05 if hr else INF
    n_bef = sum(1 for x in starts[s] if x['t'] <= h_cut)
    rule('History survives restart (attempts)', len(h_atts) >= n_bef, s, f'{len(h_atts)} vs {n_bef}')
    for ha in h_atts:
        if ha['state'] in ('success', 'failed') and ha['due'] is not None:
            d_s = vm(ha['due'])
            rule('Healthy commands never fail (API)', ha['state'] == 'success', s, f'due {d_s}')
            if d_s in end_by_due[s]:
                e_ms = round((end_by_due[s][d_s] + anchor) * 1000)
                end_ok_api = ha['ended'] is not None and ha['ended'] >= e_ms
                rule('The end in the history is not before the real end (API)', end_ok_api, s, f'due {d_s}')

running = sorted(
    (x['t'], s, x.get('end') or next((k for k in kills if k >= x['t']), INF))
    for s in starts for x in starts[s]
)
for t, s, _ in running:
    rule('Never more commands than places', sum(a <= t < b for a, _, b in running) <= data['places'], s, f'{t:.3f}')

def result(s, due):
    w = success[s].get(due, (INF, INF))
    e = end_by_due[s].get(due)
    return (max(w[0], e), w[1]) if e is not None and w[0] < INF else w

# ---------- HTTP status polls and saved manual review ----------
messages, seen_at = set(), defaultdict(dict)
final_polls = [dict(sched=s, t_send_ms=data['history_read'][s][0], t_recv_ms=data['history_read'][s][1], status=200,
                    state=h['state'], waiting=h['waiting'], awaiting=h['awaiting'],
                    occ_dues_open=[o['due'] for o in h.get('occurrences', []) if o.get('state') == 'open'],
                    saved_dues=[a['due'] for a in h['attempts'] if a['state'] == 'success'])
               for s, h in history.items() if s in data.get('history_read', {})]
all_polls = sorted(data.get('http_polls', []) + final_polls, key=lambda x: x['t_recv_ms'])
for p in all_polls:
    if p['status'] != 200:
        continue
    s, sent, recv = p['sched'], vm(p['t_send_ms']) + SHIFT[0], vm(p['t_recv_ms']) + SHIFT[1]
    told, wait = {vm(d) for d in p['saved_dues']}, p['waiting']
    must_keep = {d for d, r_t in seen_at[s].items() if r_t < sent}
    rule('Saved results remain visible over HTTP', must_keep <= told, s, f'lost {must_keep - told}')
    for d in told:
        seen_at[s][d] = min(seen_at[s].get(d, INF), recv)
    if wait and 'occ_dues_open' in p:
        rule('A wait belongs to an open occurrence in the same answer',
             wait['due'] in p['occ_dues_open'], s, wait['due'])
    if not complete:
        continue
    ends = [v[0][1] for v in versions[s][1:]] + [INF]
    poss = [v for v, end_t in zip(versions[s], ends) if v[0][0] <= recv and end_t >= sent]
    settled = [v for v in poss if v[0][1] <= sent - SILENT]
    rule('The state is true', any(v[1]['state'] == p['state'] for v in poss), s, f'{sent:.3f}..{recv:.3f}')
    must_show = {d for d, w in success[s].items() if w[1] <= sent}
    may_show = {d for d, w in success[s].items() if w[0] <= recv}
    rule('Saved results are shown, and only those', must_show <= told <= may_show, s, f'{sent:.3f}..{recv:.3f}')
    if wait:
        w_due = vm(wait['due'])
        fits = [v[1] for v in poss if v[1]['occ'].get(w_due, {}).get('state') == 'open']
        tried = [any(a['due'] == wait['due'] and a['state'] in ('interrupted', 'running')
                     for a in v['attempt'].values()) for v in fits]
        rule('A wait belongs to an accepted due time', bool(fits), s, f'due {w_due}, {sent:.3f}..{recv:.3f}')
        nxt_ok = not fits or (wait['next'] == 'first attempt') in [not t for t in tried]
        rule('A recovery is not called a first attempt', nxt_ok, s, wait['next'])
        u_ok = not fits or any((wait['until'] == v['until']) if (v['until'] and vm(v['until']) > recv)
                               else (wait['until'] is None or wait['until'] == v['until']) for v in fits)
        rule('A known end of the wait is shown', u_ok, s, f"got={wait['until']}")
        messages.add((s, p['state'], wait['next'], wait['because'] or ''))
    if len(settled) == len(poss) == 1:
        st0 = settled[0][1]
        has_open = any(o['state'] == 'open' for o in st0['occ'].values())
        idle = has_open and not any(a['state'] == 'running' for a in st0['attempt'].values())
        rule('A wait of more than 2 s is shown with its reason',
             not idle or bool(wait and wait['because']), s, f'{sent:.3f}')
    if len(poss) == 1 and p['state'] == 'active':
        st0 = poss[0][1]
        opens = [d for d, o in st0['occ'].items() if o['state'] == 'open']
        if opens and st0['cursor'] is not None:
            n_aw = max(0, int((sent - 0.05 - opens[0]) // period[s]))
            exp_aw = [opens[0] + period[s] * (i + 1) for i in range(n_aw)]
            rule('Waiting due times are shown', set(exp_aw) <= {vm(d) for d in p['awaiting']}, s, f'want={exp_aw}')
for s, h in history.items():
    messages |= {(s, h['state'], 'skipped', g['why']) for g in h['gaps']}
    messages |= {(s, h['state'], o['state'], o['reason']) for o in h['occurrences'] if o['reason']}
for m in sorted(messages):
    key = ' | '.join(m)
    if key in review:
        rule('The message is true (reviewer)', bool(review[key]), m[0], key)
    else:
        unreviewed.append(key)

# ---------- Numerical limits: restarts, healthy schedules, Q02-R1, C combined ----------
def number(s, dues, until):
    return tuple(sum(at_most(result(s, d), until) in sure for d in dues) for sure in ((True,), (True, None)))
def gap_iv(s, dues, until):
    res = sorted((result(s, d) for d in dues if result(s, d)[0] <= until), key=lambda x: x[0])
    lo_pts = [(0.0, 0.0)] + [r for r in res if r[1] <= until] + [(until, until)]
    hi_pts = [(0.0, 0.0)] + res + [(until, until)]
    g_lo = max(max(0.0, b[0] - a[1]) for a, b in zip(hi_pts, hi_pts[1:]))
    g_hi = max(max(0.0, b[1] - a[0]) for a, b in zip(lo_pts, lo_pts[1:]))
    return (g_lo, g_hi)
def in_a_row(s, dues, until, ok_set):
    best = cur = 0
    for d in dues:
        cur = 0 if at_most(result(s, d), until) in ok_set else cur + 1
        best = max(best, cur)
    return best
def counted(name, s, dues, until, least, row):
    cnt = number(s, dues, until)
    rows_ = [in_a_row(s, dues, until, ok) for ok in ((True,), (True, None))]
    rule(f'{name}: enough saved', at_least(cnt, least), s, f'{cnt} of {len(dues)}, need {least}')
    rule(f'{name}: not too many missing in a row', at_most((rows_[1], rows_[0]), row), s, rows_)
def uptime_iv(a_iv, b_iv):
    ov_lo = sum(max(0.0, min(b_iv[0], up + SHIFT[0]) - max(a_iv[1], dn + SHIFT[1])) for dn, up, _ in data['outages'])
    ov_hi = sum(max(0.0, min(b_iv[1], up + SHIFT[1]) - max(a_iv[0], dn + SHIFT[0])) for dn, up, _ in data['outages'])
    return (max(0.0, b_iv[0] - a_iv[1] - ov_hi), max(0.0, b_iv[1] - a_iv[0] - ov_lo))

end = limits['end']
for dn, up, late in data['outages']:
    rule('A restart takes at most 15 s', not late and (up - dn) <= RESTART, '', f'{up - dn:.3f} s')
if 'grace' in limits and complete:
    base = max([k for k in kills if k < end] or [0]) if limits.get('last_kill') else 0
    for s, (_, dur) in HEALTHY.items():
        forced = {0} | ({30} if s == 'long' and 30 + limits['grace'] + dur <= end else set())
        dues_chk = sorted({d for d in versions[s][-1][1]['occ'] if d < end} | forced)
        for due in dues_chk:
            gr = limits.get('first', {}).get(s, limits['grace']) if due == 0 else limits['grace']
            latest = max(due, base) + gr + dur
            if latest <= data['window_end_s'] or result(s, due)[0] < INF:
                ev_t = f'due {due}, saved {result(s, due)}, max {latest}'
                rule('Saved in time', at_most(result(s, due), latest), s, ev_t)
        if s in limits['count']:
            counted('Whole run', s, limits['count'][s], end, limits['least'][s], limits['row'])
if kind == 'A' and complete:
    for s, tail in (('fast', range(26, 40, 2)), ('medium', range(30, 40, 6)), ('long', ())):
        dues = [i * period[s] for i in range(int(39 // period[s]) + 1)]
        rs = [result(s, d) for d in dues]
        rule('Q02-R1: first result within 25 s', at_most((min(r[0] for r in rs), min(r[1] for r in rs)), 25), s)
        for d in dues:
            if d in versions[s][-1][1]['occ'] and d <= 15:
                rule('Q02-R1: saved 25 s after the due time', at_most(result(s, d), d + 25), s, f'due {d}')
        if not tail:
            continue
        g = gap_iv(s, dues, 40)
        rule('Q02-R1: no gap above 25 s', at_most(g, 25), s, f'{g[0]:.3f}..{g[1]:.3f}')
        counted('Q02-R1', s, dues, 40, (len(dues) + 1) // 2, len(dues))
        rule('Q02-R1: one missing at the end', at_least(number(s, tail, 40), len(tail) - 1), s)
    rule('Q02-R1: long saved by 40', at_most(result('long', 0), 40), 'long')
c_below = {}
if kind == 'C' and complete:
    shorts = {s: number(s, [i * 3 for i in range(14)], limits['window']) for s in history if s.startswith('short')}
    if not calm:
        for s, cnt in shorts.items():
            rule('C: at least 6 results in 40 s', at_least(cnt, limits['each']), s, cnt)
            if cnt[0] < 7:
                c_below[s] = {'count': cnt, 'starts': len([x for x in starts[s] if x['t'] <= 40])}
        rule('C: at least four short schedules with 7',
             at_least([sum(c[i] >= 7 for c in shorts.values()) for i in (0, 1)], limits['sevens']), '', shorts)
    by_t = end if calm else limits['long_by']
    for s in history:
        vals = list(success[s].values()) or [(INF, INF)]
        rule('C: everyone gets a result', at_most((min(v[0] for v in vals), min(v[1] for v in vals)), by_t), s)

# ---------- Culprit uptime limits, settlement, and E pause/delete ----------
for s in limits.get('culprits', {}) if complete and not calm else ():
    crashed, first = [], None
    tries = [a for a in launches[s] if a.get('row') and a['commit'] < data['window_end_s']]
    cap = max(FLOOR, len(limits['culprits']) * (limits['T'] + SPARE))
    for i, a in enumerate(tries + [None]):
        before = tries[i - 1] if i else None
        if a and a['number'] == 0:
            pr = result(s, before['due']) if before else (0.0, 0.0)
            ready = (max(a['due'], pr[0]), max(a['due'], pr[1]))
        elif crashed:
            ready = (crashed[-1], crashed[-1])
        else:
            ready = (0.0, 0.0)
        if a is None:
            if before and before['due'] >= end:
                break
            if before and versions[s][-1][1]['occ'][before['due']]['state'] == 'success':
                pr = result(s, before['due'])
                ready = (max(pr[0], before['due'] + period[s]), max(pr[1], before['due'] + period[s]))
            if ready[0] >= end:
                break
        tr = uptime_iv((crashed[first], crashed[first]), (crashed[-1], crashed[-1])) if crashed else (0.0, 0.0)
        wait = (max(FLOOR, min(cap, tr[0])), max(FLOOR, min(cap, tr[1])))
        if a and 'start' in a:
            st_iv = (a['start']['t'], a['start']['t'] + 0.001)
        elif a:
            st_iv = (a['commit'], a['commit'])
        else:
            st_iv = (data['window_end_s'], data['window_end_s'])
        took = uptime_iv(ready, st_iv)
        ev = f"due {a and a['due']}, took {took[0]:.2f}..{took[1]:.2f}, wait {wait[0]:.2f}..{wait[1]:.2f}"
        ver = iv_le(took, wait) if a else (False if took[0] > wait[1] else None)
        rule('Culprit: next start in time', ver, s, ev)
        if a is None:
            break
        crash = next((k for k in kills if k >= a['commit'] and k < end), None)
        if a['row']['state'] == 'interrupted' and crash is not None:
            ok_1st = any(x['number'] == 0 and x['row']['state'] == 'success' and x['commit'] > crashed[-1]
                         for x in tries[:i]) if crashed else False
            healed = (crashed and ok_1st
                      and uptime_iv((crashed[-1], crashed[-1]), (crash, crash))[0] > limits['T'] + SPARE)
            if first is None or healed:
                first = len(crashed)
            crashed.append(crash)
        elif a['due'] < end:
            res = result(s, a['due'])
            lim_iv = (st_iv[0] + SETTLE, st_iv[1] + SETTLE)
            s_ok = None if res[0] == INF and data['window_end_s'] < lim_iv[1] else iv_le(res, lim_iv)
            rule('Culprit: saved 5 s after the start', s_ok, s, ev)
    n_int = len({a['due'] for a in tries
                 if a['row']['state'] == 'interrupted' and a['number'] == 0 and a['commit'] < end})
    rule('Culprit: was interrupted', n_int >= limits.get('starts', 1), s,
         f'{n_int} distinct dues, {len(crashed)} kills')

if kind == 'E':
    st = data.get('e_stats') or {}
    conf, errs = st.get('confirmed_at_s'), st.get('errors_before_confirm', [])
    lost_ok = (not data['kind'].endswith('-lost')) or (st.get('killed_on_reply') and st.get('attempts', 0) >= 2)
    deliv_ok = st.get('first_attempt_failed') and lost_ok
    rule('E: disturbance delivery evidence present', True if deliv_ok else None, 'culprit', st.get('variant'))
    rule('E: idempotent repeat', not any('409' in str(e) for e in errs), 'culprit', errs[:3])
    conf_ok = conf is not None and st['confirm_latency_s'] <= limits['confirm']
    rule('E: confirmed within 15 s', conf_ok, 'culprit', st.get('confirm_latency_s'))
    if conf is not None:
        c_iv = host(conf)
        for x in starts['culprit']:
            att = next((a for a in launches['culprit'] if a.get('start') is x), None)
            l_iv = (att['commit'], x['t'] + 0.001) if att else (x['t'], x['t'] + 0.001)
            ev_e = f'launch {l_iv[0]:.3f}..{l_iv[1]:.3f} vs conf {c_iv[0]:.3f}..{c_iv[1]:.3f}'
            rule('E: no start after the confirmation', iv_le(l_iv, c_iv), 'culprit', ev_e)
    exp_st = 'paused' if 'pause' in data['kind'] else 'deleted'
    rule('E: the state is kept', history.get('culprit', {}).get('state') == exp_st, 'culprit')

# ---------- Comparison figures and final verdict ----------
def spread(vals):
    return {'median': round(statistics.median(vals), 3), 'max': round(max(vals), 3)} if vals else None
for s in history:
    dues = [x['due'] for x in starts[s]]
    again = [b['t'] - max(k for k in kills if k <= b['t']) for a, b in zip(starts[s], starts[s][1:])
             if a['due'] == b['due'] and any(k <= b['t'] for k in kills)]
    print(json.dumps({
        'schedule': s, 'saved_in_window': number(s, list(success[s]), end), 'saved_total': len(success[s]),
        'additional_attempts': len(dues) - len(set(dues)),
        'skipped': sum(g['count'] for g in tables.get('gap', []) if g['sched'] == s),
        'due_to_start': spread([min(x['t'] for x in starts[s] if x['due'] == d) - d for d in set(dues)]),
        'due_to_save_lo': spread([w[0] - d for d, w in success[s].items()]),
        'due_to_save_hi': spread([w[1] - d for d, w in success[s].items() if w[1] < INF]),
        'crash_to_next_start': spread(again),
    }))
if kind == 'B':
    print(json.dumps({'b_triggers': [k['trigger'] for k in data.get('kills', [])]}))
if c_below:
    print(json.dumps({'c_below_7': c_below}))
failed = [f for f in findings if f[1] is False]
open_ = [f for f in findings if f[1] is None]
for f in failed + open_:
    print('FAILED ' if f[1] is False else 'UNCLEAR', f[0], f[2], f[3], sep=' | ')
for m in unreviewed:
    print('REVIEW ', m, sep=' | ')
print('restarts', [round(up - dn, 3) for dn, up, _ in data['outages']])
print('rules', len(findings), 'crashes', len(kills), 'unclear', len(open_))
print('VERDICT', 'failed' if failed else 'inconclusive' if open_ else 'review open' if unreviewed else 'passed')
