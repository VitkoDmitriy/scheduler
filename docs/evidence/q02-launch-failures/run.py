# Q02 evidence: how do the ways in which a command "cannot be started" look to the service? Usage: python3 run.py <empty work dir> <name prefix>
import os, subprocess as sp, sys
W = os.path.abspath(sys.argv[1]); P = sys.argv[2]
JS = r'''
const {spawn} = require('child_process'), fs = require('fs')
const run = (label, cmd, opt = {}, file = '/bin/sh') => new Promise(ok => { let pid, c
  try { c = spawn(file, ['-c', cmd], {stdio: 'ignore', ...opt}) } catch (e) { return ok(console.log(label.padEnd(58), 'spawn failed:', e.code)) }
  pid = c.pid; c.on('error', e => ok(console.log(label.padEnd(58), 'spawn failed:', e.code, '| process created:', !!pid)))
  c.on('exit', (x, s) => ok(console.log(label.padEnd(58), 'process ran, exit', s || x))) })
;(async () => {
  fs.writeFileSync('/tmp/plain', 'x'); const hog = []
  await run('command not found', 'no-such-program'); await run('file is not executable', '/tmp/plain')
  await run('working directory missing', 'true', {cwd: '/nope'}); await run('shell missing', 'true', {}, '/no/sh')
  await run('one environment value of 200 kB', 'true', {env: {X: 'x'.repeat(200000)}})
  while (hog.length < 200) { const h = spawn('sleep', ['30'], {stdio: 'ignore'}); h.on('error', () => {}); if (!h.pid) break; hog.push(h) }
  await run('process limit reached', 'true')
  hog.pop().kill(); await new Promise(r => setTimeout(r, 200))
  await run('one process free: shell starts, but cannot start a program', '/bin/true; /bin/true')
  hog.splice(0).forEach(h => h.kill()); await new Promise(r => setTimeout(r, 300))
  await run('same command after the limit is no longer reached', '/bin/true; /bin/true')
  const fds = []; try { for (;;) fds.push(fs.openSync('/dev/null')) } catch {}
  await run('open file limit reached', 'true', {stdio: 'pipe'}); fds.forEach(f => fs.closeSync(f))
  await run('same command after files are closed', 'true', {stdio: 'pipe'}); process.exit()
})()'''
os.makedirs(W, exist_ok=True); open(W + '/t.js', 'w').write(JS)
r = sp.run(['docker', 'run', '--rm', '--name', P + '-launch', '--pids-limit', '60', '--ulimit', 'nofile=256:256', '-v', W + ':/w:ro', 'node:24-bookworm-slim', 'node', '/w/t.js'],
           stdout=sp.PIPE, stderr=sp.STDOUT, text=True, timeout=60)
print(r.stdout, end=''); sys.exit(r.returncode)
