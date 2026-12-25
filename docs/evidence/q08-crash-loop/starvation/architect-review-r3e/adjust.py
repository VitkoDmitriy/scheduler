from pathlib import Path
s=Path('first68.py').read_text().replace('alltime=False','alltime=False,as_n2=True')
s=s.replace('    jobs={','''    if as_n2 and case=='Z':
        for k,f in fault.items():specs[k]=(specs[k][0],f+2030)
    jobs={''')
s=s.replace('min(max(25000,scale()*(T+15000)),','min((max(25000,scale()*(T+10000))+5000 if as_n2 else max(25000,scale()*(T+15000))),')
s=s.replace("j.n>=2 and j.solo>=2","j.n>=2 and j.solo>=(1 if 'l'in variant else 2)")
s=s.replace("if j.id in pay:\n                    j.credit=0;j.n+=1;j.gate=j.n>=2","if not as_n2 and j.id in pay:\n                    j.credit=0;j.n+=1;j.gate=j.n>=2")
s=s.replace("if j.id in pay:\n                    j.yield_at","if j.id in pay:\n                    if as_n2:j.credit=0;j.n+=1;j.gate=j.n>=2\n                    j.yield_at")
s=s.replace("else (j.duration,j.yield_at","else (round(j.duration,-1) if as_n2 else j.duration,j.yield_at")
s=s.replace("jobs['H'].history","jobs['H'].history").replace("and (not (rec or case=='F') or j.index==1)","and (not ((j.id in rec if isinstance(rec,str) else rec) or case=='F') or j.index==1)")
s=s.replace(">=cut:j.n=0",">=cut:j.n=0")
# Separate unconditional time limits of short tests from permanent arithmetic. Stop at the first fresh H result or a bounded event count.
Path('paper68.py').write_text(s)
