// Q07 v5: a throwaway prototype. Every schedule has a user number of its own, a place is held until nothing is left, and the one who has waited longest goes first.
import http from 'node:http'
import {spawn} from 'node:child_process'
import {randomUUID} from 'node:crypto'
import {existsSync, readFileSync, readdirSync} from 'node:fs'
import {PERIOD, RETRIES, WAIT, accept, change, close, create, history, lastDue, locked, pool, setup, turn} from './store.mjs'
const SLOTS = +(process.env.SLOTS ?? 8), LIMIT = +(process.env.LIMIT ?? 60000), GROUP = 20000, commands = JSON.parse(process.env.COMMANDS ?? '{}'), sleep = ms => new Promise(r => setTimeout(r, ms))
process.umask(0o002)
const shell = (uid, command, env, stdio = 'ignore') => new Promise((ok, no) => {      // resolves when the shell itself runs, because Node.js reports a failed exec as an error
  const child = spawn('/bin/sh', ['-c', command], {stdio, detached: true, uid, gid: GROUP, env: {PATH: process.env.PATH, HOME: `/tmp/home-${uid}`, ...env}})
  child.on('error', no).on('spawn', () => ok(child))
})
const ended = child => new Promise(r => child.on('exit', (code, signal) => r(signal ?? code)))      // not 'close': that would wait for everyone who holds the output open
// ---- At the start: only a deployment in which the promises can hold
async function unsupported() {
  const others = readdirSync('/proc').filter(p => /^\d+$/.test(p) && +p !== process.pid && !(+p === 1 && process.ppid === 1))
  if (process.pid !== 1 && !(process.ppid === 1 && ['docker-init', 'tini'].includes(readFileSync('/proc/1/comm', 'utf8').trim()))) return 'the service has to be process 1 or started by the init of Docker'
  if (others.length) return 'other processes run in this container'
  try {      // a trial run shows with which rights commands really run
    const child = await shell(9999, 'cat /proc/self/status; id -G', {}, ['ignore', 'pipe', 'ignore']); let out = ''
    child.stdout.on('data', d => { out += d }); await new Promise(r => child.on('close', r))
    if (!/^Uid:\t9999\t9999\t9999\t9999$/m.test(out) || !/^20000$/m.test(out)) return 'commands do not get their own user'
    if (!/^CapPrm:\t0+$/m.test(out) || !/^CapAmb:\t0+$/m.test(out) || !/^NoNewPrivs:\t1$/m.test(out)) return 'commands could get more rights'
  } catch (e) { return `commands cannot be started as another user (${e.code})` }
}
const problem = await unsupported()
if (problem) { console.log('REFUSED: ' + problem); await sleep(200); process.exit(1) }
// ---- Clean-up: the only place that kills
const busy = new Set(), running = new Map(), unlaunched = new Map(), blocked = new Map(), queued = new Map(), later = new Map(), waiting = new Map(), spares = new Map()      // busy: until nothing is left. running: until the result is saved
let taken = 0
// Without any other process in the container, kill reports a failure, because there is nobody to end. A second kill with a process of its own shows whether signals work at all
const KILL = 'kill -9 -1 || { sleep 1 & kill -9 -1 && { wait; exit 0; }; exit 1; }'
// One call reaches every process of the user, also one that is just forking, and no other. It is prepared before the command starts, because a command can fill the process table.
// While it waits it belongs to root, so the command cannot end it. Then it only changes its user and its program, which needs no new process
const prepare = uid => new Promise((ok, no) => {
  const child = spawn('/bin/sh', ['-c', `read go && exec setpriv --reuid=${uid} --regid=${GROUP} --clear-groups /bin/sh -c "$0"`, KILL], {stdio: ['pipe', 'ignore', 'ignore'], detached: true, env: {PATH: process.env.PATH}})
  child.stdin.on('error', () => {}); child.on('error', no).on('spawn', () => ok(child))
})
const go = async uid => {
  let child = spares.get(uid); spares.delete(uid)
  if (!child || child.exitCode !== null || child.signalCode !== null) child = await prepare(uid)
  const end = ended(child); child.stdin.end('go\n'); return end
}
const kill = async uid => {      // true only if it really happened
  if (existsSync('/ledger/no-signals') && uid === first) return false
  try { return await go(uid) === 0 } catch { return false }
}
const left = uid => {      // the number of processes, or null if that cannot be found out. A dead process that nobody has collected yet does not count
  try {
    if (uid === first && existsSync('/ledger/no-list')) throw new Error('cannot be read')
    return readdirSync('/proc').filter(p => /^\d+$/.test(p)).filter(p => {
      try { const s = readFileSync(`/proc/${p}/status`, 'utf8'); return new RegExp(`^Uid:\\s+${uid}\\b`, 'm').test(s) && !(/^State:\s+Z/m.test(s) && /^Threads:\s+1$/m.test(s)) } catch (e) { if (['ENOENT', 'ESRCH'].includes(e.code)) return false; throw e }
    }).length
  } catch { return null }
}
let first      // the user of schedule s0, only for the experiment
const clean = async (id, uid, over) => {      // ends after a kill that happened, with the command ended and nothing left. The place is held until then
  const since = Date.now()
  for (;;) {
    const killed = await kill(uid), rest = left(uid)
    if (killed && over() && rest === 0) break
    if (!blocked.has(id) && Date.now() - since > 1000) blocked.set(id, {reason: !killed ? 'the processes of the last run could not be ended' : rest === null ? 'it could not be checked whether processes of the last run are left' : 'processes of the last run are still there', since})
    await sleep(blocked.has(id) ? 500 : 20)
  }
  blocked.delete(id); taken--; busy.delete(id)
}
// ---- Decisions
const PERMANENT = ['ENOENT', 'EACCES', 'E2BIG', 'ENOTDIR', 'ENOEXEC']
const decide = (id, recordOnly) => locked(id, async (run, sched) => {
  const begin = async due => { const attempt = randomUUID(); unlaunched.set(id, attempt); await run('insert into attempt(id, sched, due, begun) values($1, $2, $3, $4)', [attempt, id, due, sched.now]); return {id: attempt, due, uid: sched.uid} }
  const [open] = await run(`select due from occ where sched = $1 and state = 'open'`, [id])
  if (!open && recordOnly) return null
  if (!open) { const due = await accept(run, sched, queued.get(id)); return due && begin(due) }
  const [last] = await run('select * from attempt where sched = $1 and due = $2 order by n desc limit 1', [id, open.due])
  if (last.state === 'running' && last.id === unlaunched.get(id)) return sched.state === 'active' && !recordOnly ? {...last, uid: sched.uid} : null
  if (last.state === 'running') await run(`update attempt set state = 'interrupted' where id = $1`, [last.id])
  if (sched.state === 'deleted') return void await close(run, sched, open.due, 'deleted')
  if (sched.state === 'paused' || recordOnly) return null
  return last.state === 'failed' && sched.now < last.ended + WAIT ? null : begin(open.due)
})
const until = async work => { while (!(await work().then(() => true, () => false))) await sleep(200) }      // a known outcome is saved again until it is saved
const notStarted = (id, {id: attempt, due}, code) => locked(id, async (run, sched) => {
  if (id === 's0' && existsSync('/ledger/no-save')) throw new Error('not saved')      // only for the experiment
  const changed = await run(`update attempt set state = 'not started', why = $2 where id = $1 and state = 'running' returning id`, [attempt, code])
  if (changed.length) await close(run, sched, due, code)      // otherwise a deletion has closed it already
})
const save = (id, attempt, due, ok, at, why, code) => turn(id, async () => {      // in a turn, so that a deletion sees the command either as running or as saved
  await locked(id, async (run, sched) => {
    const changed = await run(`update attempt set state = $2, ended = $3, why = $4, code = $5 where id = $1 and state = 'running' returning id`, [attempt, ok ? 'success' : 'failed', at, why, code])
    if (!changed.length) return
    const [{failures}] = await run(`select count(*)::int failures from attempt where sched = $1 and due = $2 and state = 'failed'`, [id, due])
    if (ok || failures > RETRIES || sched.state === 'deleted') await close(run, sched, due, sched.state === 'deleted' ? 'deleted' : null)
  })
  if (id === 's0' && existsSync('/ledger/lose-reply')) throw new Error('reply lost')      // only for the experiment
  running.delete(id)
})
async function supervise(id, {id: attempt, due, uid}, child) {
  let limit = false, over = false
  const timer = setTimeout(() => { limit = true; clean(id, uid, () => over) }, LIMIT)      // starts with the command, and again with every attempt
  const end = await ended(child), at = Date.now()
  over = true; clearTimeout(timer)
  if (!limit) clean(id, uid, () => over)      // on its own: neither waits for the other
  const code = typeof end === 'string' ? end : `exit ${end}`, why = limit && end !== 0 ? 'time limit' : code
  await until(() => save(id, attempt, due, end === 0, at, why, code))
}
const start = (id, {due, uid}) => shell(uid, `echo "S ${due} $(date +%s%3N) $SCHEDULER_IDEMPOTENCY_KEY" >> /ledger/${id}; n=$(grep -c ^S /ledger/${id}); ${(commands[id] ?? commands.all).replace('#BIG', () => 'x'.repeat(200000))}`, {SCHEDULER_IDEMPOTENCY_KEY: `${id}/${new Date(due).toISOString()}`}, ['ignore', 'pipe', 'pipe']).then(child => { child.stdout.resume(); child.stderr.resume(); return child })      // what happens to the output is decided in Q10
const launch = id => turn(id, async () => {
  const next = await decide(id)
  queued.delete(id)      // it had its turn
  if (!next) { taken--; busy.delete(id); return }
  try {
    spares.set(next.uid, await prepare(next.uid))
    const child = await start(id, next)
    running.set(id, next.id); unlaunched.delete(id); waiting.delete(id)
    supervise(id, next, child)
  } catch (e) {
    spares.get(next.uid)?.stdin.end(); spares.delete(next.uid)
    if (PERMANENT.includes(e.code)) return {...next, code: e.code}
    waiting.set(id, e.code); throw e
  }
}).then(async failed => {      // can never be launched. The place is free at once, only the saving goes on
  if (!failed) return
  taken--
  await until(() => turn(id, () => notStarted(id, failed, failed.code)))
  waiting.delete(id); busy.delete(id)
}, () => { later.set(id, Date.now() + 1000); taken--; busy.delete(id) })
await setup()
http.createServer(async (q, r) => {
  const [, id, action] = q.url.split('/'), to = {pause: 'paused', resume: 'active', delete: 'deleted'}[action]
  try {
    if (action === 'create') { await create(id); r.end() } else if (to) { r.statusCode = await change(id, to, () => running.has(id), () => unlaunched.get(id)); if (to !== 'active') queued.delete(id); r.end() } else r.end(JSON.stringify({...await history(id), blocked: blocked.get(id) ?? null, noPlaceSince: queued.get(id) ?? null, waitingToStart: waiting.get(id) ?? null}))
  } catch (e) { r.statusCode = 503; r.end(e.message) }
}).listen(3000)
// Since when could this schedule run something? A retry since its planned time, a recovery since the interrupted attempt, otherwise since its first due time or the end of its last run
const since = s => s.owed ? (s.last === 'failed' ? s.ended + WAIT : s.begun) : Math.max(s.cursor + PERIOD, s.ended ?? 0)
for (;; await sleep(50)) {
  const {rows} = await pool.query(`select s.id, s.uid, s.cursor, s.state, l.state last, l.begun, l.ended, l.owed from sched s left join lateral (select a.state, a.begun, a.ended, o.state = 'open' owed from attempt a join occ o on a.sched = o.sched and a.due = o.due where a.sched = s.id order by a.n desc limit 1) l on true where s.state = 'active' or l.owed`).catch(() => ({rows: []}))
  first ??= rows.find(s => s.id === 's0')?.uid
  const idle = rows.filter(s => !busy.has(s.id) && !running.has(s.id)), now = Date.now()
  for (const {id, state, last} of idle) if (state === 'deleted' || (state === 'paused' && last === 'running' && !unlaunched.has(id))) { busy.add(id); turn(id, () => decide(id, true)).catch(() => {}).then(() => busy.delete(id)) }      // only the history, so it needs no place
  const ready = idle.filter(s => s.state === 'active' && now >= since(s) && now >= (later.get(s.id) ?? 0)).sort((a, b) => since(a) - since(b))
  for (const s of ready) {
    if (taken >= SLOTS) { if (!queued.has(s.id)) queued.set(s.id, now); continue }
    taken++      // a place first, then the decision, so that whatever waits can still be replaced by a newer due time
    busy.add(s.id); launch(s.id)
  }
}
