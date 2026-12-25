#!/usr/bin/env python3
"""
Measure Host<->VM clock offsets, in-VM clock differences, and commit->save-upper-bound
distributions on q08-harness recordings (method.md draft 1, Q08-architect-51 Task 3).
Also verifies record.sql completeness by rebuilding final_tables.json from change.jsonl.
"""
import collections, json, math, sys
from pathlib import Path

def visible_in_snapshot(tx_int, snap_str):
    parts = snap_str.split(':')
    xmin, xmax = int(parts[0]), int(parts[1])
    xips = set(int(x) for x in parts[2].split(',') if x) if len(parts) > 2 and parts[2] else set()
    return tx_int < xmin or (tx_int < xmax and tx_int not in xips)

def dist(vals):
    if not vals:
        return {'n': 0}
    s = sorted(vals)
    n = len(s)
    pct = lambda p: round(s[min(n - 1, int(math.floor(p * (n - 1))))], 3)
    # Use nearest-rank for p95/p99 so worst tails aren't underestimated
    nr = lambda p: round(s[min(n - 1, max(0, math.ceil(p * n) - 1))], 3)
    return {'n': n, 'min': round(s[0], 3), 'p50': pct(0.5), 'p95': nr(0.95), 'p99': nr(0.99), 'max': round(s[-1], 3)}

def canonical(row):
    return json.dumps(row, sort_keys=True, separators=(',', ':'))

def verify_rebuild(case_dir):
    ft = json.load(open(case_dir / 'final_tables.json'))
    ch_path = case_dir / 'change.jsonl'
    if not ch_path.exists():
        return None
    rebuilt = collections.defaultdict(collections.Counter)
    for line in open(ch_path):
        c = json.loads(line)
        tbl, op = c['tbl'], c['op']
        if op == 'INSERT':
            rebuilt[tbl][canonical(c['new'])] += 1
        elif op == 'UPDATE':
            k_old = canonical(c['old'])
            rebuilt[tbl][k_old] -= 1
            if rebuilt[tbl][k_old] == 0: del rebuilt[tbl][k_old]
            rebuilt[tbl][canonical(c['new'])] += 1
        elif op == 'DELETE':
            k_old = canonical(c['old'])
            rebuilt[tbl][k_old] -= 1
            if rebuilt[tbl][k_old] == 0: del rebuilt[tbl][k_old]
    diffs = {}
    for tbl in sorted(set(ft) | set(rebuilt)):
        want = collections.Counter(canonical(r) for r in ft.get(tbl, []))
        if want != rebuilt[tbl]:
            diffs[tbl] = {'want_n': sum(want.values()), 'rebuilt_n': sum(rebuilt[tbl].values())}
    return diffs

