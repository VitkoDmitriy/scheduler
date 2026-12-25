#!/usr/bin/env python3
"""
Build the 8 harness controls (U01-U08) and 21 exact boundary traces (X01-X29)
from completed Draft-4 live parent runs, preserving causal coherence and valid
SHA-256 / final_tables / snapshots / ledger / HTTP consistency.
Usage: python3 build_u_and_x.py
"""
import hashlib, json, shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
LIVE = HERE / 'live'
OUT = HERE / 'ux'

def load_run(src_dir):
    rec = json.loads((src_dir / 'record.json').read_text())
    chs = [json.loads(l) for l in (src_dir / 'change.jsonl').read_text().splitlines() if l.strip()]
    snaps = [json.loads(l) for l in (src_dir / 'snapshots.jsonl').read_text().splitlines() if l.strip()]
    return rec, chs, snaps

def rebuild_tables(chs):
    tbls = {'sched': [], 'occ': [], 'attempt': [], 'gap': []}
    for c in chs:
        if c['old'] and c['old'] in tbls[c['tbl']]:
            tbls[c['tbl']].remove(c['old'])
        if c['new']:
            tbls[c['tbl']].append(c['new'])
    return tbls

def save_run(dst_dir, rec, chs, snaps, keep_change=True, recompute_meta=True):
    if dst_dir.exists():
        shutil.rmtree(dst_dir)
    dst_dir.mkdir(parents=True)
    if keep_change:
        ch_bytes = ('\n'.join(json.dumps(c, separators=(',', ':')) for c in chs) + ('\n' if chs else '')).encode()
        (dst_dir / 'change.jsonl').write_bytes(ch_bytes)
        if recompute_meta:
            tbls = rebuild_tables(chs)
            (dst_dir / 'final_tables.json').write_text(json.dumps(tbls))
            end = rec['record_proof']['end']
            end['change_count_db'] = len(chs)
            end['change_count_file'] = len(chs)
            end['change_sha256_db'] = hashlib.sha256(ch_bytes).hexdigest()
            end['change_sha256_file'] = end['change_sha256_db']
            end['sha256_match'] = True
    (dst_dir / 'snapshots.jsonl').write_text('\n'.join(json.dumps(s) for s in snaps) + ('\n' if snaps else ''))
    (dst_dir / 'record.json').write_text(json.dumps(rec))

def parse_snap(s):
    lo, hi, xips = s.split(':')
    return int(lo), int(hi), [int(x) for x in xips.split(',') if x]

def fmt_snap(lo, hi, xips):
    return f'{lo}:{hi}:{",".join(str(x) for x in sorted(set(xips)))}'

def parse_lsn(s):
    a, b = s.split('/')
    return (int(a, 16) << 32) | int(b, 16)

def fmt_lsn(v):
    return f'{v >> 32:X}/{v & 0xffffffff:08X}'

def hide_tx(snap_str, tx_i):
    lo, hi, xips = parse_snap(snap_str)
    if tx_i < hi and tx_i not in xips:
        xips.append(tx_i)
        lo = min(lo, tx_i)
    return fmt_snap(lo, hi, xips)

def show_tx(snap_str, tx_i):
    lo, hi, xips = parse_snap(snap_str)
    xips = [x for x in xips if x != tx_i]
    hi = max(hi, tx_i + 1)
    lo = min(lo, hi)
    return fmt_snap(lo, hi, xips)

