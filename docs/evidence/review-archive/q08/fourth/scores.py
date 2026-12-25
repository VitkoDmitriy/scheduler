exec(open('probes.py').read().replace("open('probes.jsonl','x')","open('scores.jsonl','x')").split("check(sequence(36220)")[0])
for t in (59782,60153):
 r=rec('A-split-edge-False')
 r['brackets']['medium:54'][1]=60.219
 delayed(r,row(r,54),t)
 check(r,'medium-end-'+str(t),'PASS')
 print('next due accepted',row(r,60,group='occurrences')['accepted'] - r['anchor']*1000)
 q=judge(r); print('observed counts',q['metrics']['medium']['saved_count'],q['settlement_metrics']['medium']['saved_count'])
 print('expected',([9,10],[3,4]) if t<60000 else (9,4))
