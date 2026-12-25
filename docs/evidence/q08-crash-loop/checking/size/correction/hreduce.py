t=open(__import__('os').path.join('.','harness.py')).read(); n=lambda x: sum(1 for l in x.split('\n') if l.strip())
b=n(t); i=t.index("        cap_up = max(COMMON['culprit_wait_floor_s'],"); j=t.index("        window_end = at()\n\n    stop_flag.set()")
new="""        # Later than every limit of the program. If something is still owed then, the program says inconclusive.
        latest = (kill_window + max(COMMON['culprit_wait_floor_s'], kill_window) + COMMON['restart_max_s']
                  + COMMON['culprit_save_max_s'] + HARNESS_CFG['settle_deadline_margin_s'])
        def owes(cn):
            base = get_base()
            st, h, _, _, _ = http_req(f'{base}{cn}', timeout=HARNESS_CFG['ready_timeout_s']) if base else (None,) * 5
            owed = {(cn, kr['running'][cn]) for kr in kill_records if cn in kr['running']}
            return st != 200 or not owed <= set(first_with_recv) or any(
                o['state'] == 'open' and round(o['due'] / 1000.0 - A) < kill_window for o in h.get('occurrences', []))
        while at() < latest and any([owes(cn) for cn in culprit_names]):
            time.sleep(HARNESS_CFG['settle_poll_s'])
        time.sleep(HARNESS_CFG['settle_post_save_s'])
"""
t=t[:i]+new+t[j:]
i=t.index("# --- Counted: observation endpoint / uptime helper ---"); j=t.index("def running_from_ledgers("); t=t[:i]+t[j:]
open('harness-new.py','w').write(t); print('harness lines saved:',b-n(t),'left use of helper:',t.count('up_time_between'))
