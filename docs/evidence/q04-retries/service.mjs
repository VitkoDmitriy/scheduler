// Throwaway prototype for Q04: retries after a failed command, one schedule, one occurrence at a time (Q03), unlimited recovery (Q02).
// RULE: 'hold' = a waiting retry keeps the schedule busy. 'cancel' = a newer due time ends the waiting. 'x-...' = broken on purpose.
import http from 'node:http'; import {spawn} from 'node:child_process'; import pg from 'pg'
const {SCHEMA, RULE} = process.env, [EVERY, BASE, RETRIES, NOSTART, ANCHOR] = ['EVERY', 'BASE', 'RETRIES', 'NOSTART', 'ANCHOR'].map(k => +process.env[k]), x = n => RULE === 'x-' + n, BOOT = Date.now()
const db = new pg.Pool({connectionString: process.env.DB, options: `-c search_path=${SCHEMA}`, max: 3}); const q = async (s, p) => (await db.query(s, p)).rows
await q(`create schema if not exists ${SCHEMA}`)
await q(`create table if not exists occ(due bigint primary key, state text not null default 'open')`)
await q(`create table if not exists attempt(id serial primary key, due bigint, cause text, state text, code text, ended bigint)`)
await q(`create table if not exists skipped(due bigint primary key, blocker bigint)`)
const booted = (await q(`select 1 from occ limit 1`)).length > 0
await q(`update attempt set state='interrupted', ended=$1 where state='running'`, [BOOT])
const limit = x('default-on') ? 2 : RETRIES, wait = n => x('constant') ? BASE : BASE * 2 ** (n - 1)
const live = new Set()
async function start(due, cause) {                               // for a retry this is the moment it stops being a plan
  const k = (await q(`select count(*)::int n from attempt where due=$1`, [due]))[0].n + 1
  const [{id}] = await q(`insert into attempt(due,cause,state) values($1,$2,'running') returning id`, [due, cause]); live.add(due)
  const key = new Date(x('new-key') && cause === 'retry' ? Date.now() : due).toISOString()
  const end = async (state, code) => {
    // the result, and whether the occurrence is over, are saved in one step. What is left to wait for follows from the saved attempts.
    const fails = (await q(`select count(*)::int n from attempt where due=$1 and (state='failure' or ${x('count-interrupted')} and state='interrupted') and (not ${x('budget-reset')} or ended>=$2)`, [due, BOOT]))[0].n + (state === 'failure')
    const over = state === 'success' || state === 'not-started' && !x('retry-not-started') || fails > limit || x('127-final') && code === '127'
    const cut = (await q(`select 1 from attempt where due=$1 and state='interrupted'`, [due])).length && !x('hide-unknown')
    const final = state === 'failure' || state === 'not-started' && fails && !x('hide-failure') ? 'failed' : state === 'not-started' && cut ? 'unknown' : state      // an interrupted attempt may have run
    await q(`with a as (update attempt set state=$2, code=$3, ended=$4 where id=$1) update occ set state=$5 where due=$6`, [id, state, code, Date.now(), over ? final : 'open', due]); live.delete(due)
  }
  spawn('sh', ['/app/probe.sh', key], {cwd: k === NOSTART ? '/missing' : '/', env: {PATH: process.env.PATH, OUT: process.env.OUT, FIRST: new Date(ANCHOR).toISOString()}, stdio: 'ignore', detached: true})
    .on('error', () => end('not-started', '')).on('exit', (c, s) => end(c === 0 ? 'success' : 'failure', s ?? String(c)))
}
async function plan() {                                          // the open occurrence and the moment of its next attempt
  const [o] = await q(`select due from occ where state='open' order by due limit 1`); if (!o) return {}
  const a = await q(`select state, ended from attempt where due=$1 order by id`, [o.due]), last = a.at(-1), due = +o.due
  if (!last || last.state === 'interrupted') return {due, at: 0, cause: last ? 'recovery' : 'first'}
  if (last.state === 'running') return {due, at: Infinity, cause: 'running'}
  const n = a.filter(r => r.state !== 'interrupted' || x('count-interrupted')).length
  return {due, n, at: (x('timer-restart') ? Math.max(+last.ended, BOOT) : +last.ended) + (x('no-wait-after-boot') && booted && +last.ended < BOOT ? 0 : wait(n)), cause: 'retry'}
}
if (x('lost-timer') && booted) { const p = await plan(); if (p.cause === 'retry') await q(`update occ set state='failed' where due=$1`, [p.due]) }
let ticking = false
setInterval(async () => {
  if (ticking) return; ticking = true
  try {
    const now = Date.now(), p = await plan(), latest = ANCHOR + Math.floor((now - ANCHOR) / EVERY) * EVERY, [{m}] = await q(`select max(due)::float8 m from occ`)
    const free = !p.due || p.cause === 'retry' && (RULE === 'cancel' || x('beside'))
    if (now >= ANCHOR && free && latest > (m ?? 0)) {
      if (p.due && RULE === 'cancel') await q(`update occ set state='retries dropped' where due=$1`, [p.due])
      for (let d = m ? m + EVERY : ANCHOR; d < latest; d += EVERY) await q(`insert into skipped values($1,$2)`, [d, m])
      await q(`insert into occ(due) values($1)`, [latest]); await start(latest, 'first')
    } else if (p.due && !live.has(p.due) && now >= p.at) await start(p.due, p.cause)
  } finally { ticking = false }
}, 50)
http.createServer(async (_, res) => {
  const p = await plan()
  res.end(JSON.stringify({occ: await q(`select o.due::float8 due, o.state, array_agg(a.cause || ' ' || a.state || coalesce(' ' || nullif(a.code, ''), '') order by a.id) attempts from occ o join attempt a using(due) group by 1,2 order by 1`), skipped: await q(`select due::float8 due, blocker::float8 blocker from skipped order by 1`), planned: p.cause === 'retry' && !x('hidden-wait') ? {due: p.due, retry: p.n, at: p.at} : null}))
}).listen(3000)
