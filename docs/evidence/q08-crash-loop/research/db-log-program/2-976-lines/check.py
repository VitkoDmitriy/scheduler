"""Judge one recorded Q08 run (criterion v7.1 + method draft 4). Usage: check.py RUN_DIR [REVIEW.json]"""
import hashlib, json, statistics, sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

COMMON = {
    'restart_max_s': 15.0, 'culprit_save_max_s': 5.0, 'culprit_wait_floor_s': 25.0,
    'cap_allowance_s': 15.0, 'e_confirm_max_s': 15.0, 'wait_reason_after_s': 2.0, 'quant_ms': 2.0,
}
HEALTHY = (('fast', 2, 0.2, 'healthy', 0, False), ('medium', 6, 2.0, 'healthy', 0, False),
           ('long', 30, 10.0, 'healthy', 0, False))
MIN_W = {'fast': range(26, 60, 2), 'medium': range(30, 56, 6)}
LAT_W = {'fast': range(40, 74, 2), 'medium': range(42, 74, 6)}
WORKLOADS = {
    'A': dict(places=8, kill_window_s=60.0, time_limit_s=3600.0, k_culprits=1, grace=15, count=MIN_W,
              least={'fast': 14, 'medium': 4}, row=1, culprits={'culprit': 3},
              scheds=(('culprit', 3, 2.0, 'culprit', 1.0, False),) + HEALTHY),
    'B': dict(places=8, kill_window_s=75.0, time_limit_s=3600.0, k_culprits=2, grace=30, count=LAT_W,
              least={'fast': 14, 'medium': 5}, row=1, culprits={'culprit1': 3, 'culprit2': 3},
              scheds=(('culprit1', 3, 2.0, 'culprit', 1.0, False),
                      ('culprit2', 3, 2.0, 'culprit', 1.5, False)) + HEALTHY),
    'C': dict(places=2, kill_window_s=62.0, time_limit_s=3600.0, k_culprits=0,
              fixed_kill_times_s=[5.0, 10.0, 15.0, 20.0, 25.0, 30.0, 35.0], each=6, sevens=4, window=40, long_by=59,
              scheds=(('long1', 3, 9.0, 'healthy', 0, False), ('long2', 3, 9.0, 'healthy', 0, False))
              + tuple((f'short{i}', 3, 0.5, 'healthy', 0, False) for i in range(1, 7))),
    'D': dict(places=8, kill_window_s=60.0, time_limit_s=3600.0, k_culprits=0, fixed_kill_times_s=[1.0, 5.0, 9.0],
              grace=15, count=MIN_W, least={'fast': 17, 'medium': 5}, row=0, last_kill=True, scheds=HEALTHY),
    'E': dict(places=8, kill_window_s=40.0, time_limit_s=3600.0, k_culprits=1, confirm=15.0,
              scheds=(('culprit', 3, 2.0, 'culprit', 1.0, False),) + HEALTHY),
    'F': dict(places=8, kill_window_s=60.0, time_limit_s=20.0, k_culprits=1, grace=15, first={'long': 25},
              count=MIN_W, least={'fast': 14, 'medium': 4}, row=1, culprits={'culprit': 4}, starts=2,
              scheds=(('culprit', 4, 1.5, 'culprit', 1.0, True),) + HEALTHY),
}
CORE_TABLES = {'attempt', 'gap', 'occ', 'sched'}
FINAL, INF = {'success', 'failed', 'interrupted', 'not started'}, float('inf')

def workload_spec(kind):
    base = dict(WORKLOADS['E' if kind.startswith('E-') else kind])
    base['schedules'] = [{'name': n, 'period_s': p, 'dur_s': d, 'role': r, 'fault_s': f, 'first_only': fo}
                         for n, p, d, r, f, fo in base['scheds']]
    return base

def lsn(text):
    hi, lo = text.split('/')
    return (int(hi, 16) << 32) | int(lo, 16)

def sees(snapshot, tx):
    _, high, open_ = snapshot.split(':')
    return int(tx) < int(high) and str(tx) not in open_.split(',')

def iv_le(a, b):
    return None if (a is None or b is None) else (True if a[1] <= b[0] else False if a[0] > b[1] else None)

def at_most(iv, lim):
    return iv_le(iv, (lim, lim))

def at_least(cnt, least):
    return True if cnt[0] >= least else False if cnt[1] < least else None

def spread(vals):
    return {'median': round(statistics.median(vals), 3), 'max': round(max(vals), 3)} if vals else None

def vm_step_bounds(samples, t0_ms, t1_ms):
    i0 = max((i for i, s in enumerate(samples) if s[0] <= t0_ms), default=None)
    i1 = min((i for i, s in enumerate(samples) if s[0] >= t1_ms), default=None)
    if i0 is None or i1 is None or i1 < i0:
        return None
    fwd, bwd, min_lo, max_hi = 0.0, 0.0, INF, -INF
    for w, m0, m1 in samples[i0:i1 + 1]:
        lo, hi = w - m1, w + 1.0 - m0
        min_lo, max_hi = min(min_lo, lo), max(max_hi, hi)
        fwd, bwd = max(fwd, hi - min_lo), max(bwd, max_hi - lo)
    return (fwd, bwd)

