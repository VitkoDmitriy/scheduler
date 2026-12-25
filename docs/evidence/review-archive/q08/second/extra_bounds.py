from pathlib import Path
import json,sys
from generate import normalize
exec(Path('make_boundaries.py').read_text().split("out=Path('boundaries')")[0])
out=Path('added')
out.mkdir()
def add(label,expected,reason,r):
    (out/(label+'.json')).write_text(json.dumps(dict(expected=expected,reason=reason,record=r))+'\n')
def trace(k,name,saves,starts={}):
    return normalize(data(k,dict(starts={(name,t):u for t,u in starts.items()},saves={(name,t):u for t,u in saves.items()})))
add('separated13','FAIL','13 of 17. Missing 28,46,50,54 only.',trace('A','fast',{26:30100,44:48100,48:52100,52:56100}))
add('fourMedium','PASS','0,12,24,36 medium saved by 40. Missing 30 only.',trace('A','medium',{0:16100,12:25100,24:36100},{12:20020}))
add('threeMedium','FAIL','Only 0,12,24 saved by 40. Both 30 and 36 lost.',trace('A','medium',{0:16100,12:25100,24:40100},{12:20020}))
for lbl,expect,ends in [('one','PASS',{48:60100}),('two','FAIL',{48:60100,60:72100})]:
    add('Bmedium'+lbl,expect,'B medium misses '+lbl+' of six dates 42 through 72.',trace('B','medium',ends))
add('clearSix','FAIL','Real earlier C trace. Two shorts have only six.',json.loads(Path('six.jsonl').read_text()))
b=json.load(open('predictions/bases.json'))
for lbl,what in [('missing','missing save times for every otherwise successful result'),('late','last successful bracket arrives after observation ends')]:
    r=b['A-settled'] if lbl=='missing' else b['A-running-good']
    if lbl=='missing': r['brackets']={}
    else: r['brackets']['fast:58']=[58.21,63.0]
    add(lbl,'INCONCLUSIVE' if lbl=='missing' else 'PASS',what,r)
