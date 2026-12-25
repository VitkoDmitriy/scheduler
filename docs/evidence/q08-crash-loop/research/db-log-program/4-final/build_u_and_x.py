#!/usr/bin/env python3
"""
Build the 8 harness controls (U01-U08) and 21 exact boundary traces (X01-X29)
from method-v5 live parent runs in q08-check-3/live/, preserving full temporal
coherence (including X16, X19, X25, X26 per Finding 14) and valid SHA-256 /
final_tables / snapshots / vm_clock_samples / ledger / HTTP consistency.
Usage: python3 build_u_and_x.py
"""
import hashlib, json, shutil
from datetime import datetime, timezone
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

def extend_vm_clock(rec, until_ms):
    samps = rec.get('vm_clock_samples') or []
    if not samps:
        return
    last_w, last_m0, last_m1 = samps[-1]
    while last_w < until_ms:
        last_w += 250.0
        last_m0 += 250.0
        last_m1 += 250.0
        samps.append([last_w, last_m0, last_m1])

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

def rebuild_gaps(rec, chs, sched):
    A = rec['anchor_s'] * 1000
    p_ms = rec['history'][sched]['period']
    occ_dues = {c['new']['due'] for c in chs if c['tbl'] == 'occ' and c['op'] == 'INSERT' and c['new']['sched'] == sched}
    max_cur = max(c['new']['cursor'] for c in chs if c['tbl'] == 'sched' and c['new'] and c['new']['id'] == sched)
    chs[:] = [c for c in chs if not (c['tbl'] == 'gap' and (c['new'] or c['old'])['sched'] == sched)]
    ins_idx = next(i for i, c in enumerate(chs) if c['tbl'] == 'sched' and c['op'] == 'INSERT' and c['new']['id'] == sched) + 1
    b_tx, b_seen, b_cm = chs[ins_idx - 1]['tx'], chs[ins_idx - 1]['seen'], chs[ins_idx - 1]['commit_ms']
    rec['history'][sched]['gaps'] = []
    d_cur, k_g = A, 0
    while d_cur <= max_cur:
        if d_cur not in occ_dues:
            g = {'sched': sched, 'first': d_cur, 'last': d_cur, 'count': 1, 'why': 'newer'}
            chs.insert(ins_idx + k_g, {'seq': 0, 'tx': b_tx, 'seen': b_seen, 'tbl': 'gap', 'op': 'INSERT',
                                       'old': None, 'new': g, 'at_ms': b_cm, 'commit_ms': b_cm})
            rec['history'][sched]['gaps'].append(g)
            k_g += 1
        d_cur += p_ms
    for idx, c in enumerate(chs, 1):
        c['seq'] = idx

