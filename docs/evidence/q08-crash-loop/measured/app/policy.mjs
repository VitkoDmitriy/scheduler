// The two candidates of Q08 as one policy with switches. r3d: the strongest. sp: the same without alignment, without the wait after a recovery,
// without telling suspects apart, and a success takes one strike away instead of all.
import {pool} from './store.mjs'
import {existsSync, readFileSync, renameSync, writeFileSync} from 'node:fs'
// The real service would keep this in the database. The measuring tool accepts only its four tables, so here it is a file that survives a restart of the container
const FILE = '/tmp/boots.json', store = b => { writeFileSync(FILE + '.new', JSON.stringify(b)); renameSync(FILE + '.new', FILE) }
const T = +(process.env.LIMIT ?? 60000), MODE = process.env.MODE ?? 'unprotected'
export const on = MODE === 'r3d' || MODE === 'sp', full = MODE === 'r3d'
const columns = {strikes: 'int not null default 0', suspect: 'boolean not null default false', trouble: 'float8', last_int: 'float8', last_run: 'float8', deadline: 'float8'}
export const prepare = async () => { if (on && !(await pool.query(`select 1 from pg_attribute where attrelid = 'sched'::regclass and attname = 'deadline'`)).rowCount) { for (const [c, t] of Object.entries(columns)) await pool.query(`alter table sched add column if not exists ${c} ${t}`) } }
let boots = []
// The service only knows when it was last seen alive. So outages count up to one beat too long, and trouble never too long
const up = (a, b) => b <= a ? 0 : b - a - boots.slice(1).reduce((s, x, i) => s + Math.max(0, Math.min(b, x.began) - Math.max(a, boots[i].seen)), 0)
const wait = (n, trouble, cap) => n <= 2 ? 0 : Math.min(5000 * 2 ** (n - 3), cap, Math.max(25000, trouble))
const allow = (trouble, cap) => Math.min(cap + 5000, Math.max(25000, trouble))
const most = Math.max(25000, T + 10000)
const align = (base, w, others) => { const at = base + w; return !full || w < 10000 ? at : Math.max(...others.map(s => s.held_until).filter(h => h > base + 10000 && h < at), -1) > 0 ? Math.max(...others.map(s => s.held_until).filter(h => h > base + 10000 && h < at)) : at }
const why = n => `the service stopped ${n} times while this schedule was running, cause unknown`
// Once at the start, before anything is launched: one transaction over all schedules that were running. They have to be judged together
export async function settle() {
  if (!on) return
  const now = Date.now(), c = await pool.connect()
  try {
    await c.query('begin'); await c.query(`set local lock_timeout = '500ms'`)
    await c.query(`select id from sched where id in (select sched from attempt where state = 'running') order by id for update`)
    boots = existsSync(FILE) ? JSON.parse(readFileSync(FILE, 'utf8')) : []
    const all = (await c.query('select * from sched order by id')).rows, open = (await c.query(`select id, sched, begun from attempt where state = 'running'`)).rows
    const death = boots.at(-1)?.seen ?? now; boots.push({began: now, seen: now})
    const cohort = open.map(a => ({...all.find(s => s.id === a.sched), attempt: a.id, begun: a.begun})), ids = new Set(cohort.map(s => s.id)), others = all.filter(s => s.state === 'active' && !ids.has(s.id))
    const suspects = cohort.filter(s => s.suspect)
    const old = [...suspects].sort((a, b) => a.begun - b.begun), eldest = old.length > 1 && old[0].begun < old[1].begun ? old[0] : null
    const charged = cohort.filter(s => !full || !suspects.length || (s.suspect && s !== eldest))
    for (const s of cohort) { s.trouble ??= death; s.last_int = death; s.last_run = Math.max(0, death - s.begun)
      if (charged.includes(s)) { s.strikes++; s.suspect ||= s.strikes >= 2 } }
    for (const s of cohort) { const t = up(s.trouble, s.last_int), end = now + allow(t, most) - 500; let held = now
      if (charged.includes(s)) { const w = wait(s.strikes, t, most); held = Math.max(s.held_until ?? 0, align(now, w, others)); held = Math.min(held, end - 4500) }
      await c.query(`update attempt set state = 'interrupted' where id = $1 and state = 'running'`, [s.attempt])
      await c.query('update sched set strikes=$2, suspect=$3, trouble=$4, last_int=$5, last_run=$6, deadline=$7, held_until=$8, held_why=$9, short_int=short_int+1 where id=$1', [s.id, s.strikes, s.suspect, s.trouble, s.last_int, s.last_run, end, held > now ? held : null, held > now ? why(s.short_int + 1) : null])
    }
    await c.query('commit'); c.release(); store(boots)
    setInterval(() => { boots.at(-1).seen = Date.now(); store(boots) }, 250)
  } catch (e) { c.release(true); throw e }
}
// In the transaction that accepts: trouble from earlier due times limits how long this one may wait for its first start
export async function accepted(run, s, due) {
  if (!on || s.trouble == null) return
  const [l] = await run(`select max(ended) ended from attempt where sched = $1 and state = 'success'`, [s.id])
  const could = Math.max(due, l?.ended ?? 0), end = could + allow(up(s.trouble, s.last_int), most) - 500
  if (s.held_until > s.now) s.held_until = Math.min(s.held_until, end - 4500)
  s.deadline = end
  await run('update sched set deadline = $2, held_until = $3 where id = $1', [s.id, end, s.held_until])
}
// In the transaction that saves a success. first: it needed only one attempt
export async function succeeded(run, s, first, at) {
  if (!on) return
  if (first) {
    if (full) s.strikes = 0; else s.strikes = Math.max(0, s.strikes - 1)
    if (s.trouble != null && up(s.last_int, at) >= T + 15000) { s.trouble = s.last_run = null; s.strikes = 0 }
    return run('update sched set strikes=$2, suspect=false, trouble=$3, last_run=$4, held_until=null, held_why=null, short_int=case when $2=0 then 0 else short_int end where id=$1', [s.id, s.strikes, s.trouble, s.last_run])
  }
  if (!full || s.trouble == null) return
  const all = await run(`select id, held_until from sched where state = 'active'`, []), w = wait(s.strikes, up(s.trouble, s.last_int), most)
  if (w >= 10000) await run('update sched set held_until=$2, held_why=$3 where id=$1', [s.id, Math.max(s.held_until ?? 0, align(at, w, all.filter(x => x.id !== s.id))), why(s.short_int)])
}
// Which of the ready schedules may start now. One suspect at a time, the shortest last run first. At its deadline, or as a retry, a suspect does not wait for others
export const admit = (ready, probing, now) => {
  if (!on) return ready
  const free = s => !s.suspect || now >= (s.deadline ?? Infinity) || (s.attempted && s.last === 'failed')
  const queue = ready.filter(s => s.suspect).sort((a, b) => Math.round((a.last_run ?? 1e15) / 10) - Math.round((b.last_run ?? 1e15) / 10) || (a.deadline ?? 1e18) - (b.deadline ?? 1e18) || b.strikes - a.strikes)
  const forced = ready.some(s => s.suspect && free(s))      // it starts now, so nobody else may
  return ready.filter(s => free(s) || (!probing.size && !forced && s === queue[0]))
}
