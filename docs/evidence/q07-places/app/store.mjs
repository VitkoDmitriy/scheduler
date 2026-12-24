// Q07 v5: tables and rules of Q02 to Q05, in PostgreSQL.
import pg from 'pg'
export const PERIOD = +(process.env.PERIOD ?? 3000), WAIT = +(process.env.WAIT ?? 2000), RETRIES = +(process.env.RETRIES ?? 1), ANCHOR = +process.env.ANCHOR
export const lastDue = now => ANCHOR + Math.floor((now - ANCHOR) / PERIOD) * PERIOD
const options = {connectionString: process.env.DB, options: '-c transaction_timeout=3000'}
export const pool = new pg.Pool({...options, max: 3, connectionTimeoutMillis: 1500, query_timeout: 1500})
pool.on('error', () => {})
export const setup = async () => {
  await pool.query(`create sequence if not exists user_number minvalue ${+(process.env.FIRST_USER ?? 30000)} maxvalue 59998`)
  await pool.query(`create table if not exists sched(id text primary key, state text not null, cursor float8 not null, uid int not null unique default nextval('user_number'), created float8 not null)`)
  await pool.query(`create table if not exists occ(sched text, due float8, state text not null default 'open', reason text, accepted float8, primary key(sched, due))`)
  await pool.query(`create table if not exists attempt(id text primary key, n serial, sched text, due float8 not null, state text not null default 'running', begun float8, ended float8, why text, code text, lim int, ran int)`)
  await pool.query(`create table if not exists gap(sched text, first float8, last float8, count int, why text)`)
}
export const create = id => pool.query(`insert into sched(id, state, cursor, created) values($1, 'active', $2, $3) on conflict do nothing`, [id, ANCHOR - PERIOD, Date.now()])
// Lock first, then read, decide and write in one short transaction. A connection that does not answer in time is thrown away.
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
  const first = sched.cursor + PERIOD
  if (upTo < first) return
  await run('insert into gap values($1, $2, $3, $4, $5)', [sched.id, first, upTo, (upTo - first) / PERIOD + 1, why])
  await run('update sched set cursor = $2 where id = $1', [sched.id, upTo])
  sched.cursor = upTo
}
export async function accept(run, sched) {
  const due = lastDue(sched.now), before = due - PERIOD
  if (sched.state !== 'active' || due <= sched.cursor) return null
  // what is saved about the occurrence before explains why due times passed, also after a restart
  const [last] = await run('select min(begun) begun, max(ended) ended from attempt where sched = $1 and due = (select max(due) from occ where sched = $1)', [sched.id])
  if (last.ended) { await skip(run, sched, Math.min(lastDue(last.begun), before), 'newer, the one before waited to start'); await skip(run, sched, Math.min(lastDue(last.ended), before), 'newer, the one before was unfinished') }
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
  await skip(run, sched, lastDue(sched.now), sched.state === 'paused' ? 'paused' : (open ? 'busy, ' : '') + to)
  const [last] = open ? await run('select state from attempt where sched = $1 and due = $2 order by n desc limit 1', [id, open.due]) : []
  if (to === 'deleted' && open && !(last?.state === 'running' && isRunning())) {      // what is saved decides, the memory only says whether an attempt without a result still runs
    await run(`update attempt set state = case when id = $2 then 'not started' else 'interrupted' end where sched = $1 and state = 'running'`, [id, unlaunched()])
    await close(run, sched, open.due, 'deleted')
  }
  await run('update sched set state = $2 where id = $1', [id, to])
  return 200
}))
export const history = async id => ({
  ...(await pool.query('select state, uid from sched where id = $1', [id])).rows[0],
  occurrences: (await pool.query('select due, state, reason, accepted from occ where sched = $1 order by due', [id])).rows,
  attempts: (await pool.query('select id attempt, due, state, why, code, begun, ended, lim, ran from attempt where sched = $1 order by n', [id])).rows,
  gaps: (await pool.query('select * from gap where sched = $1 order by first', [id])).rows,
})
