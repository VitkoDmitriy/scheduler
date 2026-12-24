// Q07: a cgroup for each run and one user for all commands. The same six cases as in cleanup.py, plus a neighbour with the same user.
import {spawn} from 'node:child_process'
import {mkdirSync, readFileSync, writeFileSync, rmdirSync, readdirSync} from 'node:fs'
const uid = 1000, C = '/sys/fs/cgroup', sleep = ms => new Promise(r => setTimeout(r, ms))
const tick = f => `while :; do echo x >> /tmp/${f}; sleep .05; done`
const start = (group, command) => {      // a child is born in the group of its parent, so the service itself moves there and back
  mkdirSync(`${C}/${group}`); writeFileSync(`${C}/${group}/cgroup.procs`, String(process.pid))
  try { return spawn('/bin/sh', ['-c', command], {uid, gid: 1000, stdio: 'ignore', detached: true, env: {PATH: process.env.PATH}}) } finally { writeFileSync(`${C}/cgroup.procs`, String(process.pid)) }
}
const populated = g => /populated 1/.test(readFileSync(`${C}/${g}/cgroup.events`, 'utf8'))
const alive = f => { try { return readdirSync('/proc').some(p => { try { return readFileSync(`/proc/${p}/cmdline`, 'utf8').includes(f) && +p !== process.pid } catch { return false } }) } catch { return true } }
const cases = {'background process': `(${tick('left')}) & sleep .2`, 'new session': `setsid sh -c '${tick('left')}' & sleep .2`, 'no environment, deaf to TERM': `setsid env -i sh -c '(trap "" TERM; ${tick('left')}) & exit' & sleep .2`,
  'keeps forking': 'printf "echo x >> /tmp/left; setsid sh /tmp/hop & exit\\n" > /tmp/hop; setsid sh /tmp/hop & sleep .2', 'kills its parent': `setsid sh -c '${tick('left')}' & sleep .2; kill -9 $PPID`, 'kills everything it can reach': `sleep .2; kill -9 -1`}
let n = 0
for (const [name, command] of Object.entries(cases)) {
  const neighbour = start(`n${++n}`, tick('neighbour')); let hit = false; neighbour.on('exit', () => { hit = true })
  const g = `r${n}`, t = Date.now(); await new Promise(r => start(g, command).on('exit', r))
  writeFileSync(`${C}/${g}/cgroup.kill`, '1'); let k = 0; while (populated(g) && k++ < 200) await sleep(5)
  await sleep(150); console.log(`${name} | ${populated(g) || alive('tmp/left') || alive('tmp/hop') ? 'LEFT BEHIND' : 'clean'} after ${Date.now() - t - 150} ms | neighbour ${hit ? 'KILLED BY THE COMMAND' : 'goes on'}`)
  writeFileSync(`${C}/n${n}/cgroup.kill`, '1'); while (populated(`n${n}`)) await sleep(5); rmdirSync(`${C}/n${n}`); rmdirSync(`${C}/${g}`)
}
