"""Wrapper for the Q08 v7 verification on unmodified audit inputs."""
import os, sys, json, signal, uuid, time, shutil, subprocess as sp
from pathlib import Path
HERE=Path(__file__).resolve().parent
W,LOCK=map(lambda s:Path(s).resolve(),sys.argv[1:3])
assert W.name.startswith('architect-review-q08-') and LOCK.name=='measuring.lock'
def docker(*args,timeout=5):
    return sp.check_output(['docker',*args],timeout=timeout,text=True).strip()
def checkcleanup(prefix):
    nets=docker('network','ls','-q','--filter','name=^'+prefix+'$').split()
    ids=docker('ps','-aq','--filter','name=^/'+prefix+'-').split()
    if nets or ids:
        if len(nets)!=1: raise RuntimeError('unexpected network count')
        label=docker('network','inspect','-f','{{index .Labels "q08-v6"}}',nets[0])
        assert len(label)==32
        for cid in ids:
            assert docker('inspect','-f','{{index .Config.Labels "q08-v6"}}',cid)==label
        if ids: docker('rm','-fv',*ids,timeout=12)
        docker('network','rm',nets[0])
    assert not docker('ps','-aq','--filter','name=^/'+prefix+'-')
    assert not docker('network','ls','-q','--filter','name=^'+prefix+'$')
for index,mode in enumerate(['history','unit','frozen','defects','pause','F','F','F']):
    name=mode+str(index)
    prefix='architect-review-q08-'+uuid.uuid4().hex[:12]
    src=W/(name+'-source')
    shutil.copytree(W/'master',src)
    sp.run(['shasum','-a','256','-c',str(HERE/'source.sha256')],cwd=src,check=True,capture_output=True,timeout=5)
    folder=HERE/name
    folder.mkdir()
    if mode in ('defects','pause','F'):
        assert not docker('ps','-aq','--filter','name=^/'+prefix+'-')
        assert not docker('network','ls','-q','--filter','name=^'+prefix+'$')
    waited=False
    while True:
        try: LOCK.mkdir(); break
        except FileExistsError:
            if not waited: print(name,'waiting for lock',flush=True); waited=True
            time.sleep(3)
    try:
        start=time.monotonic()
        print(name,prefix,'start',time.strftime('%FT%TZ',time.gmtime()),flush=True)
        with (folder/'out.jsonl').open('x') as out,(folder/'stderr.txt').open('x') as err:
            cmd=['python3',str(src/'run_f.py')] if mode=='frozen' else ['python3',str(src/'check_review_histories.py'),'judge'] if mode=='history' else ['python3',str(src/'test_judge.py')] if mode=='unit' else ['python3',str(src/'defects_and_measurement.py'),str(W/name),prefix,mode]
            proc=sp.Popen(cmd,stdout=out,stderr=err,start_new_session=True)
            try: code=proc.wait(timeout=200)
            except sp.TimeoutExpired:
                os.killpg(proc.pid,signal.SIGKILL)
                proc.wait(timeout=4)
                code=124
        elapsed=round(time.monotonic()-start,2)
    finally:
        try:
            if mode in ('defects','pause','F'): checkcleanup(prefix)
        finally: LOCK.rmdir()
    print(name,'exit',code,'seconds',elapsed,'clean',flush=True)
    (folder/'metadata.json').write_text(json.dumps(dict(mode=mode,prefix=prefix,exit_code=code,seconds=elapsed,clean=True))+'\n')
    if (W/name).is_dir(): shutil.copytree(W/name,folder/'ledger')
    time.sleep(1)
