"""QA-only staged replay. Requires an explicitly assigned full commit. Run each stage separately."""
from pathlib import Path
import re,sys,subprocess as sp
here=Path(__file__).resolve().parent
commit,stage=sys.argv[1:3]
assert re.fullmatch('[0-9a-f]{40}',commit)
ref=(here/'base').read_text().split()[0]
assert commit!=ref
version='after'+commit[:10]
src=here/('export-'+version)
tree=Path('../scheduler-dev')
git=['git','-C',str(tree)]
assert sp.check_output([*git,'rev-parse',commit+'^{commit}'],text=True).strip()==commit
sp.run([*git,'merge-base','--is-ancestor',ref,commit],check=True)
turn=['python3','../../turn.py','shared','qa16-'+stage+'-'+version,'--','python3','-B','-u']
if stage=='export':
 src.mkdir()
 with sp.Popen([*git,'archive',commit],stdout=sp.PIPE) as p:
  sp.run(['tar','-x','-C',str(src)],stdin=p.stdout,check=True)
  assert p.wait()==0
 (here/(version+'.commit')).write_text(commit+'\n')
else:
 assert (here/(version+'.commit')).read_text().strip()==commit
 if stage=='build':cmd=turn+['build.py',version]
 elif stage=='measure':cmd=['python3','-B','-u','series.py',version,'C1','C2','C3','D','A','B']
 elif stage=='audit':cmd=turn+['audit.py',version]
 else:raise ValueError(stage)
 with (here/(version+'-'+stage+'.log')).open('x') as out:
  sp.run(cmd,cwd=here,stdout=out,stderr=sp.STDOUT,check=True)
