import os,shutil,sys
from pathlib import Path
w=Path(sys.argv[1])
assert w==Path(Path('work.txt').read_text().strip())
assert w.parent==Path('/private/tmp') and w.name.startswith('architect-review-q08-') and not w.is_symlink()
names='defects0 B1 C2 D3 pause4 pause5 F6 calm7'.split()
assert set(i.name for i in w.iterdir())==set(names+['master']+[n+'-source' for n in names])
assert Path('verified.txt').read_text().splitlines()[-1]=='eight prefixes clear'
assert len(Path('live.jsonl').read_text().splitlines())==28
for n in names:
    assert len(Path(n,'verified.txt').read_text().splitlines())==52
shutil.rmtree(w)
assert not w.exists()
print('Removed verified disposable copies from', w)
