// Derived from docs/evidence/q07-places/app/store.mjs: adds per-schedule period + optional held_until/held_why columns for Q08 defect experiments.
import pg from 'pg'
export const WAIT = +(process.env.WAIT ?? 2000), RETRIES = +(process.env.RETRIES ?? 0), ANCHOR = +process.env.ANCHOR
export const PERIODS = JSON.parse(process.env.PERIODS ?? '{}')
export const lastDue = (now, period) => ANCHOR + Math.floor((now - ANCHOR) / period) * period
const options = {connectionString: process.env.DB, options: '-c transaction_timeout=3000'}
export const pool = new pg.Pool({...options, max: 6, connectionTimeoutMillis: 1500, query_timeout: 1500})
pool.on('error', () => {})
export const setup = async () => {
  await pool.query(`create sequence if not exists user_number minvalue ${+(process.env.FIRST_USER ?? 30000)} maxvalue 59998`)
  await pool.query(`create table if not exists sched(id text primary key, state text not null, period float8 not null, cursor float8 not null, uid int not null unique default nextval('user_number'), created float8 not null, held_until float8, held_why text, short_int int not null default 0)`)
  await pool.query(`create table if not exists occ(sched text, due float8, state text not null default 'open', reason text, accepted float8, primary key(sched, due))`)
  await pool.query(`create table if not exists attempt(id text primary key, n serial, sched text, due float8 not null, state text not null default 'running', begun float8, ended float8, why text, code text, lim int, ran int)`)
  await pool.query(`create table if not exists gap(sched text, first float8, last float8, count int, why text)`)
  // observation only: the test database records every change of every row, in order, on its own clock
  await pool.query(`create table if not exists change(seq bigserial primary key, at float8 not null, tx xid8 not null, tbl text, op text, row jsonb)`)
  await pool.query(`create or replace function note() returns trigger language plpgsql as $f$ begin insert into change(tx, at, tbl, op, row) values (pg_current_xact_id(), extract(epoch from clock_timestamp()) * 1000, tg_table_name, tg_op, to_jsonb(coalesce(new, old))); return null; end $f$`)
  for (const t of ['sched', 'occ', 'attempt', 'gap']) await pool.query(`create or replace trigger note after insert or update or delete on ${t} for each row execute function note()`)
}
export const create = id => {
  const period = +(PERIODS[id] ?? 3000)
  return pool.query(`insert into sched(id, state, period, cursor, created) values($1, 'active', $2, $3, $4) on conflict do nothing`, [id, period, ANCHOR - period, Date.now()])
}
export async function locked(id, work) {
  const client = new pg.Client(options)
  client.on('error', () => {})
  let timer
  const run = async (text, values) => (await client.query(text, values)).rows
  const job = (async () => {
    await client.connect()
    await run('begin')
    await run(`set local lock_timeout = '500ms'`)
    const [sched] = await run('select * from sched where id = $1 for update', [id])
    const result = await work(run, {...sched, now: Date.now()})
    await run('commit')
    return result
  })()
  job.catch(() => {})
  const timeout = new Promise((_, no) => { timer = setTimeout(() => no(new Error('not confirmed')), 1500) })
  try { return await Promise.race([job, timeout]) } finally { clearTimeout(timer); client.connection.stream.destroy() }
}
export async function skip(run, sched, upTo, why) {
  const first = sched.cursor + sched.period
  if (upTo < first) return
  await run('insert into gap values($1, $2, $3, $4, $5)', [sched.id, first, upTo, Math.round((upTo - first) / sched.period) + 1, why])
  await run('update sched set cursor = $2 where id = $1', [sched.id, upTo])
  sched.cursor = upTo
}
export async function accept(run, sched, stale = false) {
  const latest = lastDue(sched.now, sched.period)
  const due = (stale && latest > sched.cursor + sched.period) ? (sched.cursor + sched.period) : latest
  const before = due - sched.period
  if (sched.state !== 'active' || due <= sched.cursor) return null
  const [last] = await run('select min(begun) begun, max(ended) ended from attempt where sched = $1 and due = (select max(due) from occ where sched = $1)', [sched.id])
  if (last?.ended) {
    await skip(run, sched, Math.min(lastDue(last.begun, sched.period), before), 'newer, the one before waited to start')
    await skip(run, sched, Math.min(lastDue(last.ended, sched.period), before), 'newer, the one before was unfinished')
  }
  await skip(run, sched, before, 'newer')
  await run('update sched set cursor = $2 where id = $1', [sched.id, due])
  await run('insert into occ(sched, due, accepted) values($1, $2, $3)', [sched.id, due, sched.now])
  return due
}
export async function close(run, sched, due, reason) {
  const states = (await run('select state from attempt where sched = $1 and due = $2', [sched.id, due])).map(a => a.state)
  const end = ['success', 'failed', 'interrupted'].find(s => states.includes(s)) ?? 'not started'
  await run('update occ set state = $3, reason = $4 where sched = $1 and due = $2', [sched.id, due, end === 'interrupted' ? 'unknown' : end, reason])
}
const turns = new Map()
export const turn = (id, work) => { const mine = (turns.get(id) ?? Promise.resolve()).then(work); turns.set(id, mine.catch(() => {})); return mine }
export const change = (id, to, isRunning, unlaunched) => turn(id, () => locked(id, async (run, sched) => {
  if (sched.state === 'deleted' && to !== 'deleted') return 409
  if (sched.state === to) return 200
  const [open] = await run(`select due from occ where sched = $1 and state = 'open'`, [id])
  await skip(run, sched, lastDue(sched.now, sched.period), sched.state === 'paused' ? 'paused' : (open ? 'busy, ' : '') + to)
  const [last] = open ? await run('select state from attempt where sched = $1 and due = $2 order by n desc limit 1', [id, open.due]) : []
  if (to === 'deleted' && open && !(last?.state === 'running' && isRunning())) {
    await run(`update attempt set state = case when id = $2 then 'not started' else 'interrupted' end where sched = $1 and state = 'running'`, [id, unlaunched()])
    await close(run, sched, open.due, 'deleted')
  }
  await run('update sched set state = $2 where id = $1', [id, to])
  return 200
}))
export const history = async id => ({
  ...(await pool.query('select state, period, uid, held_until, held_why from sched where id = $1', [id])).rows[0],
  occurrences: (await pool.query('select due, state, reason, accepted from occ where sched = $1 order by due', [id])).rows,
  attempts: (await pool.query('select id attempt, due, state, why, code, begun, ended, lim, ran from attempt where sched = $1 order by n', [id])).rows,
  gaps: (await pool.query('select * from gap where sched = $1 order by first', [id])).rows,
})
