// Throwaway prototype for Q03: which due times run after downtime or after an earlier occurrence that took too long?
import http from 'node:http'; import {spawn} from 'node:child_process'; import pg from 'pg'
const {SCHEMA, PLAN, RULE} = process.env, plan = JSON.parse(PLAN), EVERY = 3000
const ANCHOR = RULE === 'x-cadence' && +process.env.BOOTED ? Date.now() : +process.env.ANCHOR
const db = new pg.Pool({connectionString: process.env.DB, options: `-c search_path=${SCHEMA}`, max: 3}); const q = async (s, p) => (await db.query(s, p)).rows
await q(`create schema if not exists ${SCHEMA}`)
await q(`create table if not exists sched(name text primary key, settled bigint not null)`)             // every due time up to "settled" has been decided
await q(`create table if not exists occ(sched text, due bigint, done boolean not null default false, ended bigint, primary key(sched, due))`)
await q(`create table if not exists attempt(id serial primary key, sched text, due bigint, state text)`)
await q(`create table if not exists skipped(sched text, first bigint, last bigint, n int, reason text, blocker bigint)`)
await q(`update attempt set state='interrupted' where state='running'`)
if (RULE === 'x-drop-owed') await q(`update occ set done=true, ended=$1 where not done`, [Date.now()])
for (const s of Object.keys(plan)) await q(`insert into sched values($1,$2) on conflict do nothing`, [s, +process.env.ANCHOR - 1])
const live = new Set(), resumed = new Set()
const dues = (after, now) => { const r = []; for (let d = ANCHOR; d <= now; d += EVERY) if (d > after) r.push(d); return r }
async function run(s, due, first) {                                                                       // the first attempt is saved together with the choice
  live.add(s); const id = first ?? (await q(`insert into attempt(sched,due,state) values($1,$2,'running') returning id`, [s, due]))[0].id
  spawn('sh', ['/app/probe.sh', s, String(plan[s])], {env: {PATH: process.env.PATH, SCHEDULER_IDEMPOTENCY_KEY: `${s}/${new Date(RULE === 'x-restart-key' && Date.now() - due > 700 ? Date.now() : due).toISOString()}`}, stdio: 'ignore', detached: true}).on('exit', async code => {
    await q(`with a as (update attempt set state=$2 where id=$1) update occ set done=true, ended=$5 where sched=$3 and due=$4`, [id, code ? 'failure' : 'success', s, due, Date.now()]); if (process.env.DIE === 'result' && !+process.env.BOOTED) process.exit(137); live.delete(s)
  })
}
async function step(s) {
  if (live.has(s) && RULE !== 'x-parallel' || RULE === 'x-global-lock' && live.size) return
  const [owed] = await q(`select due from occ where sched=$1 and not done order by due limit 1`, [s])
  if (owed && !live.has(s)) { resumed.add(`${s}/${owed.due}`); return run(s, +owed.due) }                                                     // Q02: an occurrence that was started stays owed
  const [{settled}] = await q(`select settled from sched where name=$1`, [s]), now = Date.now(), open = dues(+settled, now)
  if (!open.length) return
  const [prev] = await q(`select due, ended from occ where sched=$1 and done order by due desc limit 1`, [s]), busy = d => prev && +prev.ended > d
  let pick = open.at(-1), end = pick
  if (RULE === 'all') pick = end = open[0]
  if (RULE === 'x-parallel') pick = end = open[0]
  if (RULE === 'x-oldest') pick = open[0]
  if (RULE === 'none' && (busy(pick) || now - pick > 700)) pick = null
  if ((RULE === 'skip-busy' || RULE === 'x-busy-drop' && !resumed.has(`${s}/${prev?.due}`)) && busy(pick)) pick = null
  const gone = open.filter(d => d <= end && d !== pick), why = d => busy(d) && RULE !== 'x-wrong-reason' ? 'earlier occurrence unfinished' : 'not reached in time'
  const c = await db.connect(); let first
  try {                                                                                                  // choice, omissions and progress are saved together
    await c.query('begin')
    if (pick) { await c.query(`insert into occ(sched,due) values($1,$2)`, [s, pick]); first = (await c.query(`insert into attempt(sched,due,state) values($1,$2,'running') returning id`, [s, pick])).rows[0].id }
    for (let i = 0; RULE !== 'x-unexplained' && i < gone.length;) { let j = i; while (j + 1 < gone.length && why(gone[j + 1]) === why(gone[i])) j++; await c.query(`insert into skipped values($1,$2,$3,$4,$5,$6)`, [s, gone[i], gone[j], j - i + 1, why(gone[i]), busy(gone[i]) ? +prev.due + (RULE === 'x-wrong-blocker' ? 1000 : 0) : null]); i = j + 1 }
    await c.query(`update sched set settled=$2 where name=$1`, [s, end]); await c.query('commit')
  } finally { c.release() }
  if (process.env.DIE === 'choice' && !+process.env.BOOTED) process.exit(137)                                         // chosen and saved, but the command has not started
  if (pick) await run(s, pick, first)
}
let ticking = false
setInterval(async () => { if (ticking) return; ticking = true; try { for (const s of Object.keys(plan)) await step(s) } finally { ticking = false } }, 100)
http.createServer(async (_, res) => {
  const waiting = []
  for (const {name, settled} of await q(`select * from sched`)) { const [o] = await q(`select due from occ where sched=$1 and not done`, [name]), w = dues(+settled, Date.now()); if (o && w.length && RULE !== 'x-no-waiting') waiting.push({sched: name, since: w[0], n: w.length, blocked_by: +o.due}) }
  res.end(JSON.stringify({occ: await q(`select o.sched, o.due::float8 due, o.done, array_agg(a.state order by a.id) attempts from occ o left join attempt a using(sched,due) group by 1,2,3 order by 2`), skipped: await q(`select sched, first::float8 first, last::float8 last, n, reason, blocker::float8 blocker from skipped order by first`), waiting}))
}).listen(3000)
