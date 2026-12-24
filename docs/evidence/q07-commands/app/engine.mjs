// Q07: the engine of Q06 with a user for each schedule, places, a time limit, and a clean-up that has to be confirmed.
import {spawn} from 'node:child_process'
import {randomUUID} from 'node:crypto'
import {existsSync, readFileSync, readdirSync} from 'node:fs'
import {RETRIES, WAIT, lastDue, serve, sleep} from './common.mjs'
import {accept, change, close, create, history, locked, pool, setup, turn} from './store.mjs'
const SLOTS = +(process.env.SLOTS ?? 8), LIMIT = +(process.env.LIMIT ?? 60000), commands = JSON.parse(process.env.COMMANDS)
const busy = new Set(), later = new Map(), waiting = new Map(), running = new Map(), unlaunched = new Map(), blocked = new Map(), served = new Map()      // busy: until nothing is left. running: until the result is saved
let taken = 0
const user = id => 20001 + +id.slice(1)
const as = (id, args, env) => new Promise((ok, no) => {      // resolves when the shell itself runs, because Node.js reports a failed exec as an error
  const child = spawn('/bin/sh', args, {stdio: 'ignore', detached: true, uid: user(id), gid: 20000, env: {PATH: process.env.PATH, ...env}})
  child.on('error', no).on('spawn', () => ok(child))
})
const ended = child => new Promise(r => child.on('exit', (code, signal) => r(signal ?? code)))
const start = (id, due) => as(id, ['-c', `umask 002; echo "S ${due} $(date +%s%3N)" >> /ledger/${id}; n=$(grep -c ^S /ledger/${id}); ${(commands[id] ?? commands.all).replace('#BIG', () => 'x'.repeat(200000))}`], {SCHEDULER_IDEMPOTENCY_KEY: `${id}/${new Date(due).toISOString()}`})
const kill = async id => {      // one call reaches every process of the user, also one that is just forking. True only if it really happened
  if (id === 's0' && existsSync('/ledger/no-signals')) return false
  try { return await ended(await as(id, ['-c', 'kill -9 -1'])) === 0 } catch { return false }
}
const left = id => {      // the number of processes, or null if that cannot be found out
  try {
    if (id === 's0' && existsSync('/ledger/no-list')) throw new Error('cannot be read')
    return readdirSync('/proc').filter(p => /^\d+$/.test(p)).filter(p => {
      try { return new RegExp(`^Uid:\\s+${user(id)}\\b`, 'm').test(readFileSync(`/proc/${p}/status`, 'utf8')) } catch (e) { if (['ENOENT', 'ESRCH'].includes(e.code)) return false; throw e }
    }).length
  } catch { return null }
}
const clean = async (id, over) => {      // the only place that kills. Ends after a kill that happened, with the command ended and nothing left. Blocked after a second
  const since = Date.now()
  let place = true
  for (;;) {
    const killed = await kill(id), rest = left(id)
    if (killed && over() && rest === 0) break
    if (!blocked.has(id) && Date.now() - since > 1000) { blocked.set(id, {reason: !killed ? 'the processes of the last run could not be ended' : rest === null ? 'it could not be checked whether processes of the last run are left' : 'processes of the last run are still there', since}) }
    if (place && blocked.has(id) && over()) { place = false; taken-- }      // only when the command itself has ended
    await sleep(blocked.has(id) ? 500 : 20)
  }
  blocked.delete(id)
  if (place) taken--
  busy.delete(id)
}
const decide = (id, recordOnly) => locked(id, async (run, sched) => {
  const begin = async due => { const attempt = randomUUID(); unlaunched.set(id, attempt); await run('insert into attempt(id, sched, due) values($1, $2, $3)', [attempt, id, due]); return {id: attempt, due} }
  const [open] = await run(`select due from occ where sched = $1 and state = 'open'`, [id])
  if (!open && recordOnly) return null
  if (!open) { const due = await accept(run, sched); return due && begin(due) }
  const [last] = await run('select * from attempt where sched = $1 and due = $2 order by n desc limit 1', [id, open.due])
  if (last.state === 'running' && last.id === unlaunched.get(id)) return sched.state === 'active' ? last : null
  if (last.state === 'running') await run(`update attempt set state = 'interrupted' where id = $1`, [last.id])
  if (sched.state === 'deleted') return void await close(run, sched, open.due, 'deleted')
  if (sched.state === 'paused' || recordOnly) return null      // someone may have resumed it meanwhile, but without a place nothing may start
  return last.state === 'failed' && sched.now < last.ended + WAIT ? null : begin(open.due)
})
const PERMANENT = ['ENOENT', 'EACCES', 'E2BIG', 'ENOTDIR', 'ENOEXEC']
const notStarted = (id, {id: attempt, due}, code) => locked(id, async (run, sched) => {
  await run(`update attempt set state = 'not started', why = $2 where id = $1`, [attempt, code])
  await close(run, sched, due, code)
})
const neverStarted = async (id, next, code) => {      // a known outcome is saved again until it is saved, and the launch is not repeated
  while (!(await turn(id, () => notStarted(id, next, code)).then(() => true, () => false))) await sleep(200)
  running.delete(id)
}
const save = (id, attempt, due, ok, at, why, code) => turn(id, async () => {      // in a turn, so that a deletion sees the command either as running or as saved
  await locked(id, async (run, sched) => {
    const changed = await run(`update attempt set state = $2, ended = $3, why = $4, code = $5 where id = $1 and state = 'running' returning id`, [attempt, ok ? 'success' : 'failed', at, why, code])
    if (!changed.length) return
    const [{failures}] = await run(`select count(*)::int failures from attempt where sched = $1 and due = $2 and state = 'failed'`, [id, due])
    if (ok || failures > RETRIES || sched.state === 'deleted') await close(run, sched, due, sched.state === 'deleted' ? 'deleted' : null)
  })
  if (id === 's0' && existsSync('/ledger/lose-reply')) throw new Error('reply lost')      // only for the experiment: saved, but the service does not know it
  running.delete(id)
})
async function supervise(id, {id: attempt, due}, child) {
  let limit = false, over = false
  const timer = setTimeout(() => { limit = true; clean(id, () => over) }, LIMIT)      // no request first: a crash of the service gives no notice either
  const end = await ended(child), at = Date.now()
  over = true; clearTimeout(timer)
  if (!limit) clean(id, () => over)      // on its own: the result does not wait for the clean-up, and the clean-up does not wait for the result
  const code = typeof end === 'string' ? end : `exit ${end}`, why = limit && end !== 0 ? 'time limit' : code
  while (!(await save(id, attempt, due, end === 0, at, why, code).then(() => true, () => false))) await sleep(200)
}
await setup()
serve({create, change: (id, to) => change(id, to, () => running.has(id), () => unlaunched.get(id)), history: async id => ({...await history(id), blocked: blocked.get(id) ?? null, waiting: waiting.get(id) ?? null})})
for (;; await sleep(50)) {
  const {rows} = await pool.query(`select s.id, s.cursor, s.state, l.state last, l.ended from sched s left join lateral (select a.state, a.ended from occ o join attempt a on a.sched = o.sched and a.due = o.due where o.sched = s.id and o.state = 'open' order by a.n desc limit 1) l on true where s.state = 'active' or (s.state = 'deleted' and l.state is not null) or (s.state = 'paused' and l.state = 'running')`).catch(() => ({rows: []}))
  const idle = rows.filter(s => !busy.has(s.id) && !running.has(s.id))
  for (const {id, state} of idle) if (state === 'deleted' || (state === 'paused' && !unlaunched.has(id))) { busy.add(id); turn(id, () => decide(id, true)).catch(() => {}).then(() => busy.delete(id)) }      // only the history, so it needs no place
  const ready = idle.filter(s => s.state === 'active' && Date.now() >= (later.get(s.id) ?? 0) && ((s.last ? s.last !== 'failed' || Date.now() >= s.ended + WAIT : lastDue(Date.now()) > s.cursor)))
  ready.sort((a, b) => !!b.last - !!a.last || (served.get(a.id) ?? 0) - (served.get(b.id) ?? 0))
  for (const {id} of ready) {
    if (taken >= SLOTS) break
    taken++      // a place first, then the decision, so that whatever waits can still be replaced by a newer due time
    busy.add(id)
    turn(id, async () => {
      const next = await decide(id)
      if (!next) { taken--; busy.delete(id); return }
      const child = await start(id, next.due).catch(async e => { if (PERMANENT.includes(e.code)) { running.set(id, next.id); unlaunched.delete(id); neverStarted(id, next, e.code) } else waiting.set(id, {reason: e.code, since: waiting.get(id)?.since ?? Date.now()}); throw e })
      waiting.delete(id)
      running.set(id, next.id); served.set(id, Date.now()); unlaunched.delete(id)
      supervise(id, next, child)
    }).catch(() => { later.set(id, Date.now() + 1000); taken--; busy.delete(id) })      // for example no resources: again in a second, without a place meanwhile
  }
}
