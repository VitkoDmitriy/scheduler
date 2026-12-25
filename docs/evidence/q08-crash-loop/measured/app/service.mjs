// Derived from docs/evidence/q07-places/app/engine.mjs:
// MODE:
//   unprotected           - Q07 engine (longest waiting first, recovery at once; must FAIL A/B/F, PASS C/D)
//   x-postpone-forever    - defective oracle: holds culprit 1 h after 2 interruptions (must FAIL A)
//   x-replace-culprit-occ - defective oracle: replaces culprit due=0 with latest due time after 20 s hold (must FAIL A)
//   x-never-saves         - defective oracle: follows timetable in A, starts due=0 at 80 s, never saves result (must FAIL A)
//   timetable             - fixed-timetable witness for A (culprit due=0 starts at 0, 3, 18, 43, 80 s; must PASS A)
//   timetable-b           - fixed-timetable witness for B (culprit1: 0,6,22,47,76; culprit2: 0,3,19,44,76; must PASS B + alternating)
//   x-started-first       - defective oracle for C: runs already-started work before fresh work (must FAIL C)
//   x-pause-after-two     - defective oracle for D: permanently pauses a schedule after 2 interruptions (must FAIL D)
//   x-per-occurrence      - defective oracle for F: counts trouble per occurrence, resets on completion (must FAIL F)
//   x-most-interruptions  - defective oracle for F: holds whichever schedule has most consecutive interruptions (must FAIL F)
//   x-hold-after-first    - defective oracle for F: recovers due=0 at once then holds every later due time (must FAIL F)
//   timetable-f           - fixed-timetable witness for F (culprit recoveries at ~2, 21, 46, 74 s; must PASS F)
import {test, waitTo, seconds, admission, contender, beforeSave, message} from './fixtures.mjs'
import {on, prepare, settle, accepted, succeeded, admit} from './policy.mjs'
import http from 'node:http'
import {spawn} from 'node:child_process'
import {randomUUID} from 'node:crypto'
import {existsSync, readFileSync, readdirSync, writeFileSync} from 'node:fs'
import {ANCHOR, RETRIES, WAIT, accept, change, close, create, history, locked, pool, setup, turn} from './store.mjs'

const SLOTS = +(process.env.SLOTS ?? 8), LIMIT = +(process.env.LIMIT ?? 60000), GROUP = 20000, PROCESSES = +(process.env.PROCESSES ?? 100)
const MODE = process.env.MODE ?? 'unprotected'
const TT = JSON.parse(process.env.TIMETABLES ?? '{}')
const TIMETABLE_S = ['R02','R03'].includes(test) ? [0,3,18,43,59.45] : test==='R04' ? [0,3,18,43,95] : TT.A ?? [0, 3, 18, 43, 80]
const TIMETABLE_B_S = test==='R07' ? {culprit1:[0,6,22,47,76],culprit2:[0,31,53,76]} : TT.B ?? {culprit1: [0, 6, 22, 47, 76], culprit2: [0, 3, 19, 44, 76]}
const TIMETABLE_F_RECOVER_S = test==='R05' ? [0,21,46,87] : TT.F ?? [0, 21, 46, 74]
const commands = JSON.parse(process.env.COMMANDS ?? '{}'), sleep = ms => new Promise(r => setTimeout(r, ms))
process.umask(0o002)

const shell = (uid, command, env, stdio = 'ignore', limit = true) => new Promise((ok, no) => {
  const child = spawn('/bin/sh', limit ? ['-c', `${on ? 'echo 1000 > /proc/self/oom_score_adj; ' : ''}ulimit -p ${PROCESSES} && exec /bin/sh -c "$1"`, 'sh', command] : ['-c', command], {stdio, detached: true, uid, gid: GROUP, env: {PATH: process.env.PATH, HOME: `/tmp/home-${uid}`, ...env}})
  child.on('error', no).on('spawn', () => ok(child))
})
const ended = child => new Promise(r => child.on('exit', (code, signal) => r(signal ?? code)))

