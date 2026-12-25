import sys
exec(open('reduce2.py').read())
old_out=open('check-976.py').read(); a=old_out.index("        is_d = isinstance(o, dict)\n"); b=old_out.index("        rule('A restart takes at most 15 s'"); OLD=old_out[a:b]
def forcmp(x,name):
    i=x.index("        late, okind, die = o.get("); j=x.index("        rule('A restart takes at most 15 s'")
    x=x[:i]+OLD+x[j:]; x=x.replace("if d_iv and u_iv else None)\n","if (d_iv is not None and d_iv[0] is not None and u_iv is not None) else None)\n",1); open(name,'w').write(x)
forcmp(t,'cmp-A.py')
# 6. duration moves to Q13
cut("                ran, hi_l, lo_l = row['ran']","            if row.get('state') == 'interrupted':",'','duration rule')
cut("                b_end = vm_step_bounds(","                if row['state'] == 'success':","                rule('The end in the history is not before the real end', row['ended'] >= st['end_ms'], s, where)\n",'end rule without clock steps')
cut("def vm_step_bounds(","def check_run(","",'clock step function')
rep("    vm_samples = sorted(data.get('vm_clock_samples') or [], key=lambda x: x[0])\n","",'samples')
rep(", 'quant_ms': 2.0","",'q'); rep("Q_MS, RESTART, FLOOR = COMMON['quant_ms'], COMMON['restart_max_s']","RESTART, FLOOR = COMMON['restart_max_s']",'q2')
open('check-B.py','w').write(t); forcmp(t,'cmp-B.py'); print('check-B.py',n(t))