def set_save_interval(rec, chs, snaps, sched, due_s, lo_s, hi_s, move_end_s=None):
    A = rec['anchor_s'] * 1000
    due_ms = A + round(due_s * 1000)
    tx_id = next(c['tx'] for c in chs if c['tbl'] == 'attempt' and c['op'] == 'UPDATE'
                 and c['new'].get('sched') == sched and c['new'].get('due') == due_ms and c['new'].get('state') == 'success')
    tx_i = int(tx_id)
    lo_ms, hi_ms = A + lo_s * 1000.0, A + hi_s * 1000.0
    end_ms = A + round(move_end_s * 1000) if move_end_s is not None else None
    new_ran = None
    if end_ms is not None:
        s_lines = [ln for ln in rec['ledger'][sched] if ln[0] == 'S' and int(ln[1]) == due_ms]
        if s_lines:
            new_ran = max(0, end_ms - int(s_lines[-1][2]))
        for ln in rec['ledger'][sched]:
            if ln[0] == 'E' and int(ln[1]) == due_ms:
                ln[2] = str(end_ms)
    for c in chs:
        if c['tx'] == tx_id:
            c['commit_ms'] = lo_ms
            c['at_ms'] = lo_ms - 1.0
            if end_ms is not None and c['tbl'] == 'attempt' and c['new'] and c['new'].get('ended') is not None:
                c['new']['ended'] = end_ms
                if new_ran is not None:
                    c['new']['ran'] = new_ran
    if end_ms is not None:
        for a in rec['history'][sched]['attempts']:
            if a['due'] == due_ms and a['state'] == 'success':
                a['ended'] = end_ms
                if new_ran is not None:
                    a['ran'] = new_ran
    for p in rec['http_polls']:
        if p['sched'] == sched:
            if p['t_recv_ms'] < lo_ms and due_ms in p['saved_dues']:
                p['saved_dues'] = [d for d in p['saved_dues'] if d != due_ms]
                if p.get('saved_attempts') is not None:
                    p['saved_attempts'] = [x for x in p['saved_attempts'] if x[1] != due_ms]
            elif p['t_send_ms'] > hi_ms and due_ms not in p['saved_dues']:
                p['saved_dues'] = sorted(p['saved_dues'] + [due_ms])
                if p.get('saved_attempts') is not None:
                    ha = next((a for a in rec['history'][sched]['attempts'] if a['due'] == due_ms and a['state'] == 'success'), None)
                    if ha:
                        p['saved_attempts'].append([ha['attempt'], ha['due'], ha['state'], ha['code'], ha['ended']])
            elif end_ms is not None and p.get('saved_attempts') is not None:
                for x in p['saved_attempts']:
                    if x[1] == due_ms and x[2] == 'success':
                        x[4] = end_ms
    snaps.sort(key=lambda x: x['at_vm_ms'])
    for s in snaps:
        s['snap'] = hide_tx(s['snap'], tx_i) if s['at_vm_ms'] < lo_ms else show_tx(s['snap'], tx_i)
    before_lo = [s for s in snaps if s['at_vm_ms'] < lo_ms]
    base_lo = before_lo[-1] if before_lo else snaps[0]
    before_hi = [s for s in snaps if s['at_vm_ms'] < hi_ms]
    base_hi = before_hi[-1] if before_hi else base_lo
    in_win = [s for s in snaps if lo_ms <= s['at_vm_ms'] < hi_ms]
    target = max([parse_lsn(base_lo['written'])] + [parse_lsn(s['written']) for s in in_win]) + 16
    lo_snap = {'snap': show_tx(base_lo['snap'], tx_i), 'written': fmt_lsn(target),
               'disk': fmt_lsn(min(parse_lsn(base_lo['disk']), target - 1)), 'at_vm_ms': lo_ms + 0.2}
    hi_snap = {'snap': show_tx(base_hi['snap'], tx_i), 'written': fmt_lsn(max(parse_lsn(base_hi['written']), target)),
               'disk': fmt_lsn(max(parse_lsn(base_hi['disk']), target)), 'at_vm_ms': hi_ms}
    for s in snaps:
        if lo_ms <= s['at_vm_ms'] < hi_ms and parse_lsn(s['disk']) >= target:
            s['disk'] = fmt_lsn(target - 1)
        elif s['at_vm_ms'] >= hi_ms:
            if parse_lsn(s['written']) < target:
                s['written'] = fmt_lsn(target)
            if parse_lsn(s['disk']) < target:
                s['disk'] = fmt_lsn(target)
    snaps.extend([lo_snap, hi_snap])
    snaps.sort(key=lambda x: x['at_vm_ms'])
    extend_vm_clock(rec, max(lo_ms, hi_ms) + 500.0)