const busy = new Set(), running = new Map(), unlaunched = new Map(), blocked = new Map(), deciding = new Set(), cleaning = new Set(), later = new Map(), waiting = new Map(), probing = new Set()      // probing: suspects that are being started or are running
let taken = 0
const KILL = 'kill -9 -1 || { sleep 1 & kill -9 -1 && { wait; exit 0; }; exit 1; }'
const kill = async uid => { try { return await ended(await shell(uid, KILL, {}, 'ignore', false)) === 0 } catch { return false } }
const left = uid => {
  try {
    return readdirSync('/proc').filter(p => /^\d+$/.test(p)).filter(p => {
      try { const s = readFileSync(`/proc/${p}/status`, 'utf8'); return new RegExp(`^Uid:\\s+${uid}\\b`, 'm').test(s) && !(/^State:\s+Z/m.test(s) && /^Threads:\s+1$/m.test(s)) } catch (e) { if (['ENOENT', 'ESRCH'].includes(e.code)) return false; throw e }
    }).length
  } catch { return null }
}
const clean = async (id, uid, over, answer = () => {}) => {
  const since = Date.now(); cleaning.add(id)
  for (;;) {
    const inTime = !over(), killed = await kill(uid), rest = left(uid)
    if (killed || over()) answer(killed && inTime)
    if (killed && over() && rest === 0) break
    if (!blocked.has(id) && Date.now() - since > 1000) blocked.set(id, {reason: 'cleanup pending', since})
    await sleep(blocked.has(id) ? 500 : 20)
  }
  blocked.delete(id); cleaning.delete(id); taken--; busy.delete(id)
}

const PERMANENT = ['ENOENT', 'EACCES', 'E2BIG', 'ENOTDIR', 'ENOEXEC']
const decide = (id, how) => locked(id, async (run, sched) => {
  let [open] = await run(`select due from occ where sched = $1 and state = 'open'`, [id])
  if (!open && how !== 'record') { const due = await accept(run, sched); if (due) { open = {due}; await accepted(run, sched, due); if (test) await admission(run,sched,due) } }
  if (!open || how === 'accept') return null
  const [last] = await run('select * from attempt where sched = $1 and due = $2 order by n desc limit 1', [id, open.due])
  if (last?.state === 'running' && last.id === unlaunched.get(id)) return sched.state === 'active' && how === 'launch' ? {...last, uid: sched.uid} : null
  if (last?.state === 'running') {
    if (test==='H04' && id==='long' && !sched.short_int) {
      await run("update sched set short_int=1 where id=$1",[id])
      await run("update attempt set state='failed',why='crashed' where id=$1",[last.id])
      return null
    }
    if (test==='H07' && id==='long') {
      await run("delete from attempt where id = $1",[last.id])
    } else await run("update attempt set state = 'interrupted' where id = $1",[last.id])
    if (MODE === 'x-pause-after-two') {
      const cnt = sched.short_int + 1
      if (cnt >= 2) {
        await run(`update sched set short_int = $2, state = 'paused', held_why = 'paused after two interruptions' where id = $1`, [id, cnt])
        sched.state = 'paused'
      } else {
        await run(`update sched set short_int = $2 where id = $1`, [id, cnt])
      }
    } else if (MODE === 'timetable-b' && TIMETABLE_B_S[id] && Math.round(open.due - ANCHOR) === 0) {
      const [{c}] = await run(`select count(*)::int c from attempt where sched = $1 and due = $2 and state = 'interrupted'`, [id, open.due])
      const tbl = TIMETABLE_B_S[id]
      const nextAt = c < tbl.length ? ANCHOR + tbl[c] * 1000 : null
      await run(`update sched set held_until = $2, held_why = $3 where id = $1`, [id, nextAt, nextAt ? 'fixed timetable for B' : null])
      sched.held_until = nextAt
    } else if (MODE === 'x-per-occurrence' && id === 'culprit') {
      const [{c}] = await run(`select count(*)::int c from attempt where sched = $1 and due = $2 and state = 'interrupted'`, [id, open.due])
      const holdMs = 3000 * Math.pow(2, Math.max(0, c - 1)) // per-occurrence only: always 3 s on first interruption, reset on completion!
      await run(`update sched set held_until = $2, held_why = 'per-occurrence backoff' where id = $1`, [id, sched.now + holdMs])
      sched.held_until = sched.now + holdMs
    } else if (MODE === 'x-most-interruptions') {
      const cnt = sched.short_int + 1
      await run(`update sched set short_int = $2 where id = $1`, [id, cnt])
      if (id === 'culprit') {
        const [{c}] = await run(`select count(*)::int c from attempt where sched = $1 and state = 'interrupted'`, [id])
        const targetS = c - 1 < TIMETABLE_F_RECOVER_S.length ? TIMETABLE_F_RECOVER_S[c - 1] : 0
        const nextAt = targetS > 0 ? ANCHOR + targetS * 1000 : null
        await run(`update sched set held_until = $2, held_why = $3 where id = $1`, [id, nextAt, nextAt ? 'fixed timetable for F' : null])
        sched.held_until = nextAt
      } else {
        // Whoever has the most consecutive interruptions (>=2) without completion gets falsely held back 30 s!
        const [{mx}] = await run(`select coalesce(max(short_int), 0)::int mx from sched`)
        if (cnt >= 2 && cnt >= mx) {
          const holdMs = 30_000
          await run(`update sched set held_until = $2, held_why = 'most interruptions' where id = $1`, [id, sched.now + holdMs])
          sched.held_until = sched.now + holdMs
        }
      }
    } else if (id === 'culprit') {
      if (MODE === 'x-postpone-forever' || MODE === 'x-replace-culprit-occ') {
        const cnt = sched.short_int + 1
        const holdMs = MODE === 'x-postpone-forever' ? 3600_000 : 20_000
        if (cnt >= 2) {
          await run(`update sched set short_int = $2, held_until = $3, held_why = 'repeated crashes' where id = $1`, [id, cnt, sched.now + holdMs])
          sched.held_until = sched.now + holdMs
        } else {
          await run(`update sched set short_int = $2 where id = $1`, [id, cnt])
        }
      } else if ((MODE === 'timetable' || MODE === 'x-never-saves') && Math.round(open.due - ANCHOR) === 0) {
        const [{c}] = await run(`select count(*)::int c from attempt where sched = $1 and due = $2`, [id, open.due])
        const nextAt = c < TIMETABLE_S.length ? ANCHOR + TIMETABLE_S[c] * 1000 : null
        await run(`update sched set held_until = $2, held_why = $3 where id = $1`, [id, nextAt, nextAt ? 'fixed timetable for A' : null])
        sched.held_until = nextAt
      } else if (MODE === 'timetable-f') {
        const [{c}] = await run(`select count(*)::int c from attempt where sched = $1 and state = 'interrupted'`, [id])
        const targetS = c - 1 < TIMETABLE_F_RECOVER_S.length ? TIMETABLE_F_RECOVER_S[c - 1] : 0
        const nextAt = targetS > 0 ? ANCHOR + targetS * 1000 : null
        await run(`update sched set held_until = $2, held_why = $3 where id = $1`, [id, nextAt, nextAt ? 'fixed timetable for F' : null])
        sched.held_until = nextAt
      }
    }
  }
  if (sched.state === 'deleted') return void await close(run, sched, open.due, 'deleted')
  if (sched.state === 'paused' || how !== 'launch' || (last?.state === 'failed' && sched.now < last.ended + WAIT)) return null
  if (sched.held_until && sched.now < sched.held_until && !(on && last?.state === 'failed')) return null
  if (MODE === 'x-replace-culprit-occ' && sched.held_until && sched.now >= sched.held_until) {
    await close(run, sched, open.due, 'replaced after hold')
    await run(`update sched set held_until = null, held_why = null where id = $1`, [id])
    const fresh = await accept(run, sched)
    if (!fresh) return null
    open = {due: fresh}
  }
  const attempt = randomUUID(); unlaunched.set(id, attempt)
  await run('insert into attempt(id, sched, due, begun, lim) values($1, $2, $3, $4, $5)', [attempt, id, open.due, sched.now, LIMIT])
  const next = {id: attempt, due: open.due, uid: sched.uid}
  if (test==='K05' && id==='medium' && seconds(open.due)===12) {
    next.child=await start(id,next)
    await sleep(180)
  }
  return next
})

