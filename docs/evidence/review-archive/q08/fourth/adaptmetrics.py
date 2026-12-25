s=open('previous-metrics.txt').read()
s=s.replace("Path('archived').glob('*/*/record.json') if which=='archive'","Path(which).glob('*/*/record.json') if which!='live'").replace("open('replayed.jsonl')","open(which+'.jsonl')").replace("} if which=='archive' else None","}").replace("if which=='archive' else p.parents","if which!='live' else p.parents")
s=s.replace("saved.append((e,d,bracket,lower,upper))","""bs = (max(e,bracket[0]),bracket[1]) if bracket else (max(e,r['last_without'].get(tag,0)),min([q for q in kill if q>w]+[float('inf')]))
                saved.append((e,d,bracket,lower,upper,bs))""")
s=s.split("                ss=[")[0]+'''                from itertools import combinations
                def fits(bounds):
                    lo,hi=bounds
                    return (included(lo) and included(hi),lo<=min(cut,w) if is_base else hi>cut and lo<=w)
                observed=[((round(bs[0]-d,3),round(bs[1]-d,3)) if br else None,fits(bs),fits((lo,hi))) for e,d,br,lo,hi,bs in saved]
                fixed=[x for x,(f,pos),_ in observed if f]
                vary=[x for x,(f,pos),_ in observed if not f and pos]
                sets=[fixed+list(combo) for i in range(len(vary)+1) for combo in combinations(vary,i)]
                measured=dict(physical_starts=pc,additional_attempts=sum(map(included,extras)),uncertain_attempts=u,total_attempts=u+pc,skipped_count=sum(map(included,skips)))
                for k,fun in [('saved_count',len),('delay_n',lambda s:len(s)-s.count(None)),('delay_censored',lambda s:s.count(None))]:
                    limits=sorted(set(map(fun,sets)))
                    measured[k]=limits[0] if len(limits)==1 else [limits[0],limits[-1]]
                for lbl,op in [('p50',median),('max',max)]:
                    for j,sfx in enumerate(('_lo_s','_s')):
                        vals=[op([x[j] for x in s if x]) for s in sets if any(s)]
                        measured['delay_'+lbl+sfx]=round((min,max)[j](vals),3) if vals else None
                low=sum(f for _,_,(f,pos) in observed)
                high=sum(pos for _,_,(f,pos) in observed)
                got=out[group][n]
                diff={k:(v,got.get(k)) for k,v in measured.items() if v!=got.get(k)}
                if diff:print(ncase,n,tag,'DIFF',diff,file=issues);cnt['different']+=1
                if low!=got['saved_count_min'] or high!=got['saved_count_max']:
                    print(ncase,n,tag,'TIGHTER',low,high,got['saved_count'],file=issues);cnt['tighter']+=1
'''+"                if low!=high:"+s.split("                if low!=high:")[1]
open('figures.py','x').write(s)