def check_run(run_path, review_path=None):
    run = Path(run_path)
    data = json.loads((run / 'record.json').read_text())
    review = json.loads(Path(review_path).read_text()) if review_path else {}
    kind, anchor, calm = data['kind'][0], data['anchor_s'], data.get('no_kills', False)
    spec, history = workload_spec(kind), data['history']
    end, period = spec['kill_window_s'], {s: h['period'] / 1000 for s, h in history.items()}
    exp_scheds = {sc['name']: sc for sc in spec['schedules']}
    vm_samples = sorted(data.get('vm_clock_samples') or [], key=lambda x: x[0])
    findings, unreviewed = [], []
    def rule(name, res, where='', ev=''):
        findings.append((name, res, where, ev))
    def vm(ms):
        return ms / 1000 - anchor
    probes = data.get('clock_probes') or []
    offs = [(p['offset_mid_ms'] - p['half_rtt_ms'], p['offset_mid_ms'] + p['half_rtt_ms']) for p in probes]
    shift = (min(o[0] for o in offs) / 1000, max(o[1] for o in offs) / 1000) if offs else None
    def host(s):
        return (s + shift[0], s + shift[1]) if shift is not None else None
    kills = sorted(vm(e['time_vm_ms']) for e in data.get('container_events', []) if e['action'] == 'die')
    Q_MS, RESTART, FLOOR = COMMON['quant_ms'], COMMON['restart_max_s'], COMMON['culprit_wait_floor_s']
    SPARE, SETTLE, SILENT = COMMON['cap_allowance_s'], COMMON['culprit_save_max_s'], COMMON['wait_reason_after_s']

    cfg_ok = (data.get('places') == spec['places'] and set(history) == set(exp_scheds)
              and all(period[s] == exp_scheds[s]['period_s'] for s in exp_scheds))
    rule('Workload settings match specification', True if cfg_ok else None, '', f"places={data.get('places')}")

    # ---------- Completeness of database record and external ledger ----------
    exp_tables = set(data['expected_tables']) if data.get('expected_tables') else set(CORE_TABLES)
    p_start, proof = data.get('record_proof', {}).get('start', {}), data.get('record_proof', {}).get('end', {})
    ch_bytes = (run / 'change.jsonl').read_bytes() if (run / 'change.jsonl').exists() else b''
    changes = [json.loads(l) for l in ch_bytes.decode().splitlines() if l.strip()]
    tables = json.loads((run / 'final_tables.json').read_text()) if (run / 'final_tables.json').exists() else {}
    sn_txt = (run / 'snapshots.jsonl').read_text().splitlines() if (run / 'snapshots.jsonl').exists() else []
    readings = [json.loads(l) for l in sn_txt if l.strip()]
    rebuilt, unbroken = defaultdict(list), True
    for c in changes:
        if c['old']:
            unbroken = unbroken and (c['old'] in rebuilt[c['tbl']])
            if c['old'] in rebuilt[c['tbl']]:
                rebuilt[c['tbl']].remove(c['old'])
        if c['new']:
            rebuilt[c['tbl']].append(c['new'])
    def schema_ok(obj, check_owner=False):
        ts, tr = obj.get('tables', []), obj.get('triggers', [])
        return (obj.get('fsync') == 'on' and {t['name'] for t in ts} == exp_tables
                and all(t.get('persistence') == 'p' and (not check_owner or t.get('owner') == 'postgres') for t in ts)
                and len(tr) == len(exp_tables) and {t['table'] for t in tr if t.get('enabled') == 'O'} == exp_tables)
    sha_ok = bool(proof.get('change_sha256_db')) and (
        hashlib.sha256(ch_bytes).hexdigest() == proof.get('change_sha256_db'))
    start_ok = (p_start.get('installed') is True and p_start.get('sched_rows_before') == 0
                and p_start.get('svc_conns') == 0 and p_start.get('connect_revoked') is True
                and p_start.get('extra_objects') == 0 and schema_ok(p_start, True)
                and all(sq.get('owner') == 'postgres' for sq in p_start.get('sequences', [])))
    end_ok = (proof.get('open_transactions') == 0 and proof.get('prepared_xacts') == 0 and proof.get('ddl_events') == []
              and bool(proof.get('snapshot')) and sha_ok and proof.get('change_count_db') == len(changes)
              and schema_ok(proof))
    def norm_rows(xs):
        return sorted(json.dumps(r, sort_keys=True) for r in xs)
    chain_ok = (unbroken and set(tables) == exp_tables and set(rebuilt) <= exp_tables and exp_tables == CORE_TABLES
                and all(norm_rows(rebuilt[t]) == norm_rows(tables[t]) for t in exp_tables))
    has_log = bool(changes and readings and chain_ok and all(c.get('commit_ms') for c in changes))
    complete = bool(has_log and start_ok and end_ok)
    if data.get('record_enabled', True):
        rule('The database record is complete', True if complete else None, '',
             f'start={start_ok} end={end_ok} chain={chain_ok}')
    ledger_ok = all(s in data.get('ledger', {}) and data['ledger'][s] is not None for s in history)
    rule('Independent ledger is complete', True if ledger_ok else None, '', f'schedules={len(history)}')

    def saved(tx, commit_ms):
        first = next((i for i, r in enumerate(readings) if sees(r['snap'], tx)), None)
        if first is None:
            return (vm(commit_ms), INF)
        target = lsn(readings[first]['written'])
        return (vm(commit_ms), next((vm(r['at_vm_ms']) for r in readings[first:] if lsn(r['disk']) >= target), INF))

    # ---------- Replay transactions per schedule with full visibility DAG ----------
    def step_tx(s, old, tx_id, tx_cs, when, prev_close, prev_close_tx):
        now = {**old, 'occ': dict(old['occ']), 'attempt': dict(old['attempt'])}
        errs, nl, ns, ad, ni, closed_at, close_tx = [], [], {}, {}, {}, prev_close, prev_close_tx
        for c in tx_cs:
            new = c['new']
            if c['tbl'] == 'sched' and new:
                now.update(state=new['state'], cursor=vm(new['cursor']), until=new.get('held_until'),
                           ever_paused=now['ever_paused'] or new['state'] == 'paused')
                if (kind != 'E' or s != 'culprit') and new['state'] != 'active':
                    errs.append(('No healthy schedule is paused or deleted', '', new['state'], False))
            if c['tbl'] in ('occ', 'attempt'):
                key = vm((new or c['old'])['due']) if c['tbl'] == 'occ' else (new or c['old'])['id']
                if not new:
                    errs.append(('History is never removed', key, c['tbl'], False))
                else:
                    now[c['tbl']][key] = new
        for due, o in now['occ'].items():
            if due not in old['occ']:
                dec = vm(o['accepted'])
                if not all(p['state'] != 'open' for p in old['occ'].values()):
                    errs.append(('Accepted only when the one before is finished', due, f'dec {dec:.3f}', False))
                if not (due <= dec < due + period[s] and dec <= when[0]) or prev_close >= dec + 0.001:
                    errs.append(('Accepted is the latest due time', due, f'dec {dec:.3f}', False))
                elif prev_close > dec and not (prev_close_tx and any(sees(c['seen'], prev_close_tx) for c in tx_cs)):
                    errs.append(('Accepted is the latest due time', due, f'same tick {dec:.3f}', None))
                if old['state'] != 'active':
                    errs.append(('Nothing is accepted while paused or deleted', due, old['state'], False))
            elif old['occ'][due]['state'] != 'open':
                if o['state'] != old['occ'][due]['state']:
                    errs.append(('A finished due time does not change', due, o['state'], False))
            elif o['state'] != 'open':
                if when[0] >= closed_at:
                    closed_at, close_tx = when[0], tx_id
                if now['state'] == 'active' and o['state'] == 'unknown':
                    errs.append(('An accepted occurrence is not abandoned', due, o.get('reason'), False))
        if sum(o['state'] == 'open' for o in now['occ'].values()) > 1:
            errs.append(('Accepted only when the one before is finished', '', 'two open in one tx', False))
        for a, row in now['attempt'].items():
            due, was = vm(row['due']), old['attempt'].get(a)
            if not was:
                others = [x['state'] for x in old['attempt'].values() if x['due'] == row['due']]
                if not (now['occ'].get(due, {}).get('state') == 'open' and old['state'] == 'active'):
                    errs.append(('A new attempt needs an open due time', due, old['state'], False))
                if {'running', 'success'} & set(others):
                    errs.append(('No attempt next to another or after a success', due, others, False))
                nl.append({'id': a, 'due': due, 'commit': when[0], 'commit_ms': tx_cs[0]['commit_ms'],
                           'number': sum(x != 'not started' for x in others)})
            elif was['state'] in FINAL:
                if row != was:
                    errs.append(('A finished attempt does not change', due, f"{was['state']}->{row['state']}", False))
            elif row['state'] in ('success', 'failed'):
                ad[a] = (tx_id, when)
                if row['state'] == 'success':
                    ns[due] = (tx_id, when)
            elif row['state'] == 'interrupted':
                ni[a] = when[0]
        done = {vm(a['due']) for a in now['attempt'].values() if a['state'] == 'success'}
        if not all((o['state'] == 'success') == (d in done) for d, o in now['occ'].items()):
            errs.append(('A due time is a success exactly when an attempt was', '', '', False))
        return now, errs, nl, ns, ad, ni, closed_at, close_tx

    def replay_sched(s, txs, order):
        now = {'state': None, 'cursor': None, 'occ': {}, 'attempt': {}, 'until': None, 'ever_paused': False}
        pc, ptx, vers, nl_a, ns_a, ad_a, ni_a, e_a, ac_t = -INF, None, [], [], {}, {}, {}, [], {}
        for tx in order:
            when = saved(tx, txs[tx][0]['commit_ms'])
            nxt, errs, nl, ns, ad, ni, pc, ptx = step_tx(s, now, tx, txs[tx], when, pc, ptx)
            ac_t.update({d: tx for d in nxt['occ'] if d not in now['occ']})
            e_a.extend([(tx, *e) for e in errs])
            nl_a.extend(nl)
            ns_a.update(ns)
            ad_a.update(ad)
            ni_a.update(ni)
            vers.append((when, nxt))
            now = nxt
        return vers, nl_a, ns_a, ad_a, ni_a, e_a, ac_t

    def topo(nodes, vis, extra=None):
        adj = {u: set(vis[u]) for u in nodes}
        if extra:
            adj[extra[0]].add(extra[1])
        indeg = {u: sum(u in adj[x] for x in nodes) for u in nodes}
        out, q = [], [u for u in nodes if indeg[u] == 0]
        while q:
            u = q.pop(0)
            out.append(u)
            for v in adj[u]:
                indeg[v] -= 1
                if indeg[v] == 0:
                    q.append(v)
        return out if len(out) == len(nodes) else None

    by_sched = defaultdict(lambda: defaultdict(list))
    for c in changes:
        row = c['new'] or c['old']
        by_sched[row.get('sched') or row['id']][c['tx']].append(c)
    versions, success, success_tx = defaultdict(list), defaultdict(dict), defaultdict(dict)
    launches, att_saved = defaultdict(list), defaultdict(dict)
    int_commit, acc_tx_by, ever_paused = defaultdict(dict), defaultdict(dict), defaultdict(bool)
    for s, txs in by_sched.items() if has_log else ():
        nodes = sorted(txs, key=lambda t: (txs[t][0]['commit_ms'], int(t)))
        vis = {u: {v for v in nodes if u != v and any(sees(c['seen'], u) for c in txs[v])} for u in nodes}
        order = topo(nodes, vis)
        if order is None:
            rule('Transaction visibility order is acyclic', None, s, 'cycle')
            continue
        vers, nl_a, ns_a, ad_a, ni_a, e_a, ac_t = replay_sched(s, txs, order)
        reach = [1 << i for i in range(len(order))]
        for i in range(len(order) - 1, -1, -1):
            for j in range(i + 1, len(order)):
                if order[j] in vis[order[i]]:
                    reach[i] |= reach[j]
        scopes = {t: ({c['tbl'] for c in txs[t]}, {(c['new'] or c['old']).get('due') for c in txs[t]
                      if c['tbl'] == 'attempt'}) for t in order}
        incomp = [(order[i], order[j]) for i in range(len(order)) for j in range(i + 1, len(order))
                  if not (reach[i] & (1 << j)) and not (reach[j] & (1 << i))
                  and (({'occ', 'sched'} & scopes[order[i]][0] and {'occ', 'sched'} & scopes[order[j]][0])
                       or (scopes[order[i]][1] & scopes[order[j]][1]))]
        mat = set()
        if len(incomp) > 8:
            rule('The order of concurrent transactions is material', None, s, f'{len(incomp)} pairs')
            mat = {t for pair in incomp for t in pair}
        else:
            for u, v in incomp:
                alt = topo(nodes, vis, (v, u))
                if alt and bool(e_a) != bool(replay_sched(s, txs, alt)[5]):
                    rule('The order of concurrent transactions is material', None, s, f'{u}, {v}')
                    mat.update((u, v))
        for tx, name, due, ev, res in e_a:
            if tx not in mat:
                rule(name, res, s, f'due {due}, {ev}')
        versions[s], launches[s], att_saved[s], int_commit[s], acc_tx_by[s] = vers, nl_a, ad_a, ni_a, ac_t
        for d, (tx_s, w_s) in ns_a.items():
            success[s][d], success_tx[s][d] = w_s, tx_s
        now = vers[-1][1]
        ever_paused[s] = now['ever_paused']
        for ln in launches[s]:
            if ln['id'] in now['attempt']:
                ln['row'] = now['attempt'][ln['id']]
        gaps = [g for g in tables.get('gap', []) if g['sched'] == s]
        p_ms = round(period[s] * 1000)
        bad_g = [g for g in gaps if g['count'] < 1 or round(g['last'] - g['first']) != (g['count'] - 1) * p_ms]
        rule('Gap records are well formed', not bad_g, s, bad_g[:2])
        skips = [vm(g['first']) + i * period[s] for g in gaps for i in range(max(0, g['count']))]
        both_ex = sorted(set(now['occ']) & set(skips))
        rule('Every due time is explained at most once', len(skips) == len(set(skips)) and not both_ex, s, both_ex[:3])
        max_i = int(now['cursor'] // period[s]) if now['cursor'] is not None and now['cursor'] >= 0 else -1
        missing = [i * period[s] for i in range(max_i + 1) if i * period[s] not in (set(now['occ']) | set(skips))]
        rule('Every due time is accepted or skipped with a reason', not missing, s, missing[:5])

    # ---------- External commands, overlap, duration, interruption, API attempts ----------
    starts, end_by_due, end_ms_by_due = defaultdict(list), defaultdict(dict), defaultdict(dict)
    def same_att(ha, da):
        return ha.get('state') == da['state'] and ha.get('code') == da['code'] and ha.get('ended') == da['ended']
    for s, lines in data.get('ledger', {}).items():
        if lines is None:
            continue
        for line in lines:
            due_ms, t_ms = int(line[1]), int(line[2])
            due, t = vm(due_ms), vm(t_ms)
            if line[0] == 'E':
                if starts[s]:
                    starts[s][-1].update(end=t, end_ms=t_ms, code=line[3])
                    end_by_due[s][due], end_ms_by_due[s][due] = t, t_ms
                continue
            iso = datetime.fromtimestamp(due_ms / 1000, timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.000Z')
            rule('Key and due time of the command', line[3:5] == [f'{s}/{iso}', iso], s, line[3:5])
            prev = starts[s][-1] if starts[s] else None
            if prev:
                rule('Commands of a schedule never overlap',
                     'end' in prev or any(prev['t'] <= k < t + 0.001 for k in kills), s, f'due {due}, t={t:.3f}')
            life = max((k for k in kills if k < t + 0.001), default=-INF)
            att = next((a for a in reversed(launches[s])
                        if a['due'] == due and life < a['commit'] < t + 0.001 and 'start' not in a), None)
            if has_log:
                auth = False if att is None else (True if att['commit'] <= t else None)
                rule('A command starts only after its attempt is saved, once', auth, s, f'due {due}, t={t:.3f}')
                if due in success[s]:
                    w0 = success[s][due][0]
                    same_s = att is not None and att.get('row', {}).get('state') == 'success'
                    rule('No start after a saved success',
                         True if (t + 0.001 <= w0 or same_s) else (False if t > w0 else None), s, f'due {due}')
            entry = {'due': due, 't': t, 't_ms': t_ms}
            starts[s].append(entry)
            if att is not None:
                att['start'] = entry
        if has_log and versions[s]:
            for due, o in versions[s][-1][1]['occ'].items():
                tx_a = acc_tx_by[s].get(due)
                for d_prev, e_ms in end_ms_by_due[s].items():
                    if d_prev < due:
                        tx_p = success_tx[s].get(d_prev)
                        tie_ok = bool(tx_a and tx_p and any(sees(c['seen'], tx_p) for c in by_sched[s][tx_a]))
                        ord_ok = True if (o['accepted'] > e_ms or (o['accepted'] == e_ms and tie_ok)) else (
                            False if o['accepted'] < e_ms else None)
                        rule('Accepted only after predecessor ended', ord_ok, s, f'{due} vs {vm(e_ms):.3f}')
        for a in launches[s]:
            row, st = a.get('row', {}), a.get('start', {})
            end_t, where = st.get('end'), f"due {a['due']}, commit {a['commit']:.3f}"
            if row.get('state') in ('success', 'failed'):
                ok_r = end_t is not None and row['code'] == f"exit {st.get('code')}" and (
                    row['state'] == 'success') == (st.get('code') == '0')
                rule('A result needs the end of the command', ok_r, s, where)
                if end_t is None:
                    continue
                rule('Healthy commands never fail', row['state'] == 'success', s, where)
                b_end = vm_step_bounds(vm_samples, st['end_ms'], row['ended'])
                rule('The end in the history is not before the real end',
                     True if row['ended'] >= st['end_ms'] else (
                         None if (b_end is None or row['ended'] + b_end[1] >= st['end_ms']) else False), s, where)
                if row['state'] == 'success':
                    w0 = success[s][a['due']][0]
                    rule('Saved only after the end',
                         True if w0 >= end_t + 0.001 else (False if w0 < end_t else None), s, where)
                ran, hi_l, lo_l = row['ran'], (row['ended'] - a['commit_ms']) + Q_MS, (st['end_ms'] - st['t_ms']) - Q_MS
                if ran < 0:
                    dur_res = False
                elif ran > hi_l:
                    sb = vm_step_bounds(vm_samples, a['commit_ms'], row['ended'])
                    dur_res = False if (sb is not None and ran > hi_l + sb[1]) else None
                elif ran < lo_l:
                    sf, ld = vm_step_bounds(vm_samples, st['t_ms'], st['end_ms']), data.get('launch_delay_bound_ms')
                    dur_res = False if (ld is not None and sf is not None and ran < lo_l - sf[0] - ld) else None
                else:
                    dur_res = True
                rule('The duration is that of this attempt', dur_res, s, f'{where}, ran={ran}')
            if row.get('state') == 'interrupted':
                int_at = int_commit[s].get(a['id'], INF)
                rule('Interrupted only by a crash', any(a['commit'] <= k <= int_at for k in kills), s, where)
        h_atts = history.get(s, {}).get('attempts', [])
        h_by_id = {ha.get('attempt'): ha for ha in h_atts}
        rule('API attempts have unique IDs', len(h_by_id) == len(h_atts), s, f'{len(h_by_id)}/{len(h_atts)}')
        hr = data.get('history_read', {}).get(s)
        h_sent = vm(hr[0]) + shift[0] if (hr and shift is not None) else None
        if hr:
            n_bef = sum(1 for x in starts[s] if x['t'] + 0.001 <= h_sent) if h_sent is not None else None
            rule('History survives restart (attempts)', None if n_bef is None else len(h_atts) >= n_bef, s, f'{n_bef}')
        db_atts = versions[s][-1][1]['attempt'] if (has_log and versions[s]) else None
        seen_succ = set()
        for ha in h_atts:
            if db_atts is not None:
                da = db_atts.get(ha.get('attempt'))
                rule('API attempt matches database ID and due', da is not None and ha.get('due') == da['due'], s,
                     ha.get('attempt'))
                if da is not None and ha.get('state') in ('success', 'failed'):
                    rule('API saved result matches database attempt', same_att(ha, da), s, ha.get('attempt'))
            if ha.get('state') in ('success', 'failed') and ha.get('due') is not None:
                d_s = vm(ha['due'])
                rule('Healthy commands never fail (API)', ha['state'] == 'success', s, f'due {d_s}')
                if ha['state'] == 'success':
                    rule('API has at most one success per due', d_s not in seen_succ, s, f'due {d_s}')
                    seen_succ.add(d_s)
                if d_s in end_ms_by_due[s]:
                    rule('The end in the history is not before the real end (API)',
                         ha.get('ended') is not None and ha['ended'] >= end_ms_by_due[s][d_s], s, f'due {d_s}')
        if db_atts is not None and h_sent is not None:
            for aid, da in db_atts.items():
                if da['state'] in ('success', 'failed') and att_saved[s].get(aid, (None, (INF, INF)))[1][1] <= h_sent:
                    ha = h_by_id.get(aid)
                    rule('Saved attempt survives restart in API', ha is not None and same_att(ha, da), s, aid)

    running = sorted((x['t'], s, x.get('end') or next((k for k in kills if k >= x['t']), INF))
                     for s in starts for x in starts[s])
    for t, s, _ in running:
        rule('Never more commands than places', sum(a <= t < b for a, _, b in running) <= data['places'], s, f'{t:.3f}')
    slot_ivs = [(min(a['commit'], a['start']['t']) if 'start' in a else a['commit'],
                 a['start'].get('end') if 'start' in a and 'end' in a['start'] else next(
                     (k for k in kills if k >= a['commit']), INF))
                for s in launches for a in launches[s] if a.get('row', {}).get('state') != 'not started']

    def result(s, due):
        w, e = success[s].get(due, (INF, INF)), end_by_due[s].get(due)
        return (max(w[0], e), w[1]) if e is not None and w[0] < INF else w

    # ---------- HTTP status polls, contextual messages and manual review ----------
    messages, seen_at = set(), defaultdict(dict)
    final_polls = [dict(
        sched=s, t_send_ms=data['history_read'][s][0], t_recv_ms=data['history_read'][s][1], status=200,
        state=h['state'], waiting=h['waiting'], awaiting=h['awaiting'],
        occ_dues_open=[o['due'] for o in h.get('occurrences', []) if o.get('state') == 'open'],
        saved_dues=[a['due'] for a in h['attempts'] if a['state'] == 'success'],
        saved_attempts=[[a['attempt'], a['due'], a['state'], a['code'], a['ended']]
                        for a in h['attempts'] if a['state'] in ('success', 'failed')])
        for s, h in history.items() if s in data.get('history_read', {})]
    all_polls = sorted(data.get('http_polls', []) + final_polls, key=lambda x: x['t_recv_ms'])
    if all_polls and shift is None:
        rule('Clock calibration available for HTTP checks', None, '', 'no clock_probes')
    def idle_due(st_d):
        ops = [d for d, o in st_d['occ'].items() if o['state'] == 'open']
        return ops[0] if len(ops) == 1 and not any(a['state'] == 'running' for a in st_d['attempt'].values()) else None
    for p in all_polls:
        if p['status'] != 200 or shift is None:
            continue
        s, sent, recv = p['sched'], vm(p['t_send_ms']) + shift[0], vm(p['t_recv_ms']) + shift[1]
        rule('HTTP saved results have no duplicate dues', len(p['saved_dues']) == len(set(p['saved_dues'])), s)
        told, wait = {vm(d) for d in p['saved_dues']}, p['waiting']
        rule('Saved results remain visible over HTTP', {d for d, rt in seen_at[s].items() if rt < sent} <= told, s)
        for d in told:
            seen_at[s][d] = min(seen_at[s].get(d, INF), recv)
        if wait and 'occ_dues_open' in p:
            rule('A wait belongs to an open occurrence in the same answer', wait['due'] in p['occ_dues_open'], s)
        if not has_log or not versions[s]:
            continue
        ends = [v[0][1] for v in versions[s][1:]] + [INF]
        poss = [(iv, v) for iv, (v, et) in enumerate(zip(versions[s], ends)) if v[0][0] <= recv and et >= sent]
        rule('The state is true', any(v[1]['state'] == p['state'] for _, v in poss), s, f'{sent:.3f}..{recv:.3f}')
        must_s = {d for d, w in success[s].items() if w[1] <= sent}
        may_s = {d for d, w in success[s].items() if w[0] <= recv}
        rule('Saved results are shown, and only those', must_s <= told <= may_s, s, f'{sent:.3f}..{recv:.3f}')
        if p.get('saved_attempts') is not None:
            sa = p['saved_attempts']
            rule('HTTP saved attempts have unique IDs', len({x[0] for x in sa}) == len(sa), s)
            rule('HTTP saved attempts match database',
                 all(any((da := v[1]['attempt'].get(aid)) is not None and da['due'] == dm and da['state'] == st_a
                         and da['code'] == cd and da['ended'] == ed_a for _, v in poss)
                     for aid, dm, st_a, cd, ed_a in sa), s, f'{sent:.3f}..{recv:.3f}')
        d_id = idle_due(poss[0][1][1]) if poss else None
        long_wait = False
        if d_id is not None and all(idle_due(v[1]) == d_id for _, v in poss):
            k0 = poss[0][0]
            while k0 > 0 and idle_due(versions[s][k0 - 1][1]) == d_id:
                k0 -= 1
            long_wait = versions[s][k0][0][1] <= sent - SILENT
        if wait:
            w_due, txt = vm(wait['due']), wait['because'] or ''
            fits = [v[1] for _, v in poss if v[1]['occ'].get(w_due, {}).get('state') == 'open']
            tried = [any(a['due'] == wait['due'] and a['state'] in ('interrupted', 'running')
                         for a in v['attempt'].values()) for v in fits]
            rule('A wait belongs to an accepted due time', bool(fits), s, f'due {w_due}')
            rule('A recovery is not called a first attempt',
                 not fits or (wait['next'] == 'first attempt') in [not t for t in tried], s, wait['next'])
            rule('A known end of the wait is shown',
                 not fits or any((wait['until'] == v['until']) if (v['until'] and vm(v['until']) > recv)
                                 else (wait['until'] is None or wait['until'] == v['until']) for v in fits), s)
            pl_hi = sum(a <= recv and b > sent for a, b in (slot_ivs or [(x[0], x[2]) for x in running]))
            is_held = bool(wait.get('until') or (fits and all(v['until'] and vm(v['until']) > sent for v in fits)))
            last_rel = max([k for k in kills if k <= sent] + [b for _, b in slot_ivs if b <= sent] + [
                vm(v[1]['until']) for v in versions[s] if v[1]['until'] and vm(v[1]['until']) <= sent], default=-INF)
            sustained_unheld = long_wait and last_rel <= sent - SILENT
            if txt == 'no place' and (is_held or sustained_unheld) and pl_hi < data['places']:
                rule('Message contradicts observed state', False, s, f'no place with places<={pl_hi}/{data["places"]}')
            if txt == 'paused' and p['state'] != 'paused':
                rule('Message contradicts observed state', False, s, f'paused while {p["state"]}')
            ints_n = sum(1 for a in launches[s] if int_commit[s].get(a['id'], INF) <= recv)
            ctx = f"held={int(is_held)} long={int(long_wait)} full={int(pl_hi >= data['places'])} ints={min(ints_n, 2)}"
            messages.add((s, p['state'], wait['next'], txt, ctx))
        if long_wait:
            rule('A wait of more than 2 s is shown with its reason', bool(wait and wait['because']), s, f'{sent:.3f}')
        if len(poss) == 1 and p['state'] == 'active':
            st0 = poss[0][1][1]
            ops = [d for d, o in st0['occ'].items() if o['state'] == 'open']
            if ops and st0['cursor'] is not None:
                exp_aw, d_aw = [], ops[0] + period[s]
                while d_aw <= sent:
                    exp_aw.append(d_aw)
                    d_aw += period[s]
                rule('Waiting due times are shown', set(exp_aw) <= {vm(d) for d in p['awaiting']}, s, f'want={exp_aw}')
    for s, h in history.items():
        for g in h['gaps']:
            if has_log and g['why'] == 'paused' and not ever_paused[s]:
                rule('Message contradicts observed state', False, s, 'skipped paused without pause')
            messages.add((s, h['state'], 'skipped', g['why'], f"paused_ever={int(ever_paused[s])}"))
        for o in h['occurrences']:
            if o['reason']:
                messages.add((s, h['state'], o['state'], o['reason'], f"ints={min(len(int_commit[s]), 2)}"))
    for m in sorted(messages):
        key = ' | '.join(m)
        if key in review:
            rule('The message is true (reviewer)', bool(review[key]), m[0], key)
        else:
            unreviewed.append(key)

    # ---------- Outages, restarts, planned disturbance, healthy & Q02-R1 & C limits ----------
    out_ivs, restart_disp = [], []
    for o in data['outages']:
        is_d = isinstance(o, dict)
        late, okind = (o.get('late', False), o.get('kind', 'injected')) if is_d else (o[2], 'injected')
        d_iv = (o.get('die_vm_s'), o.get('die_vm_s')) if is_d else host(o[0])
        u_iv = host(o['up_host_s'] if is_d else o[1])
        if is_d and d_iv[0] is not None and u_iv is not None:
            dur = (u_iv[0] - d_iv[0], u_iv[1] - d_iv[0])
            r_ok, disp = (False if late else at_most(dur, RESTART)), round(0.5 * (dur[0] + dur[1]), 3)
        elif not is_d:
            r_ok, disp = (not late and (o[1] - o[0]) <= RESTART), round(o[1] - o[0], 3)
        else:
            r_ok, disp = (False if late else None), None
        rule('A restart takes at most 15 s', r_ok, '', f'{okind} late={late}')
        restart_disp.append(disp)
        if okind != 'final':
            out_ivs.append((d_iv, u_iv) if (d_iv is not None and d_iv[0] is not None and u_iv is not None) else None)

    if not calm and data.get('record_enabled', True):
        win_dies, k_errs = [k for k in kills if 0.0 <= k < end], data.get('kill_errors') or []
        req_n = 7 if kind == 'C' else 3 if kind == 'D' else len(data.get('kills', []))
        dist_ok = (not k_errs) and (len(win_dies) >= req_n if kind in ('C', 'D') else (
            req_n >= 1 and len(win_dies) == req_n) if kind in ('A', 'B', 'F') else True)
        rule('Planned disturbance occurred', True if dist_ok else None, '', f'dies={len(win_dies)} errs={len(k_errs)}')

    def number(s, dues, until):
        return tuple(sum(at_most(result(s, d), until) in sure for d in dues) for sure in ((True,), (True, None)))
    def gap_iv(s, dues, until):
        res = sorted((result(s, d) for d in dues if result(s, d)[0] <= until), key=lambda x: x[0])
        lo_p = [(0.0, 0.0)] + [r for r in res if r[1] <= until] + [(until, until)]
        hi_p = [(0.0, 0.0)] + res + [(until, until)]
        return (max(max(0.0, b[0] - a[1]) for a, b in zip(hi_p, hi_p[1:])),
                max(max(0.0, b[1] - a[0]) for a, b in zip(lo_p, lo_p[1:])))
    def in_a_row(s, dues, until, ok_set):
        best = cur = 0
        for d in dues:
            cur = 0 if at_most(result(s, d), until) in ok_set else cur + 1
            best = max(best, cur)
        return best
    def counted(name, s, dues, until, least, row_lim):
        cnt, rows_ = number(s, dues, until), [in_a_row(s, dues, until, ok) for ok in ((True,), (True, None))]
        rule(f'{name}: enough saved', at_least(cnt, least), s, f'{cnt} of {len(dues)}, need {least}')
        rule(f'{name}: not too many missing in a row', at_most((rows_[1], rows_[0]), row_lim), s, rows_)
    def uptime_iv(a_iv, b_iv):
        if a_iv is None or b_iv is None or any(x is None for x in out_ivs):
            return None
        ov_lo = sum(max(0.0, min(b_iv[0], u[0]) - max(a_iv[1], d[1])) for d, u in out_ivs)
        ov_hi = sum(max(0.0, min(b_iv[1], u[1]) - max(a_iv[0], d[0])) for d, u in out_ivs)
        return (max(0.0, b_iv[0] - a_iv[1] - ov_hi), max(0.0, b_iv[1] - a_iv[0] - ov_lo))

    if 'grace' in spec and has_log:
        base = max([k for k in kills if k < end] or [0]) if spec.get('last_kill') else 0
        for s, _, dur, _, _, _ in HEALTHY:
            forced = {0} | ({30} if s == 'long' and 30 + spec['grace'] + dur <= end else set())
            for due in sorted({d for d in versions[s][-1][1]['occ'] if d < end} | forced):
                gr = spec.get('first', {}).get(s, spec['grace']) if due == 0 else spec['grace']
                latest = max(due, base) + gr + dur
                if latest <= data['window_end_s'] or result(s, due)[0] < INF:
                    rule('Saved in time', at_most(result(s, due), latest), s, f'due {due}, max {latest}')
            if s in spec['count']:
                counted('Whole run', s, spec['count'][s], end, spec['least'][s], spec['row'])
    if kind == 'A' and has_log:
        for s, tail in (('fast', range(26, 40, 2)), ('medium', range(30, 40, 6)), ('long', ())):
            dues = [i * period[s] for i in range(int(39 // period[s]) + 1)]
            rs = [result(s, d) for d in dues]
            rule('Q02-R1: first result within 25 s', at_most((min(r[0] for r in rs), min(r[1] for r in rs)), 25), s)
            for d in dues:
                if d in versions[s][-1][1]['occ'] and d <= 15:
                    rule('Q02-R1: saved 25 s after the due time', at_most(result(s, d), d + 25), s, f'due {d}')
            if tail:
                rule('Q02-R1: no gap above 25 s', at_most(gap_iv(s, dues, 40), 25), s)
                counted('Q02-R1', s, dues, 40, (len(dues) + 1) // 2, len(dues))
                rule('Q02-R1: one missing at the end', at_least(number(s, tail, 40), len(tail) - 1), s)
        rule('Q02-R1: long saved by 40', at_most(result('long', 0), 40), 'long')
    c_below = {}
    if kind == 'C' and has_log:
        shorts = {s: number(s, [i * 3 for i in range(14)], spec['window']) for s in history if s.startswith('short')}
        if not calm:
            for s, cnt in shorts.items():
                rule('C: at least 6 results in 40 s', at_least(cnt, spec['each']), s, cnt)
                if cnt[0] < 7:
                    c_below[s] = {'count': cnt, 'starts': len([x for x in starts[s] if x['t'] <= 40])}
            rule('C: at least four short schedules with 7',
                 at_least([sum(c[i] >= 7 for c in shorts.values()) for i in (0, 1)], spec['sevens']), '', shorts)
        by_t = end if calm else spec['long_by']
        for s in history:
            vals = list(success[s].values()) or [(INF, INF)]
            rule('C: everyone gets a result', at_most((min(v[0] for v in vals), min(v[1] for v in vals)), by_t), s)

    # ---------- Culprit uptime limits, eligibility, physical start, two-sided reset & E ----------
    for s in spec.get('culprits', {}) if has_log and not calm else ():
        crashed, firsts = [], set()
        tries = [a for a in launches[s] if a.get('row') and a['commit'] < data['window_end_s']]
        cap = max(FLOOR, len(spec['culprits']) * (spec['time_limit_s'] + SPARE))
        def cur_wait():
            trs = [uptime_iv((crashed[f], crashed[f]), (crashed[-1], crashed[-1])) for f in firsts]
            if not crashed:
                return (FLOOR, FLOOR)
            return None if any(t is None for t in trs) else (
                min(max(FLOOR, min(cap, t[0])) for t in trs), max(max(FLOOR, min(cap, t[1])) for t in trs))
        for i, a in enumerate(tries + [None]):
            before = tries[i - 1] if i else None
            if a is None:
                if before and before['due'] >= end:
                    break
                if before and versions[s][-1][1]['occ'][before['due']]['state'] == 'success':
                    pr, orig = result(s, before['due']), before['due'] + period[s]
                    ready = (max(orig, pr[0]), max(orig, pr[1]))
                else:
                    ready = (crashed[-1], crashed[-1]) if crashed else (0.0, 0.0)
                if ready[0] >= end:
                    break
            elif a['number'] == 0:
                pr, orig = (result(s, before['due']), before['due'] + period[s]) if before else ((0.0, 0.0), 0.0)
                ready = (max(orig, pr[0]), max(orig, pr[1]))
            else:
                ready = (crashed[-1], crashed[-1]) if crashed else (0.0, 0.0)
            wait = cur_wait()
            if a and 'start' in a:
                took = uptime_iv(ready, (a['start']['t'], a['start']['t'] + 0.001))
                rule('Culprit: next start in time', iv_le(took, wait), s, f'due {a["due"]}, {took} vs {wait}')
            elif a and a['row']['state'] == 'interrupted':
                cr_a = next((k for k in kills if a['commit'] <= k < end), None)
                if cr_a is not None and iv_le(uptime_iv(ready, (cr_a, cr_a)), wait) is False:
                    rule('Culprit: next start in time', False, s, f'pre-launch due {a["due"]}')
            else:
                took = uptime_iv(ready, (data['window_end_s'], data['window_end_s']))
                ver = None if (took is None or wait is None) else (False if took[0] > wait[1] else None)
                rule('Culprit: next start in time', ver, s, f'unstarted due {a and a["due"]}, {took} vs {wait}')
            if a is None:
                break
            crash = next((k for k in kills if a['commit'] <= k < end), None)
            if a['row']['state'] == 'interrupted' and crash is not None:
                if not crashed:
                    firsts = {0}
                elif any(x['number'] == 0 and x['row']['state'] == 'success' and x['commit'] > crashed[-1]
                         for x in tries[:i]):
                    gu = uptime_iv((crashed[-1], crashed[-1]), (crash, crash))
                    if gu is None or (gu[0] <= spec['time_limit_s'] + SPARE < gu[1]):
                        firsts.add(len(crashed))
                    elif gu[0] > spec['time_limit_s'] + SPARE:
                        firsts = {len(crashed)}
                crashed.append(crash)
            elif a['due'] < end:
                res = result(s, a['due'])
                lim_iv = (a['start']['t'] + SETTLE, a['start']['t'] + 0.001 + SETTLE) if 'start' in a else None
                unsettled = lim_iv is None or (res[0] == INF and data['window_end_s'] < lim_iv[1])
                s_ok = None if unsettled else iv_le(res, lim_iv)
                rule('Culprit: saved 5 s after the start', s_ok, s, f'due {a["due"]}, res {res}')
        first_s = {}
        for x in starts[s]:
            first_s.setdefault(x['due'], x)
        n_phys = sum(1 for x in first_s.values() if 'end' not in x and any(x['t'] <= k < end for k in kills))
        rule('Culprit: was interrupted', n_phys >= spec.get('starts', 1), s, f'{n_phys} physical, {len(crashed)} kills')

    if kind == 'E':
        st = data.get('e_stats') or {}
        conf, errs = st.get('confirmed_at_s'), st.get('errors_before_confirm', [])
        lost_ok = (not data['kind'].endswith('-lost')) or (st.get('killed_on_reply') and st.get('attempts', 0) >= 2)
        rule('E: disturbance delivery evidence present', True if (st.get('first_attempt_failed') and lost_ok) else None,
             'culprit', st.get('variant'))
        rule('E: idempotent repeat', not any('409' in str(e) for e in errs), 'culprit', errs[:3])
        rule('E: confirmed within 15 s', conf is not None and st['confirm_latency_s'] <= spec['confirm'],
             'culprit', st.get('confirm_latency_s'))
        if conf is not None:
            c_iv = host(conf)
            for x in starts['culprit']:
                att = next((a for a in launches['culprit'] if a.get('start') is x), None)
                l_iv = (att['commit'], x['t'] + 0.001) if att else (x['t'], x['t'] + 0.001)
                rule('E: no start after the confirmation', iv_le(l_iv, c_iv), 'culprit', f'{l_iv} vs {c_iv}')
        rule('E: the state is kept', history.get('culprit', {}).get('state') == (
            'paused' if 'pause' in data['kind'] else 'deleted'), 'culprit')

    # ---------- Unified comparison figures (both --record and --no-record) and verdict ----------
    for s in history:
        dues = [x['due'] for x in starts[s]]
        again = [b['t'] - min(k for k in kills if k >= a['t']) for a, b in zip(starts[s], starts[s][1:])
                 if a['due'] == b['due'] and any(k >= a['t'] for k in kills)]
        if data.get('record_enabled', True):
            sv_w, sv_tot = number(s, list(success[s]), end), len(success[s])
            sv_lo = spread([w[0] - d for d, w in success[s].items()])
            sv_hi = spread([w[1] - d for d, w in success[s].items() if w[1] < INF])
            unb = sum(1 for w in success[s].values() if w[1] == INF)
        else:
            succ_d = {vm(a['due']) for a in history[s]['attempts'] if a['state'] == 'success'}
            sv_w = (sum(1 for d in succ_d if seen_at[s].get(d, INF) <= end),
                    sum(1 for d in succ_d if end_by_due[s].get(d, INF) <= end))
            sv_tot, sv_lo, sv_hi, unb = len(succ_d), None, None, None
        print(json.dumps({
            'schedule': s, 'saved_in_window': sv_w, 'saved_total': sv_tot,
            'additional_attempts': len(dues) - len(set(dues)),
            'skipped': sum(g['count'] for g in tables.get('gap', []) if g['sched'] == s),
            'due_to_first_start': spread([min(x['t'] for x in starts[s] if x['due'] == d) - d for d in set(dues)]),
            'due_to_all_starts': spread([x['t'] - x['due'] for x in starts[s]]),
            'due_to_save_lo': sv_lo, 'due_to_save_hi': sv_hi, 'unbounded_saves': unb,
            'crash_to_next_start': spread(again),
        }))
    if kind == 'B':
        print(json.dumps({'b_triggers': [k['trigger'] for k in data.get('kills', [])]}))
    if c_below:
        print(json.dumps({'c_below_7': c_below}))
    failed, open_ = [f for f in findings if f[1] is False], [f for f in findings if f[1] is None]
    for f in failed + open_:
        print('FAILED ' if f[1] is False else 'UNCLEAR', f[0], f[2], f[3], sep=' | ')
    for m in unreviewed:
        print('REVIEW ', m, sep=' | ')
    print('restarts', restart_disp)
    print('rules', len(findings), 'crashes', len(kills), 'unclear', len(open_))
    print('VERDICT', 'no-record-summary' if not data.get('record_enabled', True) else
          'failed' if failed else 'inconclusive' if open_ else 'review open' if unreviewed else 'passed')

if __name__ == '__main__':
    check_run(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