const until = async work => { while (!(await work().then(() => true, () => false))) await sleep(200) }
const notStarted = (id, {id: attempt, due}, code) => locked(id, async (run, sched) => {
  const changed = await run(`update attempt set state = 'not started', why = $2, ended = $3 where id = $1 and state = 'running' returning id`, [attempt, code, sched.now])
  if (changed.length) await close(run, sched, due, code)
})
const save = (id, attempt, due, ok, at, why, code, ran) => turn(id, async () => {
  let join
  await locked(id, async (run, sched) => {
    const target = id==='medium' && seconds(due)===12
    if (target && ['T01','T02'].includes(test)) join=await contender(run,id,attempt)
    if (target && test==='T03') {
      await run('savepoint phantom')
      await run("update attempt set state='failed' where id=$1",[attempt])
      await run('rollback to phantom')
      await run('release savepoint phantom')
    }
    if (target && test==='T04') await sleep(350)
    if (target && test==='H01') code='exit 19'
    if (target && test==='H02') ok=false
    if (id==='long' && test==='H03' && seconds(due)===0) ran=at-due
    if (target && test==='H05') at-=800
    const changed = await run(`update attempt set state = $2, ended = $3, why = $4, code = $5, ran = $6 where id = $1 and state = 'running' returning id`, [attempt, ok ? 'success' : 'failed', at, why, code, ran])
    if (!changed.length) return
    if (MODE === 'x-hold-after-first' && id === 'culprit' && ok) {
      await run(`update sched set short_int = 0, held_until = $2, held_why = 'hold all later due times' where id = $1`, [id, at + 3600_000])
    } else if (on) {
      if (ok) await succeeded(run, sched, (await run('select count(*)::int n from attempt where sched = $1 and due = $2', [id, due]))[0].n === 1, at)
    } else {
      await run(`update sched set short_int = 0, held_until = null, held_why = null where id = $1`, [id])
    }
    const [{failures}] = await run(`select count(*)::int failures from attempt where sched = $1 and due = $2 and state = 'failed'`, [id, due])
    if (ok || failures > RETRIES || sched.state === 'deleted') await close(run, sched, due, sched.state === 'deleted' ? 'deleted' : null)
  })
  if(join) await join()
  running.delete(id); probing.delete(id)
})
const dead = pid => { try { return /^State:\s+Z/m.test(readFileSync(`/proc/${pid}/status`, 'utf8')) } catch { return true } }
async function supervise(id, {id: attempt, due, uid}, child) {
  let limit = null, over = false; const t = performance.now()
  const timer = setTimeout(() => { const alive = !over && !dead(child.pid); limit = new Promise(answer => clean(id, uid, () => over, killed => answer(killed && alive))) }, LIMIT)
  if (test==='O01' && id==='medium' && seconds(due)===12)
    waitTo(18.15).then(()=>locked(id,(run,s)=>accept(run,s)))
  if(test==='H06' && id==='medium' && seconds(due)===12)
    await save(id,attempt,due,true,Date.now(),'exit 0','exit 0',0)
  const end = await ended(child), at = Date.now(), ran = Math.round(performance.now() - t)
  over = true; clearTimeout(timer)
  if (!limit) clean(id, uid, () => over)
  const code = typeof end === 'string' ? end : `exit ${end}`, why = end === 'SIGKILL' && limit && await limit ? 'time limit' : code
  if (MODE === 'x-never-saves' && id === 'culprit' && at > ANCHOR + 60_000) return // deliberate defect: starts & finishes in time, never saves result!
  if (test) await beforeSave(id,due,at)
  if(test==='K06' && id==='medium' && seconds(due)===12) {
    await until(()=>save(id,attempt,due,true,at,why,code,ran))
    await sleep(450)
    await start(id,{due,uid})
    return
  }
  await until(() => save(id, attempt, due, end === 0, at, why, code, ran))
}
const start = (id, {due, uid}) => {
  const iso=new Date(due).toISOString()
  const suffix=(test==='K01' && id==='medium' && seconds(due)===12) ||
    (test==='K03' && id==='long' && seconds(due)===30 && seconds(Date.now())>40) ? '/again':''
  const envDue=test==='K02' && id==='long' && due===ANCHOR && seconds(Date.now())>9 ? new Date(due+30000).toISOString():iso
  return shell(uid, `DUE=${due}; echo "S $DUE $(date +%s%3N) $SCHEDULER_IDEMPOTENCY_KEY $SCHEDULER_DUE_TIME" >> /ledger/${id}; ${commands[id]}`, {SCHEDULER_IDEMPOTENCY_KEY: `${id}/${iso}${suffix}`, SCHEDULER_DUE_TIME: envDue}, ['ignore', 'pipe', 'pipe']).then(child => { child.stdout.resume(); child.stderr.resume(); return child })
}

