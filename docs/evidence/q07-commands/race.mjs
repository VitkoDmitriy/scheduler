// Q07: can a clean-up report "nothing left" although something is left? One user keeps forking, and each process lives for a moment.
// The witness is a file: every new process writes a line first. Usage: node race.mjs <scan | kill> <rounds>
import {spawn} from 'node:child_process'
import {readFileSync, readdirSync, statSync, writeFileSync, chmodSync} from 'node:fs'
const [, , method, rounds] = process.argv, uid = 20001, sleep = ms => new Promise(r => setTimeout(r, ms)), lines = () => statSync('/tmp/hops').size
const as = command => new Promise(ok => spawn('/bin/sh', ['-c', command], {uid, gid: uid, stdio: 'ignore'}).on('error', e => ok(e.code)).on('exit', (c, s) => ok(s ?? c)))
const scan = () => readdirSync('/proc').filter(p => /^\d+$/.test(p)).filter(p => { try { return new RegExp(`^Uid:\\s+${uid}\\b`, 'm').test(readFileSync(`/proc/${p}/status`, 'utf8')) } catch (e) { if (!['ENOENT', 'ESRCH'].includes(e.code)) throw e; return false } }).length
writeFileSync('/tmp/hops', ''); chmodSync('/tmp/hops', 0o666)
let wrong = 0, empty = 0, idle = 0
for (let i = 0; i < +rounds; i++) {
  const before = lines()
  if (await as('for i in 1 2 3 4; do setsid sh /app/hop.sh & done; sleep .02') !== 0 || lines() - before < 10) { idle++; continue }      // the forking has to be under way
  const until = Date.now() + 400
  let clean = false
  while (!clean && Date.now() < until) clean = (method === 'scan' || await as('kill -9 -1') === 0) && scan() === 0
  if (clean) { empty++; const then = lines(); await sleep(20); if (lines() > then) wrong++ }
  while (await as('kill -9 -1') !== 0 || scan()) await sleep(5)
}
console.log(`${method}: ${rounds} rounds, ${idle} without forking, ${empty} times reported empty, ${wrong} times new processes appeared afterwards`)