def set_save_interval(rec, chs, snaps, sched, due_s, lo_s, hi_s, move_end_s=None):
    """Set saving interval [lo_s, hi_s] for (sched, due_s) without disturbing any other transaction's snapshot."""
    A = rec['anchor_s'] * 1000
    due_ms = A + round(due_s * 1000)
    tx_id = next(c['tx'] for c in chs if c['tbl'] == 'attempt' and c['op'] == 'UPDATE'
                 and c['new'].get('sched') == sched and c['new'].get('due') == due_ms and c['new'].get('state') == 'success')
    tx_i = int(tx_id)
    lo_ms, hi_ms = A + lo_s * 1000.0, A + hi_s * 1000.0
    for c in chs:
        if c['tx'] == tx_id:
            c['commit_ms'] = lo_ms
            c['at_ms'] = lo_ms - 1.0
            if move_end_s is not None and c['tbl'] == 'attempt' and c['new'] and c['new'].get('ended') is not None:
                c['new']['ended'] = A + round(move_end_s * 1000)
    if move_end_s is not None:
        end_ms = A + round(move_end_s * 1000)
        for ln in rec['ledger'][sched]:
            if ln[0] == 'E' and int(ln[1]) == due_ms:
                ln[2] = str(end_ms)
        for a in rec['history'][sched]['attempts']:
            if a['due'] == due_ms and a['state'] == 'success':
                a['ended'] = end_ms
    # Drop HTTP polls of `sched` whose saved_dues/waiting straddle the shifted save window
    for p in rec['http_polls']:
        if p['sched'] == sched:
            if p['t_recv_ms'] < lo_ms and due_ms in p['saved_dues']:
                p['saved_dues'] = [d for d in p['saved_dues'] if d != due_ms]
            elif p['t_send_ms'] > hi_ms and due_ms not in p['saved_dues']:
                p['saved_dues'] = sorted(p['saved_dues'] + [due_ms])
    # Hide tx_i strictly before lo_ms; show tx_i from lo_ms onward using local neighboring snapshots only!
    snaps.sort(key=lambda x: x['at_vm_ms'])
    for s in snaps:
        if s['at_vm_ms'] < lo_ms:
            s['snap'] = hide_tx(s['snap'], tx_i)
        else:
            s['snap'] = show_tx(s['snap'], tx_i)
    # Find neighbor snap just before lo_ms and just before hi_ms to synthesize exact LSN target
    before_lo = [s for s in snaps if s['at_vm_ms'] < lo_ms]
    base_lo = before_lo[-1] if before_lo else snaps[0]
    before_hi = [s for s in snaps if s['at_vm_ms'] < hi_ms]
    base_hi = before_hi[-1] if before_hi else base_lo
    # Target LSN = max(written in [lo_ms, hi_ms)) + 16; keep disk < target on [lo_ms, hi_ms) and >= target from hi_ms on
    in_win = [s for s in snaps if lo_ms <= s['at_vm_ms'] < hi_ms]
    base_w = max([parse_lsn(base_lo['written'])] + [parse_lsn(s['written']) for s in in_win])
    target = base_w + 16
    lo_snap = {'snap': show_tx(base_lo['snap'], tx_i), 'written': fmt_lsn(target),
               'disk': fmt_lsn(min(parse_lsn(base_lo['disk']), target - 1)), 'at_vm_ms': lo_ms + 0.2}
    hi_snap = {'snap': show_tx(base_hi['snap'], tx_i), 'written': fmt_lsn(max(parse_lsn(base_hi['written']), target)),
               'disk': fmt_lsn(max(parse_lsn(base_hi['disk']), target)), 'at_vm_ms': hi_ms}
    for s in snaps:
        if lo_ms <= s['at_vm_ms'] < hi_ms:
            if parse_lsn(s['disk']) >= target:
                s['disk'] = fmt_lsn(target - 1)
        elif s['at_vm_ms'] >= hi_ms:
            if parse_lsn(s['written']) < target:
                s['written'] = fmt_lsn(target)
            if parse_lsn(s['disk']) < target:
                s['disk'] = fmt_lsn(target)
    snaps.append(lo_snap)
    snaps.append(hi_snap)
    snaps.sort(key=lambda x: x['at_vm_ms'])

def remove_dues_after_skip(rec, chs, sched, drop_dues_s):
    A = rec['anchor_s'] * 1000
    drop_ms = {A + round(d * 1000) for d in drop_dues_s}
    chs[:] = [c for c in chs if not ((c['new'] or c['old']).get('sched') == sched and (c['new'] or c['old']).get('due') in drop_ms)]
    ins_idx = next(i for i, c in enumerate(chs) if c['tbl'] == 'sched' and c['op'] == 'INSERT' and c['new']['id'] == sched) + 1
    base_tx, base_seen, base_cm = chs[ins_idx - 1]['tx'], chs[ins_idx - 1]['seen'], chs[ins_idx - 1]['commit_ms']
    for k, dm in enumerate(sorted(drop_ms)):
        g = {'sched': sched, 'first': dm, 'last': dm, 'count': 1, 'why': 'newer'}
        chs.insert(ins_idx + k, {'seq': 0, 'tx': base_tx, 'seen': base_seen, 'tbl': 'gap', 'op': 'INSERT',
                                 'old': None, 'new': g, 'at_ms': base_cm, 'commit_ms': base_cm})
        rec['history'][sched]['gaps'].append(g)
    for idx, c in enumerate(chs, 1):
        c['seq'] = idx
    rec['ledger'][sched] = [ln for ln in rec['ledger'][sched] if int(ln[1]) not in drop_ms]
    rec['history'][sched]['occurrences'] = [o for o in rec['history'][sched]['occurrences'] if o['due'] not in drop_ms]
    rec['history'][sched]['attempts'] = [a for a in rec['history'][sched]['attempts'] if a['due'] not in drop_ms]
    for p in rec['http_polls']:
        if p['sched'] == sched:
            p['saved_dues'] = [d for d in p['saved_dues'] if d not in drop_ms]
            if p.get('occ_dues_open'):
                p['occ_dues_open'] = [d for d in p['occ_dues_open'] if d not in drop_ms]
            if p.get('waiting') and p['waiting'].get('due') in drop_ms:
                p['waiting'] = None

