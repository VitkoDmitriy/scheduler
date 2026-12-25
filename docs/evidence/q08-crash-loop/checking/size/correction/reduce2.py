exec(open("reduce.py").read())
def rep(a,b,name):
    global t
    assert t.count(a)==1,(name,t.count(a)); k=n(t); t=t.replace(a,b); print(f'{name}: {k-n(t)}')
# 2. rules that follow from "the API result equals the database attempt" plus the database rules
cut("            if ha.get('state') in ('success', 'failed') and ha.get('due') is not None:\n","        if db_atts is not None and h_sent is not None:",'','API rules that repeat database rules')
rep("        seen_succ = set()\n","",'seen_succ')
rep("        rule('HTTP saved results have no duplicate dues', len(p['saved_dues']) == len(set(p['saved_dues'])), s)\n","",'dup dues')
# 3. history survives restart: every saved attempt is compared by its ID, every started one is counted here -> stays
# 4. support for recordings of the first version
cut("        is_d = isinstance(o, dict)\n","        rule('A restart takes at most 15 s'","""        late, okind, die = o.get('late', False), o.get('kind', 'injected'), o.get('die_vm_s')
        d_iv, u_iv = (die, die) if die is not None else None, host(o['up_host_s'])
        dur = (u_iv[0] - die, u_iv[1] - die) if d_iv and u_iv else None
        r_ok, disp = False if late else at_most(dur, RESTART), round(sum(dur) / 2, 3) if dur else None
""",'old outage format')
rep("            out_ivs.append((d_iv, u_iv) if (d_iv is not None and d_iv[0] is not None and u_iv is not None) else None)","            out_ivs.append((d_iv, u_iv) if d_iv and u_iv else None)",'x')
# 5. a branch that needs a value nobody records: too short is never proven, so it is unclear
rep("""                    sf, ld = vm_step_bounds(vm_samples, st['t_ms'], st['end_ms']), data.get('launch_delay_bound_ms')
                    dur_res = False if (ld is not None and sf is not None and ran < lo_l - sf[0] - ld) else None
""","                    dur_res = None\n",'dead branch')
open('check.py','w').write(t); print('check.py now',n(t))