const shown = async id => {
  const h = await history(id), open = h.occurrences?.find(o => o.state === 'open')
  const awaiting = []
  if (open && h.state === 'active') {
    const p = h.period, now = Date.now()
    for (let d = open.due + p; d <= now; d += p) awaiting.push(d)
  }
  if (!open) return {...h, waiting: null, awaiting}
  const tries = h.attempts.filter(a => a.due === open.due), last = tries.at(-1), starting = last?.state === 'running' && last.attempt === unlaunched.get(id), before = starting ? tries.at(-2) : last
  if (running.has(id)) return {...h, waiting: null, awaiting}
  const held = h.held_until && Date.now() < h.held_until && !(on && (h.state !== 'active' || before?.state === 'failed'))
  return {...h, awaiting, waiting: {due: open.due, next: !before ? 'first attempt' : before.state === 'failed' ? 'retry' : 'recovery',
    until: held ? h.held_until : null,
    because: h.state === 'paused' ? 'paused' : held ? h.held_why : waiting.has(id) ? `cannot be started: ${waiting.get(id)}` : cleaning.has(id) ? 'last run not cleaned up' : on && h.suspect && probing.size > (probing.has(id) ? 1 : 0) ? 'another schedule that was running when the service stopped is running now, only one of them at a time' : 'no place'}}
}
const launch = id => turn(id, async () => {
  const next = await decide(id, 'launch')
  if (!next) { taken--; busy.delete(id); probing.delete(id); return }
  try {
    const child = next.child ?? await start(id, next)
    if(test==='K04' && id==='medium' && seconds(next.due)===12) await start(id,next)
    running.set(id, next.id); unlaunched.delete(id); waiting.delete(id)
    supervise(id, next, child)
  } catch (e) {
    if (PERMANENT.includes(e.code)) return {...next, code: e.code}
    waiting.set(id, e.code); throw e
  }
}).then(async failed => {
  if (!failed) return
  taken--
  await until(() => turn(id, () => notStarted(id, failed, failed.code)))
  waiting.delete(id); busy.delete(id); probing.delete(id)
}, () => { later.set(id, Date.now() + 1000); taken--; busy.delete(id); probing.delete(id) })

