"""One isolated trial at a time, only in a container created here."""
import datetime, json, os, pathlib, re, secrets, subprocess, sys
here = pathlib.Path(__file__).resolve().parent
os.chdir(here)
lock = here.parents[2] / 'measuring.lock'
assert str(lock) == '/private/tmp/claude-501/s/846267384818/scratchpad/arch/measuring.lock'
def docker(*args, timeout=12):
    return subprocess.run(['docker',*args],timeout=timeout,capture_output=True,text=True)
def take(result):
    if result.stderr: print(result.stderr,file=sys.stderr)
    result.check_returncode()
    return result.stdout.strip()
name = sys.argv[1]
assert name in ['queue4','ring4','ring32','ending']
if not pathlib.Path("probe.mjs").is_file(): sys.exit("Missing probe")
try: lock.mkdir()
except FileExistsError: sys.exit("busy, no trial")
try:
    label = 'architect-review-q10-' + name + '-' + secrets.token_hex(5)
    image = take(docker('image','inspect','node:24-bookworm-slim','--format','{{.Id}}'))
    print(datetime.datetime.now(datetime.timezone.utc).isoformat(),image, label,flush=True)
    cid = take(docker('create','--init','--name',label,'--network','none','--security-opt','no-new-privileges','--cap-drop','ALL','--cap-add','SETUID','--cap-add','SETGID','--pids-limit','4196','--memory','384m','--memory-swap','384m','--cpus','2','--read-only','-v',str(here/'probe.mjs')+':/probe.mjs:ro',image,'node','/probe.mjs',name))
    assert re.fullmatch('[0-9a-f]{64}',cid)
    try:
        print(cid,flush=True)
        proc = docker('start','-a',cid,timeout=55)
        print(proc.stdout,end='')
        print(proc.stderr,file=sys.stderr,end='')
        status = json.loads(take(docker('inspect','--format','{{json .State}}',cid)))
        print(json.dumps(status))
        if proc.returncode or status['ExitCode'] or status['OOMKilled']: sys.exit(1)
    finally: print("removed",take(docker('rm','-f',cid)))
finally: lock.rmdir()