def analyze(case_dirs):
    host_vm_by_phase = collections.defaultdict(list)
    host_vm_half_rtt = []
    host_vm_bounds = []
    drift_runs = []

    svc_to_db_acc, svc_to_db_beg, svc_to_db_end = [], [], []
    cmd_e_to_svc_end, cmd_e_to_commit, commit_to_cmd_s = [], [], []
    die_vs_host_kill = []
    commit_to_ub_db, commit_to_ub_http, commit_to_ub_method = [], [], []
    ub_db_missing = 0
    per_kind = collections.defaultdict(lambda: collections.defaultdict(list))

    for cd in case_dirs:
        rec = json.load(open(cd / 'record.json'))
        kind = rec['kind']
        A_ms = rec['anchor_s'] * 1000.0
        rp = rec['record_proof']
        diffs = verify_rebuild(cd)
        print(f'CHECK {cd.parent.name}/{cd.name}: rec={rec["record_enabled"]} open_tx={rp["end"]["open_transactions"]} trig_start={len(rp["start"]["triggers"])} trig_end={len(rp["end"]["triggers"])} removed={rp.get("removed")} rebuild_diffs={diffs}')

        probes = rec['clock_probes']
        for p in probes:
            host_vm_by_phase[p['phase']].append(p['offset_mid_ms'])
            host_vm_half_rtt.append(p['half_rtt_ms'])
            host_vm_bounds.append((p['t_vm_ms'] - p['t_host_recv_ms'], p['t_vm_ms'] - p['t_host_send_ms']))
        if len(probes) >= 2:
            drift_runs.append(round(probes[-1]['offset_mid_ms'] - probes[0]['offset_mid_ms'], 3))
        mean_off = sum(p['offset_mid_ms'] for p in probes) / len(probes) if probes else 0.0

        # Container die (VM) vs host kill return
        dies = sorted(e['time_vm_ms'] for e in rec['container_events'] if e['action'] == 'die')
        host_kills = sorted([A_ms + k['t_s'] * 1000.0 for k in rec['kills']] + [A_ms + t * 1000.0 for t in rec['extra_kill_ts_s']])
        for hk in host_kills:
            if dies:
                nearest = min(dies, key=lambda d: abs(d - hk))
                if abs(nearest - hk) < 500:
                    die_vs_host_kill.append(nearest - hk)

        if not rec['record_enabled']:
            continue
        changes = [json.loads(l) for l in open(cd / 'change.jsonl')]
        # Pre-parse snapshots for visibility lookup
        parsed = [(int(c['tx']), c['at_ms'], c['commit_ms'], c['seen']) for c in changes]

        # Build ledger maps
        starts_by = collections.defaultdict(list)
        ends_by = {}
        for nm, lines in rec['ledger'].items():
            for parts in lines:
                if parts[0] == 'S':
                    starts_by[(nm, int(parts[1]))].append(int(parts[2]))
                elif parts[0] == 'E' and parts[3] == '0':
                    ends_by[(nm, int(parts[1]))] = int(parts[2])

        # Build HTTP first-seen map (host t_recv_ms converted to VM via mean_off, and also raw)
        http_first_vm = {}
        for p in rec['http_polls']:
            nm = p['sched']
            for dm in p['saved_dues']:
                k = (nm, int(dm))
                t_vm = p['t_recv_ms'] + mean_off
                if k not in http_first_vm or t_vm < http_first_vm[k]:
                    http_first_vm[k] = t_vm
        for nm, h in rec['history'].items():
            hr = rec['history_read'].get(nm)
            if not hr: continue
            t_vm = hr[1] + mean_off
            for a in h.get('attempts', []):
                if a.get('state') == 'success':
                    k = (nm, int(a['due']))
                    if k not in http_first_vm or t_vm < http_first_vm[k]:
                        http_first_vm[k] = t_vm

        att_commits = collections.defaultdict(list)
        for idx_c, c in enumerate(changes):
            row = c['new'] or {}
            if c['tbl'] == 'occ' and c['op'] == 'INSERT' and row.get('accepted') is not None:
                svc_to_db_acc.append(c['at_ms'] - row['accepted'])
            elif c['tbl'] == 'attempt' and c['op'] == 'INSERT':
                if row.get('begun') is not None:
                    svc_to_db_beg.append(c['at_ms'] - row['begun'])
                att_commits[(row['sched'], int(row['due']))].append(c['commit_ms'])
            elif c['tbl'] == 'attempt' and c['op'] == 'UPDATE' and row.get('state') == 'success':
                nm, dm = row['sched'], int(row['due'])
                if row.get('ended') is not None:
                    svc_to_db_end.append(c['at_ms'] - row['ended'])
                if (nm, dm) in ends_by:
                    if row.get('ended') is not None:
                        cmd_e_to_svc_end.append(row['ended'] - ends_by[(nm, dm)])
                    cmd_e_to_commit.append(c['commit_ms'] - ends_by[(nm, dm)])
                # Section 1 upper bounds: DB visibility & HTTP first answer
                tx_i = int(c['tx'])
                cm = c['commit_ms']
                at_i = c['at_ms']
                ub_db = None
                for l_tx, l_at, _, l_seen in parsed[idx_c + 1:]:
                    if l_tx != tx_i and l_at > at_i and visible_in_snapshot(tx_i, l_seen):
                        ub_db = l_at
                        break
                ub_h = http_first_vm.get((nm, dm))
                if ub_db is not None:
                    commit_to_ub_db.append(ub_db - cm)
                    per_kind[kind]['ub_db'].append(ub_db - cm)
                else:
                    ub_db_missing += 1
                if ub_h is not None:
                    commit_to_ub_http.append(ub_h - cm)
                    per_kind[kind]['ub_http'].append(ub_h - cm)
                cands = [x for x in (ub_db, ub_h) if x is not None]
                if cands:
                    m_ub = min(cands) - cm
                    commit_to_ub_method.append(m_ub)
                    per_kind[kind]['ub_method'].append(m_ub)

        # Match physical starts S to nearest preceding attempt commit in same life
        for (nm, dm), s_list in starts_by.items():
            ac_list = sorted(att_commits.get((nm, dm), []))
            for s_ms in s_list:
                life_start = max((d for d in dies if d <= s_ms), default=0.0)
                cands = [ct for ct in ac_list if life_start < ct <= s_ms + 2.0]
                if cands:
                    commit_to_cmd_s.append(s_ms - max(cands))

    print('\n=== 1. Host <-> VM Clock Offset (t_vm - t_host, ms) ===')
    for ph in ('start', 'during', 'end'):
        print(f'  phase={ph:6s}: {dist(host_vm_by_phase[ph])}')
    all_hv = sum(host_vm_by_phase.values(), [])
    print(f'  ALL       : {dist(all_hv)}')
    print(f'  half_rtt  : {dist(host_vm_half_rtt)}')
    print(f'  bounds    : worst_lo={round(min(x[0] for x in host_vm_bounds), 3)}ms, worst_hi={round(max(x[1] for x in host_vm_bounds), 3)}ms, run_drifts={drift_runs}')

    print('\n=== 2. In-VM Clock Differences (ms) ===')
    print(f'  db_at - svc_accepted (Date.now) : {dist(svc_to_db_acc)}')
    print(f'  db_at - svc_begun    (Date.now) : {dist(svc_to_db_beg)}')
    print(f'  db_at - svc_ended    (Date.now) : {dist(svc_to_db_end)}')
    print(f'  svc_ended - cmd_E    (both ms)  : {dist(cmd_e_to_svc_end)}')
    print(f'  cmd_S - att_commit   (ms - us)  : {dist(commit_to_cmd_s)}')
    print(f'  save_commit - cmd_E  (us - ms)  : {dist(cmd_e_to_commit)}')
    print(f'  vm_die - host_kill   (VM - Host): {dist(die_vs_host_kill)}')

    print('\n=== 3. Commit -> Saving Upper Bound (method.md Sec 1, ms) ===')
    print(f'  ALL commit -> next visible DB change (missing={ub_db_missing}): {dist(commit_to_ub_db)}')
    print(f'  ALL commit -> first 1Hz HTTP answer               : {dist(commit_to_ub_http)}')
    print(f'  ALL commit -> method Sec 1 min(DB, HTTP)          : {dist(commit_to_ub_method)}')
    for k in sorted(per_kind):
        print(f'  Workload {k}: DB={dist(per_kind[k]["ub_db"])}')
        print(f'  Workload {k}: HTTP={dist(per_kind[k]["ub_http"])}')
        print(f'  Workload {k}: Method={dist(per_kind[k]["ub_method"])}')

if __name__ == '__main__':
    base = Path('/private/tmp/claude-501/s/846267384818/scratchpad/arch/architect-audit/q08-harness/runs')
    dirs = sorted(p for grp in ('A-rec2', 'C-rec') for p in (base / grp).glob('*-*'))
    analyze(dirs)
