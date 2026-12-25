"""Adapt my pre-checker positive fixture constructor to assign named launch and save times."""
from pathlib import Path
from generate import normalize
import json
src=Path('own71.txt').read_text().split("with (out/'index.tsv')")[0].replace('from plans import expect','').replace('out=Path(sys.argv[1]); out.mkdir()','')
src=src.replace('t=ready+20','t=opts.get("starts",{}).get((name,due//1000),ready+20)').replace('save=exit_t+40','save=opts.get("saves",{}).get((name,due//1000),exit_t+40)')
exec(src)
out=Path('boundaries');out.mkdir()
def case(label,status,why,starts=None,saves=None):
    r=normalize(data('A',dict(starts=starts or {},saves=saves or {})))
    f=[d for d in range(0,60,2) if 'fast:'+str(d) in r['brackets']]
    m=[d for d in range(0,40,6) if 'medium:'+str(d) in r['brackets']]
    print(label,status,len([d for d in f if d<40]),len(m),[d for d in range(26,60,2) if d not in f])
    (out/(label+'.json')).write_text(json.dumps(dict(expected=status,reason=why,record=r))+'\n')
def fast(d):return ('fast',d)
launch={fast(0):14020,fast(18):26020}
holds={fast(14):18100}
case('ten','PASS','0,14,18 then 26 through 38. Ten by 40.',launch,holds)
case('nine','FAIL','Omit 28. Only nine by 40, still six of seven late and 16 of 17 overall.',launch,{**holds,fast(26):30100})
case('ten-edge','INCONCLUSIVE','Only decisive tenth save can fall on either side of 40.',launch,{**holds,fast(38):40000})
case('nine-late','FAIL','Tenth save after 40. Later results cannot repair quota.',launch,{**holds,fast(38):40100})
case('two-early','FAIL','28 and 34 missing by 40 even though 15 of 17, separated.',saves={fast(26):30100,fast(32):36100})
three={fast(26):30100,fast(46):50100,fast(52):56100}
case('fourteen','PASS','Missing 28,48,54, all separated.',saves=three)
case('thirteen','FAIL','Also miss 58. Still separated.',saves={**three,fast(56):60100})
case('adjacent','FAIL','48 and 50 consecutive. 15 saved.',saves={fast(46):52100})
case('late-edge','INCONCLUSIVE','With three definite losses, the 58 save straddling 60 decides.',saves={**three,fast(58):60000})
case('spare','PASS','With no other losses the 58 save straddling 60 cannot decide.',saves={fast(58):60000})