def remove_dues_after_skip(rec, chs, sched, drop_dues_s):
    A = rec['anchor_s'] * 1000
    drop_ms = {A + round(d * 1000) for d in drop_dues_s}
    chs[:] = [c for c in chs if not ((c['new'] or c['old']).get('sched') == sched and (c['new'] or c['old']).get('due') in drop_ms)]
    rebuild_gaps(rec, chs, sched)
    rec['ledger'][sched] = [ln for ln in rec['ledger'][sched] if int(ln[1]) not in drop_ms]
    rec['history'][sched]['occurrences'] = [o for o in rec['history'][sched]['occurrences'] if o['due'] not in drop_ms]
    rec['history'][sched]['attempts'] = [a for a in rec['history'][sched]['attempts'] if a['due'] not in drop_ms]
    for p in rec['http_polls']:
        if p['sched'] == sched:
            p['saved_dues'] = [d for d in p['saved_dues'] if d not in drop_ms]
            if p.get('saved_attempts') is not None:
                p['saved_attempts'] = [x for x in p['saved_attempts'] if x[1] not in drop_ms]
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
    rec['http_polls'] = [p for p in rec['http_polls'] if p['t_recv_ms'] <= cut_ms - 500.0]
    rec['container_events'] = [e for e in rec['container_events'] if e['time_vm_ms'] <= cut_ms]
    rec['outages'] = [o for o in rec['outages'] if o.get('kind') != 'final']
    for s in rec['ledger']:
        rec['ledger'][s] = [ln for ln in rec['ledger'][s] if int(ln[2]) <= cut_ms]
    t60 = rebuild_tables(chs_60)
    for s in rec['history']:
        last_p = [p for p in rec['http_polls'] if p['sched'] == s][-1]
        rec['history'][s]['occurrences'] = [o for o in t60['occ'] if o['sched'] == s]
        rec['history'][s]['attempts'] = [dict(a, attempt=a['id']) for a in t60['attempt'] if a['sched'] == s]
        rec['history'][s]['gaps'] = [g for g in t60['gap'] if g['sched'] == s]
        rec['history'][s]['waiting'] = last_p['waiting']
        opens_s = [o['due'] for o in rec['history'][s]['occurrences'] if o['state'] == 'open']
        p_s = rec['history'][s]['period']
        rec['history'][s]['awaiting'] = (
            list(range(opens_s[0] + p_s, int(cut_ms + 210) + 1, p_s)) if opens_s else [])
        rec['history_read'][s] = [cut_ms + 200.0, cut_ms + 210.0]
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
    rec, chs, snaps = load_run(LIVE / 'PA')
    set_save_interval(rec, chs, snaps, 'fast', 58, 59.99, 60.04)
    save_run(OUT / 'X01', rec, chs, snaps)

    rec, chs, snaps = load_run(LIVE / 'PA')
    remove_dues_after_skip(rec, chs, 'fast', [2, 4, 6, 8, 10, 14, 16, 18, 20, 22])
    set_save_interval(rec, chs, snaps, 'fast', 38, 39.98, 40.03)
    save_run(OUT / 'X02', rec, chs, snaps)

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

    rec, chs, snaps = load_run(LIVE / 'PA')
    remove_dues_after_skip(rec, chs, 'fast', [42, 48, 54])
    set_save_interval(rec, chs, snaps, 'fast', 58, 59.99, 60.01)
    save_run(OUT / 'X05', rec, chs, snaps)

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

    rec, chs, snaps = load_run(LIVE / 'PC')
    A = rec['anchor_s'] * 1000
    for s in ('short5', 'short6'):
        ds = short_saved_dues(chs, A, s)
        if len(ds) > 6:
            remove_dues_after_skip(rec, chs, s, ds[6:])
    save_run(OUT / 'X07', rec, chs, snaps)

    rec, chs, snaps = load_run(LIVE / 'PC')
    A = rec['anchor_s'] * 1000
    for s in ('short5', 'short6'):
        ds = short_saved_dues(chs, A, s)
        if len(ds) > 6:
            remove_dues_after_skip(rec, chs, s, ds[6:])
    ds4 = short_saved_dues(chs, A, 'short4')
    if len(ds4) > 7:
        remove_dues_after_skip(rec, chs, 'short4', ds4[7:])
    later4 = [round((c['new']['due'] - A) / 1000.0) for c in chs if c['tbl'] == 'occ' and c['op'] == 'INSERT'
              and c['new']['sched'] == 'short4' and round((c['new']['due'] - A) / 1000.0) > ds4[6] and (c['new']['accepted'] - A) / 1000.0 < 40.5]
    if later4:
        remove_dues_after_skip(rec, chs, 'short4', later4)
    set_save_interval(rec, chs, snaps, 'short4', ds4[6], 39.99, 40.02)
    save_run(OUT / 'X09', rec, chs, snaps)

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

    rec, chs, snaps = load_run(LIVE / 'PD')
    set_save_interval(rec, chs, snaps, 'long', 30, 54.99, 55.20, move_end_s=55.161)
    save_run(OUT / 'X11', rec, chs, snaps)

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

    rec, chs, snaps = load_run(LIVE / 'PE1')
    rec['e_stats']['confirm_latency_s'] = 15.001
    save_run(OUT / 'X14', rec, chs, snaps)

    rec, chs, snaps = load_run(LIVE / 'PE1')
    A = rec['anchor_s'] * 1000
    conf_s = rec['e_stats']['confirmed_at_s']
    last_s = [ln for ln in rec['ledger']['culprit'] if ln[0] == 'S'][-1]
    last_s[2] = str(A + round((conf_s + 0.015) * 1000))
    save_run(OUT / 'X15', rec, chs, snaps)

    # --- X16 (PF, COHERENT REBUILD — Finding 14): recovery of due=4 at exact 25.000 s uptime -> passed ---
    # Move due=4 recovery (21.024 -> out1_up + 24.999 ~ 30.52), and move due=20 + kill k2 (where NO healthy
    # schedule ran!) to due=40 at 40.5 / k2=41.5 (where NO healthy schedule runs!), keeping all 4 kills coherent.
    rec, chs, snaps = load_run(LIVE / 'PF')
    A = rec['anchor_s'] * 1000
    rec['clock_probes'] = [{'offset_mid_ms': 0.0, 'half_rtt_ms': 0.0}]
    dies = sorted((e for e in rec['container_events'] if e['action'] == 'die'), key=lambda e: e['time_vm_ms'])
    out1 = rec['outages'][1]
    t_rec4_ms = int((out1['up_host_s'] + 24.999) * 1000)
    t_rec4 = t_rec4_ms / 1000.0
    due4_ms = A + 4000
    due4_s = [ln for ln in rec['ledger']['culprit'] if ln[0] == 'S' and int(ln[1]) == due4_ms]
    due4_s[1][2] = str(A + t_rec4_ms)
    due4_ins = [c for c in chs if c['tbl'] == 'attempt' and c['op'] == 'INSERT' and c['new']['sched'] == 'culprit' and c['new']['due'] == due4_ms]
    for c in chs:
        if c['tx'] == due4_ins[1]['tx']:
            c['commit_ms'] = A + (t_rec4 - 0.005) * 1000.0
            c['at_ms'] = c['commit_ms'] - 1.0
    set_save_interval(rec, chs, snaps, 'culprit', 4, t_rec4 + 1.53, t_rec4 + 1.56, move_end_s=t_rec4 + 1.505)
    # Move due=20 -> due=40 (first S at 40.5, killed at k2=41.5, int_commit at 41.8, recovers at 46.049)
    old20_ms, new40_ms = A + 20000, A + 40000
    iso40 = datetime.fromtimestamp(new40_ms / 1000, timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.000Z')
    s20_done = False
    for ln in rec['ledger']['culprit']:
        if int(ln[1]) == old20_ms:
            ln[1] = str(new40_ms)
            if ln[0] == 'S':
                ln[3], ln[4] = f'culprit/{iso40}', iso40
                if not s20_done:
                    ln[2] = str(A + 40500)
                    s20_done = True
    for o in rec['history']['culprit']['occurrences']:
        if o['due'] == old20_ms:
            o['due'], o['accepted'] = new40_ms, A + 40490
    for a in rec['history']['culprit']['attempts']:
        if a['due'] == old20_ms:
            a['due'] = new40_ms
    ins20 = [c for c in chs if c['tbl'] == 'attempt' and c['op'] == 'INSERT' and c['new']['sched'] == 'culprit' and c['new']['due'] == old20_ms]
    int20 = [c for c in chs if c['tbl'] == 'attempt' and c['op'] == 'UPDATE' and c['new']['sched'] == 'culprit' and c['new']['due'] == old20_ms and c['new']['state'] == 'interrupted']
    for c in chs:
        for side in ('old', 'new'):
            if c[side] and c[side].get('sched') == 'culprit' and c[side].get('due') == old20_ms:
                c[side]['due'] = new40_ms
                if c['tbl'] == 'occ' and 'accepted' in c[side]:
                    c[side]['accepted'] = A + 40490
        if ins20 and c['tx'] == ins20[0]['tx']:
            c['commit_ms'] = A + 40495.0
            c['at_ms'] = A + 40494.0
        if int20 and c['tx'] == int20[0]['tx']:
            c['commit_ms'] = A + 41800.0
            c['at_ms'] = A + 41799.0
    # Shift k2 consistently across dies[2], outages[2], kills[2]
    dies[2]['time_vm_ms'] = A + 41500.0
    rec['outages'][2].update(die_vm_s=41.5, kill_req_host_s=41.49, kill_ret_host_s=41.505, up_host_s=41.7, late=False)
    rec['kills'][2].update(t_s=41.505, trigger='culprit', running={'culprit': 40})
    rebuild_gaps(rec, chs, 'culprit')
    rec['http_polls'] = [p for p in rec['http_polls'] if p['sched'] != 'culprit']
    save_run(OUT / 'X16', rec, chs, snaps)

    # X18 (Z01): fast due 58 saved in [60.035, 60.065] -> passed
    rec, chs, snaps = load_run(LIVE / 'Z01')
    set_save_interval(rec, chs, snaps, 'fast', 58, 60.035, 60.065)
    save_run(OUT / 'X18', rec, chs, snaps)

    # --- X19 (PA, COHERENT REBUILD — Finding 14): culprit recovery straddles 25.0 ([24.985, 25.015]) -> inconclusive ---
    rec, chs, snaps = load_run(LIVE / 'PA')
    A = rec['anchor_s'] * 1000
    rec['clock_probes'] = [{'offset_mid_ms': 0.0, 'half_rtt_ms': 15.0}]
    dies = sorted((e for e in rec['container_events'] if e['action'] == 'die'), key=lambda e: e['time_vm_ms'])
    out2 = rec['outages'][2]
    target_t = out2['up_host_s'] + 25.0
    c_s = [ln for ln in rec['ledger']['culprit'] if ln[0] == 'S' and int(ln[1]) == A]
    c_s[3][2] = str(A + round(target_t * 1000))
    due0_ins = [c for c in chs if c['tbl'] == 'attempt' and c['op'] == 'INSERT' and c['new']['sched'] == 'culprit' and c['new']['due'] == A]
    due0_int = [c for c in chs if c['tbl'] == 'attempt' and c['op'] == 'UPDATE' and c['new']['sched'] == 'culprit' and c['new']['due'] == A and c['new']['state'] == 'interrupted']
    k3_new = target_t + 0.8
    for c in chs:
        if c['tx'] == due0_ins[3]['tx']:
            c['commit_ms'] = A + (target_t - 0.005) * 1000.0
            c['at_ms'] = c['commit_ms'] - 1.0
        if len(due0_int) > 3 and c['tx'] == due0_int[3]['tx']:
            c['commit_ms'] = A + (k3_new + 0.25) * 1000.0
            c['at_ms'] = c['commit_ms'] - 1.0
    # Shift k3 consistently across dies[3], outages[3], kills[3], and drop fast due=44 cleanly
    dies[3]['time_vm_ms'] = A + k3_new * 1000.0
    rec['outages'][3].update(die_vm_s=k3_new, kill_req_host_s=k3_new - 0.01, kill_ret_host_s=k3_new + 0.005,
                             up_host_s=k3_new + 0.2, late=False)
    rec['kills'][3].update(t_s=k3_new + 0.005, trigger='culprit', running={'culprit': 0})
    remove_dues_after_skip(rec, chs, 'fast', [44])
    rec['http_polls'] = [p for p in rec['http_polls'] if p['sched'] not in ('culprit', 'fast')]
    save_run(OUT / 'X19', rec, chs, snaps)

    # --- X25 (PF, COHERENT REBUILD — Finding 14): next due launches at prev_save + 24.98 (> prev_E + 25.0) -> passed ---
    # Keep due=0 and due=4 (ends at E4 ~ 22.53 > orig_due 8.0!), remove due=20 AND its kill k2 (zero healthy
    # schedules ran at k2!), set due=4 save to [E4+0.30, E4+0.31], launch due=44 at save_lo + 24.98 (~47.81,
    # strictly > E4 + 25.0 = 47.53 and <= save + 25.0 = 47.83!), still killed at k3=48.85 and recovers at 74.03!
    rec, chs, snaps = load_run(LIVE / 'PF')
    A = rec['anchor_s'] * 1000
    rec['clock_probes'] = [{'offset_mid_ms': 0.0, 'half_rtt_ms': 0.0}]
    remove_dues_after_skip(rec, chs, 'culprit', [20])
    # Remove k2 (die event, outage, kill record) cleanly — zero healthy schedules ran at k2!
    dies = sorted((e for e in rec['container_events'] if e['action'] == 'die'), key=lambda e: e['time_vm_ms'])
    k2_ms = dies[2]['time_vm_ms']
    rec['container_events'] = [e for e in rec['container_events'] if not (e['action'] == 'die' and e['time_vm_ms'] == k2_ms)]
    del rec['outages'][2]
    del rec['kills'][2]
    due4_ms, due44_ms = A + 4000, A + 44000
    e4 = next(int(ln[2]) / 1000.0 - rec['anchor_s'] for ln in rec['ledger']['culprit'] if ln[0] == 'E' and int(ln[1]) == due4_ms)
    sv4_lo = e4 + 0.30
    set_save_interval(rec, chs, snaps, 'culprit', 4, sv4_lo, sv4_lo + 0.01)
    t_next = sv4_lo + 24.98  # > e4 + 25.0 and <= sv4_lo + 25.0 (no outage between sv4_lo and t_next!)
    due44_s = [ln for ln in rec['ledger']['culprit'] if ln[0] == 'S' and int(ln[1]) == due44_ms]
    due44_s[0][2] = str(A + round(t_next * 1000))
    for o in rec['history']['culprit']['occurrences']:
        if o['due'] == due44_ms:
            o['accepted'] = A + round((t_next - 0.010) * 1000)
    ins44 = next(c['tx'] for c in chs if c['tbl'] == 'attempt' and c['op'] == 'INSERT'
                 and c['new']['sched'] == 'culprit' and c['new']['due'] == due44_ms)
    for c in chs:
        for side in ('old', 'new'):
            if c[side] and c[side].get('sched') == 'culprit' and c[side].get('due') == due44_ms and c['tbl'] == 'occ' and 'accepted' in c[side]:
                c[side]['accepted'] = A + round((t_next - 0.010) * 1000)
        if c['tx'] == ins44:
            c['commit_ms'] = A + (t_next - 0.005) * 1000.0
            c['at_ms'] = c['commit_ms'] - 1.0
    rec['http_polls'] = [p for p in rec['http_polls'] if p['sched'] != 'culprit']
    save_run(OUT / 'X25', rec, chs, snaps)

    # --- X26 (PA, COHERENT REBUILD — Finding 14): final recovery save spans start + 5 -> inconclusive ---
    # Drop post-82.5 healthy dues (which were interrupted by old 84.52 final kill) and shift final kill AFTER 85.02!
    rec, chs, snaps = load_run(LIVE / 'PA')
    A = rec['anchor_s'] * 1000
    for s_id in list(rec['history']):
        cut_d = 0 if s_id == 'culprit' else 80
        later_d = sorted({round((c['new']['due'] - A) / 1000.0) for c in chs if c['tbl'] == 'occ' and c['op'] == 'INSERT'
                          and c['new']['sched'] == s_id and round((c['new']['due'] - A) / 1000.0) > cut_d})
        if later_d:
            remove_dues_after_skip(rec, chs, s_id, later_d)
    last_s = [ln for ln in rec['ledger']['culprit'] if ln[0] == 'S' and int(ln[1]) == A][-1]
    st_s = int(last_s[2]) / 1000.0 - rec['anchor_s']
    set_save_interval(rec, chs, snaps, 'culprit', 0, st_s + 4.99, st_s + 5.02)
    t_fin = st_s + 5.40
    dies = sorted((e for e in rec['container_events'] if e['action'] == 'die'), key=lambda e: e['time_vm_ms'])
    dies[-2]['time_vm_ms'] = A + t_fin * 1000.0
    dies[-1]['time_vm_ms'] = A + (t_fin + 0.50) * 1000.0
    rec['outages'][-1].update(die_vm_s=t_fin, kill_req_host_s=t_fin - 0.02, kill_ret_host_s=t_fin + 0.005,
                              up_host_s=t_fin + 0.25, late=False)
    rec['window_end_s'] = t_fin - 0.10
    for s in rec['history_read']:
        rec['history_read'][s] = [A + (t_fin + 0.30) * 1000.0, A + (t_fin + 0.31) * 1000.0]
    rec['http_polls'] = [p for p in rec['http_polls'] if p['t_recv_ms'] < A + 80000.0 and p['sched'] != 'culprit']
    extend_vm_clock(rec, A + (t_fin + 1.0) * 1000.0)
    save_run(OUT / 'X26', rec, chs, snaps)

    # X28 (PD): one HTTP poll sent before fast due 14 saved, received after fast due 16 accepted -> passed
    rec, chs, snaps = load_run(LIVE / 'PD')
    A = rec['anchor_s'] * 1000
    cm14 = next(c['commit_ms'] for c in chs if c['tbl'] == 'attempt' and c['op'] == 'UPDATE'
                and c['new'].get('sched') == 'fast' and c['new'].get('due') == A + 14000 and c['new'].get('state') == 'success')
    cm16 = next(c['commit_ms'] for c in chs if c['tbl'] == 'occ' and c['op'] == 'INSERT'
                and c['new'].get('sched') == 'fast' and c['new'].get('due') == A + 16000)
    prev_dues = [A + d * 1000 for d in range(0, 14, 2)]
    prev_atts = [[a['attempt'], a['due'], a['state'], a['code'], a['ended']]
                 for a in rec['history']['fast']['attempts'] if a['state'] == 'success' and a['due'] in prev_dues]
    rec['http_polls'].append({
        'sched': 'fast', 't_send_ms': cm14 - 50.0, 't_recv_ms': cm16 + 50.0,
        'status': 200, 'state': 'active', 'waiting': None, 'awaiting': [],
        'occ_dues_open': [A + 14000], 'saved_dues': prev_dues, 'saved_attempts': prev_atts,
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
