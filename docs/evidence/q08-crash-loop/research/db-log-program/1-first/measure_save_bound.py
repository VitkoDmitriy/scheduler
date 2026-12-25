#!/usr/bin/env python3
"""
Measure saving-time upper bounds in Workload A under method.md draft 3:
- First seen (snapshot visibility) AND proved on disk (WAL flush_lsn >= insert_lsn at first seen)
- Verify draft 3 proofs: fsync=on, permanent tables (relpersistence='p'), 0 DDL events,
  0 open / 0 prepared txns, SHA-256 + row count match, unbroken old/new chain replay,
  and clean crash restarts under restricted svc_app rights.
Usage: python3 measure_save_bound.py <case_dir> [...]
"""
import bisect, hashlib, json, sys

def parse_snap(s):
    xmin, xmax, xips = s.split(':')
    return int(xmin), int(xmax), set(int(x) for x in xips.split(',') if x)

def tx_visible(tx, snap):
    xmin, xmax, xips = snap
    return tx < xmin or (tx < xmax and tx not in xips)

def parse_lsn(s):
    hi, lo = s.split('/')
    return (int(hi, 16) << 32) + int(lo, 16)

def pct(vals, p):
    if not vals:
        return None
    s = sorted(vals)
    idx = min(len(s) - 1, max(0, int((len(s) - 1) * p)))
    return round(s[idx], 3)

def replay_matches(changes, final_tables):
    state = {'sched': {}, 'occ': {}, 'attempt': {}, 'gap': []}
    def key_of(tbl, row):
        if tbl == 'sched': return row['id']
        if tbl == 'occ': return (row['sched'], row['due'])
        if tbl == 'attempt': return row['id']
        return None
    mismatches = 0
    for c in changes:
        tbl, op, old, new = c['tbl'], c['op'], c['old'], c['new']
        if tbl == 'gap':
            if op == 'INSERT':
                state['gap'].append(new)
            elif op == 'DELETE':
                if old in state['gap']: state['gap'].remove(old)
                else: mismatches += 1
            else:
                mismatches += 1
            continue
        k = key_of(tbl, new if op != 'DELETE' else old)
        if op == 'INSERT':
            if k in state[tbl]: mismatches += 1
            state[tbl][k] = new
        elif op == 'UPDATE':
            if state[tbl].get(k) != old: mismatches += 1
            state[tbl][k] = new
        elif op == 'DELETE':
            if state[tbl].get(k) != old: mismatches += 1
            state[tbl].pop(k, None)
    ok = (mismatches == 0)
    for tbl in ('sched', 'occ', 'attempt'):
        got = {key_of(tbl, r): r for r in final_tables.get(tbl, [])}
        if got != state[tbl]:
            ok = False
    gap_key = lambda r: (r['sched'], r['first'], r['last'], r['count'], r['why'])
    if sorted(state['gap'], key=gap_key) != sorted(final_tables.get('gap', []), key=gap_key):
        ok = False
    return ok, mismatches

def analyze(case_dir):
    rec = json.load(open(f'{case_dir}/record.json'))
    start = rec['record_proof']['start']
    end = rec['record_proof']['end']
    ch_bytes = open(f'{case_dir}/change.jsonl', 'rb').read()
    changes = [json.loads(l) for l in ch_bytes.decode().splitlines() if l.strip()]
    snaps = [json.loads(l) for l in open(f'{case_dir}/snapshots.jsonl') if l.strip()]
    final_tables = json.load(open(f'{case_dir}/final_tables.json'))

    sha_ok = (hashlib.sha256(ch_bytes).hexdigest() == end['change_sha256_db'] and len(changes) == end['change_count_db'])
    chain_ok, chain_mismatches = replay_matches(changes, final_tables)
    all_perm = all(t.get('persistence') == 'p' for t in start.get('tables', []))
    fsync_on = (start.get('fsync') == 'on')

    snaps.sort(key=lambda x: x['at_vm_ms'])
    has_lsn = bool(snaps and 'written' in snaps[0])
    parsed = [(s['at_vm_ms'], parse_snap(s['snap']), parse_lsn(s['written']) if has_lsn else 0, parse_lsn(s['disk']) if has_lsn else 0) for s in snaps]
    snap_times = [p[0] for p in parsed]
    snap_dts = [round(snap_times[i] - snap_times[i - 1], 2) for i in range(1, len(snap_times))]

    seen_widths, disk_widths = [], []
    missing_disk, later_than_seen = 0, 0
    for c in changes:
        if c['tbl'] == 'attempt' and c['op'] == 'UPDATE' and c['new'].get('state') == 'success':
            tx = int(c['tx'])
            cm = c['commit_ms']
            idx = max(0, bisect.bisect_left(snap_times, cm) - 2)
            first_i = None
            for k in range(idx, len(parsed)):
                if tx_visible(tx, parsed[k][1]):
                    first_i = k
                    break
            if first_i is None:
                missing_disk += 1
                continue
            seen_t = parsed[first_i][0]
            seen_widths.append(max(0.0, seen_t - cm))
            if has_lsn:
                need = parsed[first_i][2]
                disk_t = None
                for k in range(first_i, len(parsed)):
                    if parsed[k][3] >= need:
                        disk_t = parsed[k][0]
                        break
                if disk_t is None:
                    missing_disk += 1
                else:
                    disk_widths.append(max(0.0, disk_t - cm))
                    if disk_t > seen_t:
                        later_than_seen += 1

    outage_durs = [round(o[1] - o[0], 3) for o in rec['outages']]
    return {
        'case': case_dir.split('/')[-1],
        'format': rec.get('format_version'),
        'mode': rec['mode'], 'kind': rec['kind'],
        'kills': len(rec['kills']),
        'all_restarts_succeeded': all(not o[2] for o in rec['outages']),
        'restart_max_s': max(outage_durs) if outage_durs else None,
        'fsync_on': fsync_on, 'all_tables_permanent': all_perm,
        'changes': len(changes),
        'sha256_and_count_match': sha_ok,
        'ddl_events': len(end.get('ddl_events', [])),
        'open_tx_end': end['open_transactions'],
        'prepared_end': end['prepared_xacts'],
        'chain_replay_ok': chain_ok, 'chain_mismatches': chain_mismatches,
        'snapshot_polls': len(snaps),
        'poll_interval_ms': {'p50': pct(snap_dts, 0.50), 'p95': pct(snap_dts, 0.95), 'max': round(max(snap_dts), 2) if snap_dts else None},
        'saved_results': len(seen_widths) + (missing_disk if not has_lsn else 0),
        'first_seen_ms': {'n': len(seen_widths), 'p50': pct(seen_widths, 0.50), 'p95': pct(seen_widths, 0.95), 'p99': pct(seen_widths, 0.99), 'max': round(max(seen_widths), 3) if seen_widths else None},
        'proved_on_disk_ms': {'n': len(disk_widths), 'p50': pct(disk_widths, 0.50), 'p95': pct(disk_widths, 0.95), 'p99': pct(disk_widths, 0.99), 'max': round(max(disk_widths), 3) if disk_widths else None, 'later_than_seen': later_than_seen, 'missing': missing_disk},
    }

if __name__ == '__main__':
    print(json.dumps([analyze(d) for d in sys.argv[1:]], indent=2))
