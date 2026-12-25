import sys,os,time,subprocess as sp,signal,uuid,json
from pathlib import Path
home=Path(__file__).resolve().parent
L=home.parents[2]/'measuring.lock'
assert str(L)=='/private/tmp/claude-501/s/846267384818/scratchpad/arch/measuring.lock', L
os.chdir(home/'copy')
for tag,group in [('A','A-rec2'),('C','C-rec')]:
    prefix='architect-review-q08-53-'+uuid.uuid4().hex[:9]
    run=home/'runs'/group
    assert not run.exists()
    print('awaiting',L,tag,prefix,flush=True)
    while True:
        try:L.mkdir();break
        except FileExistsError:time.sleep(1)
    t=time.monotonic()
    try:
        print('acquired',tag,time.time(),flush=True)
        cmd=[sys.executable,'-B','-c',"import harness,sys;harness.APP=sys.argv.pop(1);harness.RECORD_SQL_PATH=sys.argv.pop(1);harness.main()",str(home/'app'),str(home/'record.sql'),str(run),prefix,tag+'-meas','--record']
        p=sp.Popen(cmd,start_new_session=True)
        try: rc=p.wait(timeout=220)
        except BaseException:
            os.killpg(p.pid,signal.SIGINT)
            p.wait(timeout=15);raise
    finally:
        L.rmdir()
        print('released',tag,round(time.monotonic()-t,2),flush=True)
    assert rc==0
    assert len(list(run.glob('*/record.json')))==2
    time.sleep(3)
sys.path.insert(0,str(home/"copy"))
import measure_clocks
measure_clocks.analyze(sorted(p.parent for p in (home/'runs').glob('*/*/record.json')))
