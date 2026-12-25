import sys, subprocess as sp, re,json,filecmp
from pathlib import Path
work=Path(sys.argv[1])
assert re.fullmatch(r'/private/tmp/architect-review-q08-[A-Za-z0-9]{8}',str(work))
for case in ['defects3','B4','C5','D6','pause7','F8']:
 d=Path(case)
 m=json.loads((d/'metadata.json').read_text())
 assert m['clean']
 p=m['prefix']; assert re.fullmatch(r'architect-review-q08-[0-9a-f]{12}',p)
 for args in (['ps','-aq','--filter','name=^/'+p+'-'],['network','ls','-q','--filter','name=^'+p+'$']): assert not sp.check_output(['docker']+args,timeout=5).strip()
 orig=work/case; copied=d/'ledger'
 for f in orig.rglob('*'):
    if f.is_file(): assert filecmp.cmp(f,copied/f.relative_to(orig),shallow=False)
 print(case,'clean and archived')