def build_all():
    OUT.mkdir(parents=True, exist_ok=True)
    # --- U01-U08 ---
    rec, chs, snaps = load_run(LIVE / 'PD')
    save_run(OUT / 'U01', rec, [], snaps, keep_change=False)
    shutil.copy(LIVE / 'PD' / 'final_tables.json', OUT / 'U01' / 'final_tables.json')

    rec, chs, snaps = load_run(LIVE / 'PD')
    last_tx = chs[-1]['tx']
    save_run(OUT / 'U02', rec, [c for c in chs if c['tx'] != last_tx], snaps, recompute_meta=False)
    shutil.copy(LIVE / 'PD' / 'final_tables.json', OUT / 'U02' / 'final_tables.json')

    rec, chs, snaps = load_run(LIVE / 'PD')
    rec['record_proof']['end']['open_transactions'] = 1
    save_run(OUT / 'U03', rec, chs, snaps, recompute_meta=False)
    shutil.copy(LIVE / 'PD' / 'final_tables.json', OUT / 'U03' / 'final_tables.json')

    rec, chs, snaps = load_run(LIVE / 'PD')
    del rec['ledger']['long']
    save_run(OUT / 'U04', rec, chs, snaps, recompute_meta=False)
    shutil.copy(LIVE / 'PD' / 'final_tables.json', OUT / 'U04' / 'final_tables.json')

    # U05 (PA): stop collecting at 60 while culprit repayment outstanding
    rec, chs, snaps = load_run(LIVE / 'PA')
    A = rec['anchor_s'] * 1000
    cut_ms = A + 60000.0
    chs_60 = [c for c in chs if c['commit_ms'] <= cut_ms]
    snaps_60 = [s for s in snaps if s['at_vm_ms'] <= cut_ms + 200]
    rec['window_end_s'] = 60.0
    rec['http_polls'] = [p for p in rec['http_polls'] if p['t_recv_ms'] <= cut_ms]
    rec['container_events'] = [e for e in rec['container_events'] if e['time_vm_ms'] <= cut_ms]
    for s in rec['ledger']:
        rec['ledger'][s] = [ln for ln in rec['ledger'][s] if int(ln[2]) <= cut_ms]
    t60 = rebuild_tables(chs_60)
    for s in rec['history']:
        last_p = [p for p in rec['http_polls'] if p['sched'] == s][-1]
        rec['history'][s]['occurrences'] = [o for o in t60['occ'] if o['sched'] == s]
        rec['history'][s]['attempts'] = [dict(a, attempt=a['id']) for a in t60['attempt'] if a['sched'] == s]
        rec['history'][s]['gaps'] = [g for g in t60['gap'] if g['sched'] == s]
        rec['history'][s]['waiting'] = last_p['waiting']
        rec['history'][s]['awaiting'] = last_p['awaiting']
        rec['history_read'][s] = [last_p['t_send_ms'], last_p['t_recv_ms']]
    save_run(OUT / 'U05', rec, chs_60, snaps_60, recompute_meta=True)

    rec, chs, snaps = load_run(LIVE / 'K01')
    save_run(OUT / 'U06', rec, [], snaps, keep_change=False)
    shutil.copy(LIVE / 'K01' / 'final_tables.json', OUT / 'U06' / 'final_tables.json')

    rec, chs, snaps = load_run(LIVE / 'PD')
    rec['record_proof']['start']['triggers'] = rec['record_proof']['start']['triggers'][1:]
    save_run(OUT / 'U07', rec, chs, snaps, recompute_meta=False)
    shutil.copy(LIVE / 'PD' / 'final_tables.json', OUT / 'U07' / 'final_tables.json')

    rec, chs, snaps = load_run(LIVE / 'PE3')
    rec['e_stats']['killed_on_reply'] = False
    rec['e_stats']['first_attempt_failed'] = False
    rec['e_stats']['attempts'] = 1
    save_run(OUT / 'U08', rec, chs, snaps, recompute_meta=False)
    shutil.copy(LIVE / 'PE3' / 'final_tables.json', OUT / 'U08' / 'final_tables.json')

    # --- X01-X29 ---
    # X01 (PA): fast due 58 saved in [59.99, 60.04] -> passed
    rec, chs, snaps = load_run(LIVE / 'PA')
    set_save_interval(rec, chs, snaps, 'fast', 58, 59.99, 60.04)
    save_run(OUT / 'X01', rec, chs, snaps)

    # X02 (PA): fast has 9 other saves by 40, 10th (due=38) straddles 40 -> inconclusive
    rec, chs, snaps = load_run(LIVE / 'PA')
    remove_dues_after_skip(rec, chs, 'fast', [2, 4, 6, 8, 10, 14, 16, 18, 20, 22])
    set_save_interval(rec, chs, snaps, 'fast', 38, 39.98, 40.03)
    save_run(OUT / 'X02', rec, chs, snaps)

    # X03 (PA): long due 0 saved in [24.98, 25.03] -> inconclusive
    rec, chs, snaps = load_run(LIVE / 'PA')
    A = rec['anchor_s'] * 1000
    long_s = [ln for ln in rec['ledger']['long'] if ln[0] == 'S' and int(ln[1]) == A]
    if long_s:
        long_s[-1][2] = str(A + 14960)
    att_ins = [c for c in chs if c['tbl'] == 'attempt' and c['op'] == 'INSERT' and c['new']['sched'] == 'long' and c['new']['due'] == A]
    if att_ins:
        att_ins[-1]['commit_ms'] = A + 14950.0
        att_ins[-1]['at_ms'] = A + 14949.0
    set_save_interval(rec, chs, snaps, 'long', 0, 24.98, 25.03, move_end_s=24.97)
    rec['http_polls'] = [p for p in rec['http_polls'] if p['sched'] != 'long']
    save_run(OUT / 'X03', rec, chs, snaps)

    # X04 (PA): long due 0 saved in [24.97, 25.000] -> passed
    rec, chs, snaps = load_run(LIVE / 'PA')
    A = rec['anchor_s'] * 1000
    long_s = [ln for ln in rec['ledger']['long'] if ln[0] == 'S' and int(ln[1]) == A]
    if long_s:
        long_s[-1][2] = str(A + 14950)
    att_ins = [c for c in chs if c['tbl'] == 'attempt' and c['op'] == 'INSERT' and c['new']['sched'] == 'long' and c['new']['due'] == A]
    if att_ins:
        att_ins[-1]['commit_ms'] = A + 14940.0
        att_ins[-1]['at_ms'] = A + 14939.0
    set_save_interval(rec, chs, snaps, 'long', 0, 24.97, 25.000, move_end_s=24.96)
    rec['http_polls'] = [p for p in rec['http_polls'] if p['sched'] != 'long']
    save_run(OUT / 'X04', rec, chs, snaps)

    # X05 (PA): 3 separated fast misses (42, 48, 54) + due 58 straddles 60 -> inconclusive (13 or 14 of 17)
    rec, chs, snaps = load_run(LIVE / 'PA')
    remove_dues_after_skip(rec, chs, 'fast', [42, 48, 54])
    set_save_interval(rec, chs, snaps, 'fast', 58, 59.99, 60.01)
    save_run(OUT / 'X05', rec, chs, snaps)

    # X06 (PB): 1 earlier medium miss (48) + due 72 straddles 75 -> inconclusive (4 or 5 of 6)
    rec, chs, snaps = load_run(LIVE / 'PB')
    remove_dues_after_skip(rec, chs, 'medium', [48])
    set_save_interval(rec, chs, snaps, 'medium', 72, 74.99, 75.02)
    save_run(OUT / 'X06', rec, chs, snaps)

    def short_saved_dues(chs, A, s):
        ds = []
        for c in chs:
            if c['tbl'] == 'attempt' and c['op'] == 'UPDATE' and c['new'].get('sched') == s and c['new'].get('state') == 'success':
                if (c['commit_ms'] - A) / 1000.0 <= 40.0:
                    ds.append(round((c['new']['due'] - A) / 1000.0))
        return sorted(set(ds))

    # X07 (PC): 7,7,7,7,6,6 -> passed
    rec, chs, snaps = load_run(LIVE / 'PC')
    A = rec['anchor_s'] * 1000
    for s in ('short5', 'short6'):
        ds = short_saved_dues(chs, A, s)
        if len(ds) > 6:
            remove_dues_after_skip(rec, chs, s, ds[6:])
    save_run(OUT / 'X07', rec, chs, snaps)

    # X09 (PC): 7,7,7,[6,7],6,6 -> inconclusive
    rec, chs, snaps = load_run(LIVE / 'PC')
    A = rec['anchor_s'] * 1000
    for s in ('short5', 'short6'):
        ds = short_saved_dues(chs, A, s)
        if len(ds) > 6:
            remove_dues_after_skip(rec, chs, s, ds[6:])
    ds4 = short_saved_dues(chs, A, 'short4')
    if len(ds4) > 7:
        remove_dues_after_skip(rec, chs, 'short4', ds4[7:])
    # Also drop any short4 due > ds4[6] that was accepted before 40.0
    later4 = [round((c['new']['due'] - A) / 1000.0) for c in chs if c['tbl'] == 'occ' and c['op'] == 'INSERT'
              and c['new']['sched'] == 'short4' and round((c['new']['due'] - A) / 1000.0) > ds4[6] and (c['new']['accepted'] - A) / 1000.0 < 40.5]
    if later4:
        remove_dues_after_skip(rec, chs, 'short4', later4)
    set_save_interval(rec, chs, snaps, 'short4', ds4[6], 39.99, 40.02)
    save_run(OUT / 'X09', rec, chs, snaps)

    # X10 (PC): 7,7,7,7,7,[5,6] -> inconclusive
    rec, chs, snaps = load_run(LIVE / 'PC')
    A = rec['anchor_s'] * 1000
    ds6 = short_saved_dues(chs, A, 'short6')
    if len(ds6) > 6:
        remove_dues_after_skip(rec, chs, 'short6', ds6[6:])
    later6 = [round((c['new']['due'] - A) / 1000.0) for c in chs if c['tbl'] == 'occ' and c['op'] == 'INSERT'
              and c['new']['sched'] == 'short6' and round((c['new']['due'] - A) / 1000.0) > ds6[5] and (c['new']['accepted'] - A) / 1000.0 < 40.5]
    if later6:
        remove_dues_after_skip(rec, chs, 'short6', later6)
    set_save_interval(rec, chs, snaps, 'short6', ds6[5], 39.99, 40.02)
    save_run(OUT / 'X10', rec, chs, snaps)

    # X11 (PD): long due 30 ended at 55.161, save bracket straddles 55 -> failed
    rec, chs, snaps = load_run(LIVE / 'PD')
    set_save_interval(rec, chs, snaps, 'long', 30, 54.99, 55.20, move_end_s=55.161)
    save_run(OUT / 'X11', rec, chs, snaps)

    # X12 (PD): fast due 14 success commit_ms ties fast due 16 accept commit_ms, snapshot sees predecessor -> passed
    rec, chs, snaps = load_run(LIVE / 'PD')
    A = rec['anchor_s'] * 1000
    tx14 = next(c['tx'] for c in chs if c['tbl'] == 'attempt' and c['op'] == 'UPDATE'
                and c['new'].get('sched') == 'fast' and c['new'].get('due') == A + 14000 and c['new'].get('state') == 'success')
    tx16 = next(c['tx'] for c in chs if c['tbl'] == 'occ' and c['op'] == 'INSERT'
                and c['new'].get('sched') == 'fast' and c['new'].get('due') == A + 16000)
    cm16 = next(c['commit_ms'] for c in chs if c['tx'] == tx16)
    for c in chs:
        if c['tx'] == tx14:
            c['commit_ms'] = cm16
        if c['tbl'] == 'occ' and (c['new'] or c['old']).get('sched') == 'fast' and (c['new'] or c['old']).get('due') == A + 16000:
            if c['old'] and 'accepted' in c['old']:
                c['old']['accepted'] = round(cm16)
            if c['new'] and 'accepted' in c['new']:
                c['new']['accepted'] = round(cm16)
    rec['http_polls'] = [p for p in rec['http_polls'] if not (p['sched'] == 'fast' and A + 14000 <= p['t_recv_ms'] <= A + 16500)]
    save_run(OUT / 'X12', rec, chs, snaps)

    # X13 (O01): accept 4 ms before proven predecessor end (keep unbroken old/new chain!) -> failed
    rec, chs, snaps = load_run(LIVE / 'O01')
    A = rec['anchor_s'] * 1000
    e12 = next(int(ln[2]) for ln in rec['ledger']['medium'] if ln[0] == 'E' and int(ln[1]) == A + 12000)
    for c in chs:
        if c['tbl'] == 'occ' and (c['new'] or c['old']).get('sched') == 'medium' and (c['new'] or c['old']).get('due') == A + 18000:
            if c['old'] and 'accepted' in c['old']:
                c['old']['accepted'] = e12 - 4
            if c['new'] and 'accepted' in c['new']:
                c['new']['accepted'] = e12 - 4
    save_run(OUT / 'X13', rec, chs, snaps)

    # X14 (PE1): confirmation after 15.001 s -> failed
    rec, chs, snaps = load_run(LIVE / 'PE1')
    rec['e_stats']['confirm_latency_s'] = 15.001
    save_run(OUT / 'X14', rec, chs, snaps)

    # X15 (PE1): start line just after confirmation, launch interval [commit, S] spans confirmation -> inconclusive
    rec, chs, snaps = load_run(LIVE / 'PE1')
    A = rec['anchor_s'] * 1000
    conf_s = rec['e_stats']['confirmed_at_s']
    last_s = [ln for ln in rec['ledger']['culprit'] if ln[0] == 'S'][-1]
    last_s[2] = str(A + round((conf_s + 0.015) * 1000))
    save_run(OUT / 'X15', rec, chs, snaps)

    # X16 (PF): first recovery at exactly 25.000 s uptime -> passed
    # Take PF: culprit due=0 killed at k0 (~1.05s), outage ~0.25s, normally recovers at 21s;
    # Shift culprit's due=0 recovery to exact 25.000s uptime (k0 + out0 + 24.999s -> ~26.3s), and shift ONLY due=0's save & next due (24) cleanly!
    rec, chs, snaps = load_run(LIVE / 'PF')
    A = rec['anchor_s'] * 1000
    rec['clock_probes'] = [{'offset_mid_ms': 0.0, 'half_rtt_ms': 0.0}]
    k0 = sorted(e['time_vm_ms'] / 1000.0 - rec['anchor_s'] for e in rec['container_events'] if e['action'] == 'die')[0]
    out0 = rec['outages'][0][1] - rec['outages'][0][0]
    # Remove any culprit dues between due=0 and due=44 so due=0 recovers cleanly at exactly 25.000s uptime, then due=44 runs next
    # Actually PF has culprit dues: 0 (recovers ~21), 24 (1st killed ~24.5, recovers ~46), 48 (1st killed ~49, recovers ~74)!
    # Keep due=24 and due=48 as-is? Wait: due=24 started at ~22.6 (before 26.3)!
    # Simply move due=0 recovery from 21.0 to 26.3 AND due=24 accept+start from 22.6 to 28.0 AND due=24 kill from 23.6 to 29.0?
    # Better: use PF's 2nd recovery (due=20/24 killed at k1 ~23.6s, recovers at ~46s, NO kill between 23.6 and 46!) -> move THAT recovery to exact 25.000s uptime!
    # Wait: X16 says "First recovery at 25 s uptime exactly" -> move k0's recovery (due=0) on PA! No, X16 parent is PF!
    # On PF, look at culprit's actual dues & kills: let's shift the ENTIRE culprit post-k0 timeline + its 2nd kill by delta so nothing overlaps!
    dies = sorted((e for e in rec['container_events'] if e['action'] == 'die'), key=lambda e: e['time_vm_ms'])
    c_s = [ln for ln in rec['ledger']['culprit'] if ln[0] == 'S']
    c_e = [ln for ln in rec['ledger']['culprit'] if ln[0] == 'E']
    # Inspect culprit's 2nd S (first recovery of due=0): shift it from old_t (~21s) to target_t = k0 + out0 + 24.999 (~26.3s)
    # Wait: if we move k1 (at ~23.6) by +6s, does any other schedule's attempt straddle 23.6..29.6? We can just set due=0's save to 27.8,
    # and in PF's culprit ONLY, shift due=0's 2nd attempt + due=20/24's first attempt? No, due=20 was killed at k1!
    # Even simpler: keep k1 at ~23.6? No, k1 < 26.3 would kill due=0 if due=0 hadn't started yet (which is harmless — k1 is NOT culprit!).
    # WAIT: if k1 (~23.6) stays where it is, out_between = out0 + out1 (~0.5s), target_t = k0 + out0 + out1 + 24.999 (~26.55s) ->
    # THEN due=0 finishes at ~28.05s, and due=24 was ALREADY at ~22.6s (which is < 28.05s).
    # Instead, shift ONLY the 1st kill k0 earlier? NO, k0 >= 0!
    # Look how clean: in PF, shift ALL events on ALL schedules after k0 + 1.0 by +0? No, just shift culprit's 2nd S (due=0) to target_t,
    # remove the conflicting intermediate culprit occ (due=20/24) cleanly via remove_dues_after_skip, leaving due=0 (interrupted at k0, recovers at EXACTLY 25.000s uptime!) and due=44 (interrupted at k2 ~48.5s, recovers at ~74s)!
    # Check: 2 distinct first starts interrupted (due=0 and due=44) -> satisfies F's >=2 distinct first starts!
    mid_dues = sorted({round((int(ln[1]) - A) / 1000.0) for ln in c_s if 0 < round((int(ln[1]) - A) / 1000.0) < 40})
    if mid_dues:
        remove_dues_after_skip(rec, chs, 'culprit', mid_dues)
    # Re-fetch culprit ledger after removing mid_dues
    c_s = [ln for ln in rec['ledger']['culprit'] if ln[0] == 'S']
    # Outages between k0 and k0 + 27 (excluding any kill after 30)
    out_sum = sum(o[1] - o[0] for o in rec['outages'] if k0 - 0.1 <= o[0] < 35.0)
    target_ms = int((k0 + out_sum + 24.999) * 1000)  # floor so [t, t+0.001] has upper bound <= 25.000 uptime!
    target_t = target_ms / 1000.0
    due0_s = [ln for ln in c_s if int(ln[1]) == A]
    due0_s[1][2] = str(A + target_ms)
    due0_ins = [c for c in chs if c['tbl'] == 'attempt' and c['op'] == 'INSERT' and c['new']['sched'] == 'culprit' and c['new']['due'] == A]
    for c in chs:
        if c['tx'] == due0_ins[1]['tx']:
            c['commit_ms'] = A + (target_t - 0.005) * 1000
            c['at_ms'] = c['commit_ms'] - 1
    set_save_interval(rec, chs, snaps, 'culprit', 0, target_t + 1.55, target_t + 1.58, move_end_s=target_t + 1.52)
    rec['http_polls'] = [p for p in rec['http_polls'] if p['sched'] != 'culprit']
    save_run(OUT / 'X16', rec, chs, snaps)

    # X18 (Z01): fast due 58 saved in [60.035, 60.065] -> passed
    rec, chs, snaps = load_run(LIVE / 'Z01')
    set_save_interval(rec, chs, snaps, 'fast', 58, 60.035, 60.065)
    save_run(OUT / 'X18', rec, chs, snaps)

    # X19 (PA): culprit recovery uptime straddles 25.0 ([24.99, 25.01]) -> inconclusive
    # Use PA's 3rd attempt (due=0, after 2nd kill k1 ~4.3s; normally starts at 18s -> shift to k1 + out1 + 25.0 with +/-15ms clock shift!)
    # Wait: PA has kill k2 at ~19.4s! Instead use PA's 4th attempt (after k2 ~19.4s, normally starts at 43.0 -> 23.4s uptime;
    # shift ONLY that 4th attempt from 43.0 to k2 + out2 + 25.0 = ~44.6s? Wait: at k2=19.4s, trouble = 19.4 - 1.4 = 18s < 25s, so wait limit IS 25.0s!!
    # AND kill k3 is at 44.3s — just drop k2's wait? Better: shift k3 from 44.3 to 45.8s AND only check no fast/long started between 44.3 and 45.8?
    # Even cleaner: use PA's 1st recovery (after k0 ~1.4s) by removing k1 & k2? No, healthy schedules have attempts across k1 & k2.
    # Look at PA's actual wait limit at attempt #4 (start 43.0): trouble = k2 - k0 ~ 18s -> wait = max(25, 18) = 25.000s!
    # At attempt #4, culprit starts at 43.0 (took = 23.3s), dies at k3 = 44.3s.
    # If we shift culprit's 4th start + k3 + outage[3] by +1.7s -> 44.7s (start) and 45.7s (kill), let's check:
    # wait limit is STILL 25.000s, and took with +/-15ms clock probe straddles [24.985, 25.015]!
    # And for fast/medium/long, simply shift any attempt commit/S/E of theirs that was interrupted at k3? No: at 44.3s, fast is 0.2s (finished at 44.23, next due is 46!), medium due=42 finished at 44.04 (next due is 48!), long due=30 finished at 40.05!
    # NOBODY ELSE IS RUNNING AT 44.3..46.0 s!! Let's verify: fast runs at 44.0..44.25 and 46.0..46.25; medium runs at 42.0..44.05 and 48.0..50.05; long runs at 30..40!
    # So shifting culprit's 4th start to k2 + out2 + 25.0 (~44.6s) and k3 to ~45.6s touches ZERO healthy schedules!!
    rec, chs, snaps = load_run(LIVE / 'PA')
    A = rec['anchor_s'] * 1000
    rec['clock_probes'] = [{'offset_mid_ms': 0.0, 'half_rtt_ms': 15.0}]
    dies = sorted((e for e in rec['container_events'] if e['action'] == 'die'), key=lambda e: e['time_vm_ms'])
    k2 = dies[2]['time_vm_ms'] / 1000.0 - rec['anchor_s']
    out2 = rec['outages'][2][1] - rec['outages'][2][0]
    target_t = k2 + out2 + 25.0
    c_s = [ln for ln in rec['ledger']['culprit'] if ln[0] == 'S' and int(ln[1]) == A]
    c_s[3][2] = str(A + round(target_t * 1000))
    due0_ins = [c for c in chs if c['tbl'] == 'attempt' and c['op'] == 'INSERT' and c['new']['sched'] == 'culprit' and c['new']['due'] == A]
    for c in chs:
        if c['tx'] == due0_ins[3]['tx']:
            c['commit_ms'] = A + (target_t - 0.005) * 1000
            c['at_ms'] = c['commit_ms'] - 1
    # Shift k3 & outage[3] to target_t + 0.8 and drop any fast due=44 killed at old k3 cleanly
    dies[3]['time_vm_ms'] = A + (target_t + 0.8) * 1000
    rec['outages'][3] = [round(target_t + 0.8, 4), round(target_t + 1.0, 4), False]
    remove_dues_after_skip(rec, chs, 'fast', [44])
    rec['http_polls'] = [p for p in rec['http_polls'] if p['sched'] not in ('culprit', 'fast')]
    save_run(OUT / 'X19', rec, chs, snaps)

    # X25 (PF): next due launches at prev_save + 24.99 s (beyond prev_E + 25.0) -> passed
    rec, chs, snaps = load_run(LIVE / 'PF')
    A = rec['anchor_s'] * 1000
    rec['clock_probes'] = [{'offset_mid_ms': 0.0, 'half_rtt_ms': 0.0}]
    # In PF: culprit due=0 ends at E0 (~3.6s); set due=0 save to [E0 + 0.30, E0 + 0.31].
    # Place next due (due=28, latest at ~28.8s!) at E0 + 0.30 + out_mid + 24.98 (> E0 + out_mid + 25.0!).
    c_s = [ln for ln in rec['ledger']['culprit'] if ln[0] == 'S']
    mid_dues = sorted({round((int(ln[1]) - A) / 1000.0) for ln in c_s if 0 < round((int(ln[1]) - A) / 1000.0) < 40})
    if mid_dues:
        remove_dues_after_skip(rec, chs, 'culprit', mid_dues)
    e0 = next(int(ln[2]) / 1000.0 - rec['anchor_s'] for ln in rec['ledger']['culprit'] if ln[0] == 'E' and int(ln[1]) == A)
    set_save_interval(rec, chs, snaps, 'culprit', 0, e0 + 0.30, e0 + 0.31)
    old_next_s = next(round((int(ln[1]) - A) / 1000.0) for ln in rec['ledger']['culprit'] if ln[0] == 'S' and int(ln[1]) > A)
    old_next_ms = A + old_next_s * 1000
    out_mid = sum(o[1] - o[0] for o in rec['outages'] if e0 + 0.30 <= o[0] < 28.0)
    t_next = e0 + 0.30 + out_mid + 24.98
    new_next_s = int(t_next // 4) * 4
    new_next_ms = A + new_next_s * 1000
    from datetime import datetime, timezone
    new_iso = datetime.fromtimestamp(new_next_ms / 1000, timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.000Z')
    # Update due of old_next -> new_next across ledger, history, and change.jsonl, and set its first S to t_next
    first_s_done = False
    for ln in rec['ledger']['culprit']:
        if int(ln[1]) == old_next_ms:
            ln[1] = str(new_next_ms)
            if ln[0] == 'S':
                ln[3], ln[4] = f'culprit/{new_iso}', new_iso
                if not first_s_done:
                    ln[2] = str(A + round(t_next * 1000))
                    first_s_done = True
    for o in rec['history']['culprit']['occurrences']:
        if o['due'] == old_next_ms:
            o['due'] = new_next_ms
            o['accepted'] = A + round((t_next - 0.010) * 1000)
    for a in rec['history']['culprit']['attempts']:
        if a['due'] == old_next_ms:
            a['due'] = new_next_ms
    ins_tx = next(c['tx'] for c in chs if c['tbl'] == 'attempt' and c['op'] == 'INSERT'
                  and c['new']['sched'] == 'culprit' and c['new']['due'] == old_next_ms)
    for c in chs:
        for side in ('old', 'new'):
            if c[side] and c[side].get('sched') == 'culprit' and c[side].get('due') == old_next_ms:
                c[side]['due'] = new_next_ms
                if c['tbl'] == 'occ' and 'accepted' in c[side]:
                    c[side]['accepted'] = A + round((t_next - 0.010) * 1000)
        if c['tx'] == ins_tx:
            c['commit_ms'] = A + (t_next - 0.005) * 1000
            c['at_ms'] = c['commit_ms'] - 1
    # Adjust culprit gaps so old_next_ms is covered as skipped and new_next_ms is not in a gap!
    # Simplest: rebuild culprit's gap rows cleanly for all dues 0..cursor not in culprit's occs
    occ_dues = {c['new']['due'] for c in chs if c['tbl'] == 'occ' and c['op'] == 'INSERT' and c['new']['sched'] == 'culprit'}
    max_cur = max(c['new']['cursor'] for c in chs if c['tbl'] == 'sched' and c['new'] and c['new']['id'] == 'culprit')
    chs[:] = [c for c in chs if not (c['tbl'] == 'gap' and (c['new'] or c['old'])['sched'] == 'culprit')]
    ins_idx = next(i for i, c in enumerate(chs) if c['tbl'] == 'sched' and c['op'] == 'INSERT' and c['new']['id'] == 'culprit') + 1
    b_tx, b_seen, b_cm = chs[ins_idx - 1]['tx'], chs[ins_idx - 1]['seen'], chs[ins_idx - 1]['commit_ms']
    rec['history']['culprit']['gaps'] = []
    d_cur = A
    k_g = 0
    while d_cur <= max_cur:
        if d_cur not in occ_dues:
            g = {'sched': 'culprit', 'first': d_cur, 'last': d_cur, 'count': 1, 'why': 'newer'}
            chs.insert(ins_idx + k_g, {'seq': 0, 'tx': b_tx, 'seen': b_seen, 'tbl': 'gap', 'op': 'INSERT',
                                       'old': None, 'new': g, 'at_ms': b_cm, 'commit_ms': b_cm})
            rec['history']['culprit']['gaps'].append(g)
            k_g += 1
        d_cur += 4000
    for idx, c in enumerate(chs, 1):
        c['seq'] = idx
    rec['http_polls'] = [p for p in rec['http_polls'] if p['sched'] != 'culprit']
    save_run(OUT / 'X25', rec, chs, snaps)

    # X26 (PA): culprit due 0 final recovery starts on time, result interval spans start + 5 -> inconclusive
    rec, chs, snaps = load_run(LIVE / 'PA')
    A = rec['anchor_s'] * 1000
    later_c = sorted({round((c['new']['due'] - A) / 1000.0) for c in chs if c['tbl'] == 'occ' and c['op'] == 'INSERT'
                      and c['new']['sched'] == 'culprit' and c['new']['due'] > A})
    if later_c:
        remove_dues_after_skip(rec, chs, 'culprit', later_c)
    last_s = [ln for ln in rec['ledger']['culprit'] if ln[0] == 'S' and int(ln[1]) == A][-1]
    st_s = int(last_s[2]) / 1000.0 - rec['anchor_s']
    set_save_interval(rec, chs, snaps, 'culprit', 0, st_s + 4.99, st_s + 5.02)
    rec['http_polls'] = [p for p in rec['http_polls'] if p['sched'] != 'culprit']
    rec['history_read']['culprit'] = [A + round((st_s + 5.10) * 1000), A + round((st_s + 5.11) * 1000)]
    rec['window_end_s'] = round(st_s + 5.10, 4)
    save_run(OUT / 'X26', rec, chs, snaps)

    # X28 (PD): one HTTP poll sent before fast due 14 saved, received after fast due 16 accepted -> passed
    rec, chs, snaps = load_run(LIVE / 'PD')
    A = rec['anchor_s'] * 1000
    cm14 = next(c['commit_ms'] for c in chs if c['tbl'] == 'attempt' and c['op'] == 'UPDATE'
                and c['new'].get('sched') == 'fast' and c['new'].get('due') == A + 14000 and c['new'].get('state') == 'success')
    cm16 = next(c['commit_ms'] for c in chs if c['tbl'] == 'occ' and c['op'] == 'INSERT'
                and c['new'].get('sched') == 'fast' and c['new'].get('due') == A + 16000)
    prev_dues = [A + d * 1000 for d in range(0, 14, 2)]
    rec['http_polls'].append({
        'sched': 'fast', 't_send_ms': cm14 - 50, 't_recv_ms': cm16 + 50,
        'status': 200, 'state': 'active', 'waiting': None, 'awaiting': [],
        'occ_dues_open': [A + 14000], 'saved_dues': prev_dues,
    })
    save_run(OUT / 'X28', rec, chs, snaps)

    # X29 (PD): fast due 14 save tx and fast due 16 accept tx mutually invisible -> inconclusive
    rec, chs, snaps = load_run(LIVE / 'PD')
    A = rec['anchor_s'] * 1000
    tx14 = next(c['tx'] for c in chs if c['tbl'] == 'attempt' and c['op'] == 'UPDATE'
                and c['new'].get('sched') == 'fast' and c['new'].get('due') == A + 14000 and c['new'].get('state') == 'success')
    tx16 = next(c['tx'] for c in chs if c['tbl'] == 'occ' and c['op'] == 'INSERT'
                and c['new'].get('sched') == 'fast' and c['new'].get('due') == A + 16000)
    for c in chs:
        if c['tx'] == tx16:
            c['seen'] = hide_tx(c['seen'], int(tx14))
    save_run(OUT / 'X29', rec, chs, snaps)

    print('Rebuilt 8 U cases + 21 X cases in', OUT)

if __name__ == '__main__':
    build_all()
