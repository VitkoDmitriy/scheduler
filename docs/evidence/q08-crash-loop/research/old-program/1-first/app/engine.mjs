// Q07: a throwaway prototype. A due time is accepted at once, an attempt is created when there is a place, and the one who has waited longest goes first.
import http from 'node:http'
import {spawn} from 'node:child_process'
import {randomUUID} from 'node:crypto'
import {existsSync, readFileSync, readdirSync} from 'node:fs'
import {PERIOD, RETRIES, WAIT, accept, change, close, create, history, lastDue, locked, pool, setup, turn} from './store.mjs'
const SLOTS = +(process.env.SLOTS ?? 8), LIMIT = +(process.env.LIMIT ?? 60000), GROUP = 20000, PROCESSES = +(process.env.PROCESSES ?? 512), commands = JSON.parse(process.env.COMMANDS ?? '{}'), sleep = ms => new Promise(r => setTimeout(r, ms))
process.umask(0o002)
const shell = (uid, command, env, stdio = 'ignore', limit = true) => new Promise((ok, no) => {      // resolves when the shell itself runs, because Node.js reports a failed exec as an error
  const child = spawn('/bin/sh', limit ? ['-c', `ulimit -p ${PROCESSES} && exec /bin/sh -c "$1"`, 'sh', command] : ['-c', command], {stdio, detached: true, uid, gid: GROUP, env: {PATH: process.env.PATH, HOME: `/tmp/home-${uid}`, ...env}})
  child.on('error', no).on('spawn', () => ok(child))
})
const ended = child => new Promise(r => child.on('exit', (code, signal) => r(signal ?? code)))      // not 'close': that would wait for everyone who holds the output open
// ---- At the start: only a deployment in which the promises can hold
async function unsupported() {
  const others = readdirSync('/proc').filter(p => /^\d+$/.test(p) && +p !== process.pid && !(+p === 1 && process.ppid === 1))
  if (process.pid !== 1 && !(process.ppid === 1 && ['docker-init', 'tini'].includes(readFileSync('/proc/1/comm', 'utf8').trim()))) return 'the service has to be process 1 or started by the init of Docker'
  if (others.length) return 'other processes run in this container'
  let room = 'unknown'; const needed = SLOTS * PROCESSES + 100; try { room = readFileSync('/sys/fs/cgroup/pids.max', 'utf8').trim() } catch {}
  if (room !== 'max' && !(+room >= needed)) return `the container has room for ${room} processes, ${needed} are needed`
  try {      // the highest number of the range must be possible too, which is not certain with remapped users. A trial run shows with which rights commands really run
    const child = await shell(59999, 'cat /proc/self/status /proc/self/limits; id -G', {}, ['ignore', 'pipe', 'ignore']); let out = ''
    child.stdout.on('data', d => { out += d }); await new Promise(r => child.on('close', r))
    if (!/^Uid:\t59999\t59999\t59999\t59999$/m.test(out) || !/^20000$/m.test(out)) return 'commands do not get their own user'
    if (!/^CapPrm:\t0+$/m.test(out) || !/^CapAmb:\t0+$/m.test(out) || !/^NoNewPrivs:\t1$/m.test(out)) return 'commands could get more rights'
    if (/^Max processes +unlimited/m.test(out)) return 'the number of processes of a command is not limited'
  } catch (e) { return `commands cannot be started as another user (${e.code})` }
}
const problem = await unsupported()
if (problem) { console.log('REFUSED: ' + problem); await sleep(200); process.exit(1) }
// ---- Clean-up: the only place that kills
const busy = new Set(), running = new Map(), unlaunched = new Map(), blocked = new Map(), deciding = new Set(), cleaning = new Set(), later = new Map(), waiting = new Map()      // busy: until nothing is left. running: until the result is saved
let taken = 0
// Without any other process in the container, kill reports a failure, because there is nobody to end. A second kill with a process of its own shows whether signals work at all
const KILL = 'kill -9 -1 || { sleep 1 & kill -9 -1 && { wait; exit 0; }; exit 1; }'
// One call reaches every process of the user, also one that is just forking, and no other. Commands can only have a limited number of processes, so there is room for it. The limit does not apply to the clean-up itself, because Linux counts it over all containers
const kill = async uid => {      // true only if it really happened
  if (existsSync('/ledger/no-signals') && uid === first) return false
  try { return await ended(await shell(uid, KILL, {}, 'ignore', false)) === 0 } catch { return false }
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
const clean = async (id, uid, over, answer = () => {}) => {      // ends after a kill that happened, with the command ended and nothing left. The place is held until then
  const since = Date.now(); cleaning.add(id)
  for (;;) {
    const inTime = !over(), killed = await kill(uid), rest = left(uid)
    if (killed || over()) answer(killed && inTime)      // was it this kill that ended the command?
    if (killed && over() && rest === 0) break
    if (!blocked.has(id) && Date.now() - since > 1000) blocked.set(id, {reason: !killed ? 'the processes of the last run could not be ended' : rest === null ? 'it could not be checked whether processes of the last run are left' : 'processes of the last run are still there', since})
    await sleep(blocked.has(id) ? 500 : 20)
  }
  blocked.delete(id); cleaning.delete(id); taken--; busy.delete(id)
}
// ---- Decisions
const PERMANENT = ['ENOENT', 'EACCES', 'E2BIG', 'ENOTDIR', 'ENOEXEC']
// how: 'accept' takes responsibility for the latest due time and nothing more, 'record' only updates the history, 'launch' also creates an attempt, because there is a place
const decide = (id, how) => locked(id, async (run, sched) => {
  let [open] = await run(`select due from occ where sched = $1 and state = 'open'`, [id])
  if (!open && how !== 'record') { const due = await accept(run, sched); if (due) open = {due} }
  if (!open || how === 'accept') return null
  const [last] = await run('select * from attempt where sched = $1 and due = $2 order by n desc limit 1', [id, open.due])      // none: accepted, and still waiting for its first attempt
  if (last?.state === 'running' && last.id === unlaunched.get(id)) return sched.state === 'active' && how === 'launch' ? {...last, uid: sched.uid} : null
  if (last?.state === 'running') await run(`update attempt set state = 'interrupted' where id = $1`, [last.id])
  if (sched.state === 'deleted') return void await close(run, sched, open.due, 'deleted')
  if (sched.state === 'paused' || how !== 'launch' || (last?.state === 'failed' && sched.now < last.ended + WAIT)) return null
  const attempt = randomUUID(); unlaunched.set(id, attempt)
  await run('insert into attempt(id, sched, due, begun, lim) values($1, $2, $3, $4, $5)', [attempt, id, open.due, sched.now, LIMIT])
  return {id: attempt, due: open.due, uid: sched.uid}
})
const until = async work => { while (!(await work().then(() => true, () => false))) await sleep(200) }      // a known outcome is saved again until it is saved
const notStarted = (id, {id: attempt, due}, code) => locked(id, async (run, sched) => {
  if (id === 's0' && existsSync('/ledger/no-save')) throw new Error('not saved')      // only for the experiment
  const changed = await run(`update attempt set state = 'not started', why = $2, ended = $3 where id = $1 and state = 'running' returning id`, [attempt, code, sched.now])
  if (changed.length) await close(run, sched, due, code)      // otherwise a deletion has closed it already
})
const save = (id, attempt, due, ok, at, why, code, ran) => turn(id, async () => {      // in a turn, so that a deletion sees the command either as running or as saved
  await locked(id, async (run, sched) => {
    const changed = await run(`update attempt set state = $2, ended = $3, why = $4, code = $5, ran = $6 where id = $1 and state = 'running' returning id`, [attempt, ok ? 'success' : 'failed', at, why, code, ran])
    if (!changed.length) return
    const [{failures}] = await run(`select count(*)::int failures from attempt where sched = $1 and due = $2 and state = 'failed'`, [id, due])
    if (ok || failures > RETRIES || sched.state === 'deleted') await close(run, sched, due, sched.state === 'deleted' ? 'deleted' : null)
  })
  if (id === 's0' && existsSync('/ledger/lose-reply')) throw new Error('reply lost')      // only for the experiment
  running.delete(id)
})
// The command can have ended although nobody told us yet, for example while the service was busy
const dead = pid => { try { return /^State:\s+Z/m.test(readFileSync(`/proc/${pid}/status`, 'utf8')) } catch { return true } }
async function supervise(id, {id: attempt, due, uid}, child) {
  let limit = null, over = false; const t = performance.now()
  const timer = setTimeout(() => { const alive = !over && !dead(child.pid); limit = new Promise(answer => clean(id, uid, () => over, killed => answer(killed && alive))) }, LIMIT)      // starts with the command, and again with every attempt
  const end = await ended(child), at = Date.now(), ran = Math.round(performance.now() - t)
  over = true; clearTimeout(timer)
  if (!limit) clean(id, uid, () => over)      // on its own: neither waits for the other
  const code = typeof end === 'string' ? end : `exit ${end}`, why = end === 'SIGKILL' && limit && await limit ? 'time limit' : code      // the signal alone proves nothing. The limit was reached, and the service knows that its own kill happened
  await until(() => save(id, attempt, due, end === 0, at, why, code, ran))
}
const start = (id, {due, uid}) => shell(uid, `echo "S ${due} $(date +%s%3N) $SCHEDULER_IDEMPOTENCY_KEY $SCHEDULER_DUE_TIME" >> /ledger/${id}; n=$(grep -c ^S /ledger/${id}); ${(commands[id] ?? commands.all).replace('#BIG', () => 'x'.repeat(200000))}`, {SCHEDULER_IDEMPOTENCY_KEY: `${id}/${new Date(due).toISOString()}`, SCHEDULER_DUE_TIME: new Date(due).toISOString()}, ['ignore', 'pipe', 'pipe']).then(child => { child.stdout.resume(); child.stderr.resume(); return child })      // what happens to the output is decided in Q10
// What an unfinished occurrence waits for. Worked out when someone asks, from what is saved and from what the service knows at that moment
const shown = async id => {
  const h = await history(id), open = h.occurrences?.find(o => o.state === 'open'); if (!open) return {...h, waiting: null}
  const tries = h.attempts.filter(a => a.due === open.due), last = tries.at(-1), starting = last?.state === 'running' && last.attempt === unlaunched.get(id), before = starting ? tries.at(-2) : last      // an attempt that could not be launched yet does not change why it is there
  if (running.has(id)) return {...h, waiting: null}
  return {...h, waiting: {due: open.due, next: !before ? 'first attempt' : before.state === 'failed' ? 'retry' : 'recovery', planned: before?.state === 'failed' ? before.ended + WAIT : null,
    because: h.state === 'paused' ? 'paused' : waiting.has(id) ? `cannot be started: ${waiting.get(id)}` : last?.state === 'failed' && Date.now() < last.ended + WAIT ? 'planned time not reached' : cleaning.has(id) ? 'last run not cleaned up' : 'no place'}}
}
const launch = id => turn(id, async () => {
  const next = await decide(id, 'launch')
  if (!next) { taken--; busy.delete(id); return }
  try {
    if (id === 's0' && existsSync('/ledger/no-room')) throw Object.assign(new Error('no room'), {code: 'EAGAIN'})      // only for the experiment
    const child = await start(id, next)
    running.set(id, next.id); unlaunched.delete(id); waiting.delete(id)
    supervise(id, next, child)
    if (id === 's0' && existsSync('/ledger/slow')) setTimeout(() => setImmediate(() => { const t = Date.now(); while (Date.now() - t < 1000); }), 1500)      // only for the experiment: the service is busy for a second
  } catch (e) {
    if (PERMANENT.includes(e.code)) return {...next, code: e.code}
    waiting.set(id, e.code); throw e
  }
}).then(async failed => {      // can never be launched. The place is free at once, only the saving goes on
  if (!failed) return
  taken--
  await until(() => turn(id, () => notStarted(id, failed, failed.code)))
  waiting.delete(id); busy.delete(id)
}, () => { later.set(id, Date.now() + 1000); taken--; busy.delete(id) })
while (!(await setup().then(() => true, () => false))) { console.log('waiting for the database'); await sleep(200) }
http.createServer(async (q, r) => {
  const [, id, action] = q.url.split('/'), to = {pause: 'paused', resume: 'active', delete: 'deleted'}[action]
  try {
    if (!id) return r.end(JSON.stringify({places: SLOTS, taken, blocked: [...blocked].map(([id, b]) => ({id, ...b})), waitingToStart: [...waiting]}))
    if (action === 'create') { await create(id); r.end() } else if (to) { r.statusCode = await change(id, to, () => running.has(id), () => unlaunched.get(id)); r.end() } else r.end(JSON.stringify({...await shown(id), blocked: blocked.get(id) ?? null, waitingToStart: waiting.get(id) ?? null}))
  } catch (e) { r.statusCode = 503; r.end(e.message) }
}).listen(3000)
// Since when could this schedule run something? A retry since its planned time, a recovery since the interrupted attempt, otherwise since its due time or the end of its last run
const since = s => s.attempted ? (s.last === 'failed' ? s.ended + WAIT : s.begun) : Math.max(s.owed ?? s.cursor + PERIOD, s.ended ?? 0)
const only = (id, how) => { deciding.add(id); turn(id, () => decide(id, how)).catch(() => {}).then(() => deciding.delete(id)) }      // needs no place
for (;; await sleep(50)) {
  const {rows} = await pool.query(`select s.id, s.uid, s.cursor, s.state, o.due owed, l.due = o.due attempted, l.state last, l.begun, l.ended from sched s left join lateral (select due from occ where sched = s.id and state = 'open') o on true left join lateral (select * from attempt where sched = s.id order by n desc limit 1) l on true where s.state = 'active' or o.due is not null`).catch(() => ({rows: []}))
  first ??= rows.find(s => s.id === 's0')?.uid
  const now = Date.now(), free = rows.filter(s => !running.has(s.id) && !deciding.has(s.id)), idle = free.filter(s => !busy.has(s.id))
  for (const {id, state, last} of idle) if (state === 'deleted' || (last === 'running' && !unlaunched.has(id))) only(id, 'record')      // an interruption is recorded at once, also without a place
  const ready = idle.filter(s => s.state === 'active' && now >= since(s) && now >= (later.get(s.id) ?? 0)).sort((a, b) => since(a) - since(b))
  for (const s of ready) if (taken < SLOTS) { taken++; busy.add(s.id); launch(s.id) }
  for (const s of free) if (s.state === 'active' && !s.owed && now >= s.cursor + PERIOD && (cleaning.has(s.id) || !busy.has(s.id))) only(s.id, 'accept')      // no place, or the last run is still being cleaned up. Accepting is not optional
}
