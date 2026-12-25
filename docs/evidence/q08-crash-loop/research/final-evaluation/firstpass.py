from pathlib import Path
import csv,json,sys,subprocess,hashlib,os,datetime
def digest(paths,name):
 with open(name,'x')as out:
  for p in sorted(paths):
   if p.is_file():print(hashlib.sha256(p.read_bytes()).hexdigest(),p,sep='  ',file=out)
if __name__=='__main__':
 out=Path('initial');out.mkdir()
 digest(list(Path('blind').rglob('*'))+[Path(x)for x in ['records.py','blind.py','design.tsv','eval-version.sha256','eval-recordings.sha256','frozen/MANIFEST.md','firstpass.py']],'blind.sha256')
 with (out/'run.tsv').open('x') as f:
  for v in csv.DictReader(open('design.tsv'),delimiter='\t'):
   n=v['ID'];start=datetime.datetime.now(datetime.timezone.utc)
   p=subprocess.run([sys.executable,'-B','frozen/check.py','blind/'+n],capture_output=True,timeout=35)
   for suffix,vals in [('out',p.stdout),('err',p.stderr)]:(out/(n+'.'+suffix)).write_bytes(vals)
   print(n,v['verdict'],start.isoformat(),p.returncode,len(p.stdout),len(p.stderr),file=f,sep='\t',flush=True)
 digest(list(out.glob('*'))+[Path('blind.sha256')],'firstpass.sha256')
