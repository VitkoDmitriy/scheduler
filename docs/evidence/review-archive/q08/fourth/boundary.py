exec(open('probes.py').read().replace("open('probes.jsonl','x')","open('boundary.jsonl','x')").split("check(sequence(36220)")[0])
for t in (54783,55161):
 r=rec('D-deadline-span')
 r['brackets']['long:30'][1]=55.244
 delayed(r,row(r,30,'long'),t)
 check(r,'long-end-'+str(t),'INCONCLUSIVE' if t<55000 else 'FAIL')
 q=judge(r); print('long max delay bounds',q['metrics']['long']['delay_max_lo_s'],q['metrics']['long']['delay_max_s'])
for t in (59782,60153):
 r=rec('A-split-edge-False');z=r['anchor']*1000
 print([l for l in r['ledger']['medium'] if int(l[1])==z+54000])
 print(row(r,60,group='occurrences'),row(r,60))
