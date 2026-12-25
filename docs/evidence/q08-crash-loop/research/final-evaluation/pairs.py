from measurements import *
import clock
arms=['PA','PB','PC','PD','PE1','PF']
def report(base,fresh):
 top=Path(base);root=Path('fresh'if fresh else '.');save=root/('pairs'if fresh else 'recorded')
 lines=['| Arm | Case | Restarts ms | Extra in window | API by window | Saved interval | Skip total | API final | Median delay |','|---|---|---|---|---|---|---|---|---|']
 detail=['case\tarm\tschedule\tfirst median ms\tmax first ms\tmax launch all ms\trecovery max ms\tstarts\textra\tAPI skips\tAPI saved\tby 40 s\twindow saved']
 collect={};groups={};c=[]
 for n in arms:
  gg=[]
  for take in (True,False):
   key='record'if take else'no-record'
   p=top/(key if fresh else ('live'if take else'live-norec'))/n
   if not (p/'record.json').exists():continue
   m=analyse(p);w=m['per_schedule'];ti=m['timing'];r=json.load(open(p/'record.json'))
   collect[str(p)]=m
   ends=ti['restarts'][:-1];api=sum(v['API_seen_in_window']for v in w.values());more=sum(v['extra_window']for v in w.values())
   counts=[sum(v['window_saves'][i]for v in w.values())for i in (0,1)]
   delays=[int(u[2])-int(u[1])for s in r['ledger'].values() for u in s if u[0]=='S' and int(u[2])-r['anchor_s']*1e3<1000*dict(A=60,B=75,C=62,D=60,E=40,F=60)[r['kind'][0]]]
   sk=sum(v['db_skips']for v in w.values());final=sum(v['api_total']for v in w.values())
   lines.append(f'| {key} | {n} | {median(ends):.2f} | {more} | {api} | {counts} | {sk} | {final} | {median(delays)} |')
   for s,z in w.items():
    detail.append('\t'.join(str(v)for v in [n,key,s,*z['first_delay'][1:],z['all_delay'][-1],z['recovery'][-1]if z['recovery']else '-',z['launches'],z['extra'],z['api_skips'],z['api_total'],z['by_40'],z['window_saves']]))
   if n=='PC':
    c.append((key,'C1..6',[w[s]['by_40']for s in sorted(w)if s.startswith('short')],'critical',ti['critical'],'restarts',ends,'final',ti['restarts'][-1]))
   gg.append((more,api,median(ends),median(delays),sk,final))
   print(n,key,'issues',m['issues'],'S minus COMMIT',ti['commit_to_line'],'parent minus E',ti['end_to_parent'],'ran minus E-S',ti['timer_minus_ledger'])
  if len(gg)==2:groups[n]=gg
 print('C',*c,sep='\n')
 print('pairs ABS DIFF by workload extra, API by end, restart, delay, skips, final', {n:[round(abs(a-b),4)for a,b in zip(*v)] for n,v in groups.items()})
 (save.with_suffix('.json')).write_text(json.dumps(collect,indent=1))
 (save.with_suffix('.tsv')).write_text('\n'.join(detail)+'\n')
 (save.with_suffix('.md')).write_text('\n'.join(lines)+'\n')
if __name__=='__main__':report(sys.argv[1],sys.argv[1]=='fresh')
