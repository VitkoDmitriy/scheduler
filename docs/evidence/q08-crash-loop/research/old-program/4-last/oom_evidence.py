#!/usr/bin/env python3
"""
Q08 original experiment (architect-audit):
How can OOM be established for the service vs. a single command without inferring it from SIGKILL?
Tests 5 isolated Docker cases (<= 128m RAM each, no swap, pids-limit 200, cpus 1).
Usage: python3 oom_evidence.py <prefix>
"""
import json, os, subprocess as sp, sys, threading, time, uuid

P = sys.argv[1] if len(sys.argv) > 1 else 'architect-audit-q08'
RUN = f'q08-oom={uuid.uuid4().hex}'
RIGHTS = ['--cap-drop', 'ALL', '--cap-add', 'SETUID', '--cap-add', 'SETGID', '--security-opt', 'no-new-privileges']
LIMITS = ['--memory', '128m', '--memory-swap', '128m', '--pids-limit', '200', '--cpus', '1']

def sh(*a, check=True, timeout=40):
    r = sp.run(a, capture_output=True, text=True, timeout=timeout)
    if check and r.returncode:
        raise RuntimeError(f'{a}: rc={r.returncode} stderr={r.stderr}')
    return r

def inspect_state(name):
    raw = sh('docker', 'inspect', '--format', '{{json .State}}', name).stdout.strip()
    s = json.loads(raw)
    return {'Status': s.get('Status'), 'ExitCode': s.get('ExitCode'), 'OOMKilled': s.get('OOMKilled')}

def watch_oom_events(name, stop_evt, out_list):
    proc = sp.Popen(['docker', 'events', '--filter', f'container={name}', '--filter', 'event=oom', '--format', '{{.Action}} {{.Time}}'],
                    stdout=sp.PIPE, stderr=sp.PIPE, text=True)
    def reader():
        for line in proc.stdout:
            line = line.strip()
            if line:
                out_list.append(line)
    t = threading.Thread(target=reader, daemon=True)
    t.start()
    stop_evt.wait()
    proc.terminate()
    try:
        proc.wait(timeout=3)
    except sp.TimeoutExpired:
        proc.kill()
    t.join(timeout=1)

CHILD_SCRIPT = r"""
const {spawn} = require('node:child_process');
const fs = require('node:fs');
const mode = process.env.MODE;
const memEvents = () => {
  try {
    const t = fs.readFileSync('/sys/fs/cgroup/memory.events', 'utf8');
    const m = {};
    for (const line of t.trim().split('\n')) { const [k, v] = line.split(/\s+/); m[k] = +v; }
    return {oom: m.oom, oom_kill: m.oom_kill};
  } catch (e) { return {error: e.code}; }
};
const checkKmsg = () => {
  try { fs.readFileSync('/dev/kmsg'); return 'readable'; } catch (e) { return e.code; }
};
const runChild = (uid, cmd) => new Promise(res => {
  const c = spawn('/bin/sh', ['-c', cmd], {uid, gid: 20000, stdio: 'ignore'});
  c.on('exit', (code, sig) => res({code, sig}));
});
(async () => {
  const before = memEvents();
  const kmsg = checkKmsg();
  if (mode === 'service-oom') {
    const bufs = [];
    while (true) { const b = Buffer.alloc(4 * 1024 * 1024); b.fill(1); bufs.push(b); }
  }
  if (mode === 'service-sigkill') {
    console.log(JSON.stringify({ready: true, before, kmsg}));
    setInterval(() => {}, 1000);
    return;
  }
  const eat = `node -e "const a=[]; while(true){const b=Buffer.alloc(4*1024*1024); b.fill(1); a.push(b);}"`;
  const selfKill = `sleep 0.15; kill -9 $$`;
  let res;
  if (mode === 'child-oom') {
    res = {childA: await runChild(30001, eat)};
  } else if (mode === 'child-sigkill') {
    res = {childA: await runChild(30001, selfKill)};
  } else if (mode === 'child-oom-plus-sigkill') {
    const [a, b] = await Promise.all([runChild(30001, eat), runChild(30002, selfKill)]);
    res = {childA_alloc: a, childB_selfkill: b};
  }
  await new Promise(r => setTimeout(r, 150));
  const after = memEvents();
  console.log(JSON.stringify({serviceAlive: true, before, after, delta_oom_kill: (after.oom_kill ?? 0) - (before.oom_kill ?? 0), kmsg, res}));
})();
"""

def run_case(idx, mode):
    name = f'{P}-oom-{idx}-{mode}'
    evts = []
    stop = threading.Event()
    wt = threading.Thread(target=watch_oom_events, args=(name, stop, evts))
    wt.start()
    time.sleep(0.25)
    try:
        sh('docker', 'run', '-d', '--init', '--label', RUN, *RIGHTS, *LIMITS,
           '--name', name, '-e', f'MODE={mode}', 'node:24-bookworm-slim', 'node', '-e', CHILD_SCRIPT)
        if mode == 'service-sigkill':
            time.sleep(1.0)
            sh('docker', 'kill', '-s', 'KILL', name)
        t0 = time.time()
        while time.time() - t0 < 20:
            st = inspect_state(name)
            if st['Status'] == 'exited':
                break
            time.sleep(0.15)
        time.sleep(0.3)
        st = inspect_state(name)
        logs = sh('docker', 'logs', name, check=False).stdout.strip()
        stop.set()
        wt.join(timeout=4)
        return {'case': mode, 'inspect': st, 'docker_oom_events': len(evts), 'inside': json.loads(logs) if logs.startswith('{') else logs}
    finally:
        stop.set()
        wt.join(timeout=4)
        sh('docker', 'rm', '-f', '-v', name, check=False)

def main():
    cases = ['service-oom', 'service-sigkill', 'child-oom', 'child-sigkill', 'child-oom-plus-sigkill']
    results = []
    try:
        for i, m in enumerate(cases):
            r = run_case(i, m)
            results.append(r)
            print(json.dumps(r))
    finally:
        ids = sh('docker', 'ps', '-aq', '--filter', f'label={RUN}', check=False).stdout.split()
        if ids:
            sh('docker', 'rm', '-f', '-v', *ids, check=False)

if __name__ == '__main__':
    main()
