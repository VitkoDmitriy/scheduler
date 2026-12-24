// Q07: a command fills the process table with sleeping processes and does not end. Can the service end it at its limit, and start something else meanwhile?
// Usage: node full.mjs <nothing | limit | itself | spare>
import {spawn} from 'node:child_process'
import {readdirSync, readFileSync} from 'node:fs'
const way = process.argv[2], uid = 10000 + Math.floor(Math.random() * 40000), sleep = ms => new Promise(r => setTimeout(r, ms))
const as = (u, args) => new Promise(r => { try { spawn('/bin/sh', ['-c', ...args], {uid: u, gid: 20000, stdio: 'ignore', detached: true}).on('error', e => r(e.code)).on('exit', (c, s) => r(s ?? c)) } catch (e) { r(e.code) } })
const left = () => readdirSync('/proc').filter(p => { try { return new RegExp(`^Uid:\\s+${uid}\\b`, 'm').test(readFileSync(`/proc/${p}/status`, 'utf8')) } catch { return false } }).length
const root = spawn('/bin/sh', ['-c', 'while :; do read x < /dev/zero; done & sleep 60'], {stdio: 'ignore'}); let hit = false; root.on('exit', () => { hit = true })      // stands for a health check of Docker, which runs as root
await sleep(200)
// A process prepared before the launch. It runs as root, so the command cannot end it. To clean up it only changes its user and program, which needs no new process
const prepare = () => spawn('/bin/sh', ['-c', `read go && exec setpriv --reuid=${uid} --regid=20000 --clear-groups /bin/sh -c 'kill -9 -1'`], {stdio: ['pipe', 'ignore', 'ignore'], detached: true})
const spare = way === 'spare' ? prepare() : null; await sleep(200)
const bomb = 'exec bash -c "while :; do sleep 600 & done"'      // unlike sh, bash does not give up when it cannot create a process
let end = 'has not ended'; as(uid, way === 'limit' ? ['ulimit -p 100 && exec /bin/sh -c "$1"', 'sh', bomb] : [bomb]).then(x => { end = x })
await sleep(4000)
const full = left(), other = await as(uid + 1, ['true']); let tries = 0
const t = Date.now(); let killed
do { tries++; if (way === 'itself') { process.seteuid(uid); try { process.kill(-1, 'SIGKILL'); killed = 0 } finally { process.seteuid(0) } } else if (way === 'spare' && tries === 1) killed = await new Promise(r => { spare.on('exit', (c, s) => r(s ?? c)); spare.stdin.on('error', () => {}); spare.stdin.end('go\n') }); else killed = await as(uid, ['kill -9 -1']); await sleep(50) } while ((killed !== 0 || left()) && Date.now() - t < 5000)
console.log(`${way} | ${full} processes after 4 s | another command meanwhile: ${other === 0 ? 'runs' : other} | command ${end}, ${left() ? `NOT CLEAN after 5 s and ${tries} tries (${killed})` : `clean after ${Date.now() - t} ms`} | health check ${hit ? 'KILLED' : 'goes on'}`)
process.exit()
