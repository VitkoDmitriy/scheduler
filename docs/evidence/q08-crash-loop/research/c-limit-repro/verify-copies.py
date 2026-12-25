from pathlib import Path
import hashlib,sys,json,subprocess as sp
work=Path(sys.argv[1])
assert work.name.startswith('architect-review-q08-') and work==Path(Path('work.txt').read_text().strip())
assert work.parent==Path('/private/tmp') and work.is_dir() and not work.is_symlink()
expect={'master'}
for row in sorted(Path('observations').glob('*/metadata.json')):
    name=row.parent.name
    meta=json.loads(row.read_text())
    assert meta['exit_code']==0 and meta['clean']
    labels=meta['prefix']
    assert labels.startswith('architect-review-q08-')
    for cmd in (['ps','-aq','--filter','name=^/'+labels+'-'],['network','ls','-q','--filter','name=^'+labels+'$']):
        assert not sp.check_output(['docker',*cmd],timeout=5).strip()
    expect.update([name,name+'-source'])
    saved=row.parent/'ledger'
    files=[f for f in saved.rglob('*') if f.is_file()]
    assert len(files)==8
    for f in files:assert f.read_bytes()==(work/name/f.relative_to(saved)).read_bytes()
    print(name,labels,'clean, ledgers identical')
assert set(x.name for x in work.iterdir())==expect and len(expect)==23
for f in [work/'master',Path('capture'),*sorted(work.glob('*-source'))]:
    for line in Path('source.sha256').read_text().splitlines():
        sha,p=line.split('  ')
        assert hashlib.sha256((f/p).read_bytes()).hexdigest()==sha
    print(f.name,'all hashes verified')
if '--clean' in sys.argv:
    import shutil
    shutil.rmtree(work)
    print('Removed only this batch’s verified disposable workspace')