if (test==='R06' && seconds(Date.now())>0 && seconds(Date.now())<15) await sleep(15800)
while (!(await setup().then(prepare).then(settle).then(() => true, e => { console.log(String(e)); return false }))) { await sleep(150) }
http.createServer(async (q, r) => {
  const [, id, action] = q.url.split('/'), to = {pause: 'paused', resume: 'active', delete: 'deleted'}[action]
  try {
    if (!id) return r.end(JSON.stringify({places: SLOTS, taken, pid: process.pid}))
    if (action === 'create') { await create(id); r.end('true') }
    else if (to) {
      if(test==='E01' && seconds(Date.now())<18) {r.statusCode=503;return r.end('retry')}
      const code = await change(id, to, () => running.has(id), () => unlaunched.get(id))
      if ((to === 'paused' || to === 'deleted') && existsSync('/ledger/kill-on-change-reply') && !existsSync('/ledger/killed-once')) {
        writeFileSync('/ledger/killed-once', String(Date.now())); process.kill(process.pid, 'SIGKILL')
      }
      if ((test==='E02'||test==='E03') && code===200 && id==='culprit' && to!=='active') {
        setTimeout(async()=>{
          const h=await history(id)
          await start(id,{due:ANCHOR,uid:h.uid})
        },700)
      }
      r.statusCode = code; r.end('true')
    } else {
      const h=await shown(id)
      if(test==='M10' && id==='culprit' && h.waiting?.until && h.waiting.until-Date.now()<165) await sleep(210)
      r.end(JSON.stringify(test ? message(id,h) : h))
    }
  } catch (e) { r.statusCode = 503; r.end(e.message) }
}).listen(3000)

const since = s => s.attempted ? (s.last === 'failed' ? s.ended + WAIT : s.begun) : Math.max(s.owed ?? s.cursor + s.period, s.ended ?? 0)
const only = (id, how) => { deciding.add(id); turn(id, () => decide(id, how)).catch(() => {}).then(() => deciding.delete(id)) }
for (;; await sleep(50)) {
  const {rows} = await pool.query(`select s.id, s.uid, s.period, s.cursor, s.state, s.held_until${on ? ', s.suspect, s.last_run, s.deadline, s.strikes' : ''}, o.due owed, l.due = o.due attempted, l.state last, l.begun, l.ended from sched s left join lateral (select due from occ where sched = s.id and state = 'open') o on true left join lateral (select * from attempt where sched = s.id order by n desc limit 1) l on true where s.state = 'active' or o.due is not null`).catch(() => ({rows: []}))
  const now = Date.now(), free = rows.filter(s => !running.has(s.id) && !deciding.has(s.id)), idle = free.filter(s => !busy.has(s.id))
  for (const {id, state, last} of idle) if (state === 'deleted' || (last === 'running' && !unlaunched.has(id))) only(id, 'record')
  const cmp = MODE === 'x-started-first' ? (a, b) => (b.attempted ? 1 : 0) - (a.attempted ? 1 : 0) || since(a) - since(b) : (a, b) => since(a) - since(b)
  const ready = idle.filter(s => s.state === 'active' && (!s.held_until || now >= s.held_until || (on && s.attempted && s.last === 'failed')) && now >= since(s) && now >= (later.get(s.id) ?? 0)).sort(cmp)
  for (const s of admit(ready, probing, now)) if (taken < SLOTS + (test==='C04' ? 1 : 0)) { if (s.suspect) probing.add(s.id); taken++; busy.add(s.id); launch(s.id) }
  for (const s of free) if (s.state === 'active' && !s.owed && now >= s.cursor + s.period && (cleaning.has(s.id) || !busy.has(s.id))) only(s.id, 'accept')
}
