// Q07: ending a command at its limit (1 s): at once, or after a request and a wait of up to 1.5 s.
import {spawn, spawnSync} from 'node:child_process'
import {existsSync, readdirSync, readFileSync, rmSync} from 'node:fs'
const uid = 10001, sleep = ms => new Promise(r => setTimeout(r, ms))
const as = command => spawn('/bin/sh', ['-c', command], {uid, gid: 20000, cwd: '/tmp', stdio: 'ignore'})
const signal = name => spawnSync('/bin/sh', ['-c', `kill -${name} -1`], {uid, gid: 20000})
const left = () => readdirSync('/proc').some(p => { try { const s = readFileSync(`/proc/${p}/status`, 'utf8'); return /^Uid:\s+10001\b/m.test(s) && !/^State:\s+Z/m.test(s) } catch { return false } })
const tidy = 'trap "sleep .5; rm -f /tmp/lock; exit 0" TERM; touch /tmp/lock; while :; do sleep .05; done'
const commands = {
  'gives up when asked, exit 0': tidy,
  'finishes its work when asked, exit 0': 'trap "sleep .5; echo done > /tmp/result; rm -f /tmp/lock; exit 0" TERM; touch /tmp/lock; while :; do sleep .05; done',
  'the program tidies up, the shell around it does not': `sh -c '${tidy}'; echo next`,
  'ignores the request': 'trap "" TERM; touch /tmp/lock; while :; do sleep .05; done',
}
for (const [name, command] of Object.entries(commands)) for (const way of ['kill at once', 'request, then wait for the command', 'request, then wait for everything']) {
  for (const f of ['/tmp/lock', '/tmp/result']) rmSync(f, {force: true})
  const child = as(command); let end
  child.on('exit', (code, sig) => { end ??= sig ?? `exit ${code}` })
  await sleep(1000); const t = Date.now()
  if (way !== 'kill at once') { signal('TERM'); while (Date.now() - t < 1500 && (way.endsWith('command') ? !end : left())) await sleep(10) }
  signal('KILL'); while (left() || !end) await sleep(5)
  console.log(`${name} | ${way} | ${end} | own lock file ${existsSync('/tmp/lock') ? 'LEFT' : 'removed'}${existsSync('/tmp/result') ? ', work done' : ''} | over after ${((Date.now() - t) / 1000).toFixed(1)} s`)
}
