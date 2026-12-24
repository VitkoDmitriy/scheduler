// Candidate 3: DBOS. One durable workflow per occurrence, which starts the next one. It owns waiting, retrying and recovering, our tables own the history and the state of the schedule.
import {DBOS} from '@dbos-inc/dbos-sdk'
import pg from 'pg'
import {randomUUID} from 'node:crypto'
import {PERIOD, RETRIES, WAIT, lastDue, launch, serve, sleep} from './common.mjs'
import {accept, change, close, create, history, locked, setup, turn} from './store.mjs'
const running = new Set(), unlaunched = new Map()
const insist = async work => { for (;;) try { return await work() } catch { await sleep(200) } }
const step = (name, work) => DBOS.runStep(() => insist(work), {name})
// A replayed step may have accepted already, so it looks for open work first.
const next = id => locked(id, async (run, sched) => {
  const [open] = await run(`select due from occ where sched = $1 and state = 'open'`, [id])
  const due = open?.due ?? await accept(run, sched)
  return {due, state: sched.state, wait: lastDue(sched.now) + PERIOD - sched.now}
})
const save = (id, attempt, due, ok, ended) => locked(id, async (run, sched) => {
  await run(`update attempt set state = $2, ended = $3 where id = $1 and state = 'running'`, [attempt, ok ? 'success' : 'failed', ended])
  const [{failures}] = await run(`select count(*)::int failures from attempt where sched = $1 and due = $2 and state = 'failed'`, [id, due])
  if (ok || failures > RETRIES || sched.state === 'deleted') await close(run, sched, due, sched.state === 'deleted' ? 'deleted' : null)
})
// Runs again after a crash, so it has to find out what the earlier run has left behind.
async function attempt(id, due, failuresBefore) {
  const key = randomUUID()
  const started = await turn(id, async () => {
    const answer = await locked(id, async (run, sched) => {
      const attempts = await run('select * from attempt where sched = $1 and due = $2 order by n', [id, due])
      const last = attempts.at(-1)
      if (last?.state === 'success') return {result: 'success'}
      const failed = attempts.filter(a => a.state === 'failed')
      if (failed.length > failuresBefore) return {result: 'failed', ended: failed.at(-1).ended}
      if (last?.state === 'running' && last.id === unlaunched.get(id)) return sched.state === 'active' ? {id: last.id} : {result: 'held'}
      if (last?.state === 'running') await run(`update attempt set state = 'interrupted' where id = $1`, [last.id])
      if (sched.state === 'deleted') { await close(run, sched, due, 'deleted'); return {result: 'closed'} }
      if (sched.state === 'paused') return {result: 'held'}
      unlaunched.set(id, key)
      await run('insert into attempt(id, sched, due) values($1, $2, $3)', [key, id, due])
      return {id: key}
    })
    if (answer.result) return {answer}
    running.add(id)
    const {ended} = await launch(id, due)
    unlaunched.delete(id)
    return {ended, key: answer.id}
  })
  if (started.answer) return started.answer
  const ok = (await started.ended) === 0, at = Date.now()
  await insist(() => save(id, started.key, due, ok, at))
  running.delete(id)
  return {result: ok ? 'success' : 'failed', ended: at}
}
const occurrence = DBOS.registerWorkflow(async id => {
  let due
  for (;;) {
    const now = await step('next', () => next(id))
    if (now.state === 'deleted' && !now.due) return
    if (now.due) { due = now.due; break }
    if (now.state === 'paused') await DBOS.recv('wake', 86400)
    else await DBOS.sleepms(now.wait)
  }
  for (let failures = 0; ;) {
    const {result, ended} = await step('command', () => attempt(id, due, failures))
    if (result === 'held') { await DBOS.recv('wake', 86400); continue }
    if (result !== 'failed' || ++failures > RETRIES) break
    await DBOS.sleepms(Math.max(1, ended + WAIT - Date.now()))      // from the end of the command, also if this line is reached late
  }
  await DBOS.startWorkflow(occurrence, {workflowID: `${id} after ${due}`})(id)      // a fixed ID, so that a replay cannot start a second chain
}, {name: 'occurrence', maxRecoveryAttempts: 1e9})
await setup()
// Its own pool has no time limit for a query. After a broken connection one schedule stayed silent for more than a minute.
const systemDatabasePool = new pg.Pool({connectionString: process.env.DB, max: 10, connectionTimeoutMillis: 10000, query_timeout: 5000})
systemDatabasePool.on('error', () => {})
// DBOS repeats a query only after errors on its own list. These two are missing there, and would end the workflow for good.
const lost = e => { if (e && (e.message === 'Query read timeout' || e.code === 'ENOTFOUND')) e.code = 'ETIMEDOUT'; return e }
const connect = systemDatabasePool.connect.bind(systemDatabasePool)
systemDatabasePool.connect = done => done ? connect((e, ...rest) => done(lost(e), ...rest)) : connect().catch(e => { throw lost(e) })
systemDatabasePool.on('connect', client => {
  const query = client.query.bind(client)
  client.query = (...args) => {
    const done = args.at(-1)
    if (typeof done === 'function') return query(...args.slice(0, -1), (e, r) => done(lost(e), r))
    const result = query(...args)
    return result?.catch ? result.catch(e => { throw lost(e) }) : result
  }
})
DBOS.setConfig({name: 'q6', systemDatabaseUrl: process.env.DB, systemDatabasePool, logLevel: 'error', applicationVersion: '1', runAdminServer: false})
await DBOS.launch()
const pending = id => DBOS.listWorkflows({status: ['PENDING', 'ENQUEUED'], workflow_id_prefix: `${id} `})
serve({create: async id => { await create(id); await DBOS.startWorkflow(occurrence, {workflowID: `${id} first`})(id) }, change: async (id, to) => { const code = await change(id, to, () => running.has(id), () => unlaunched.get(id)); if (code === 200) for (const w of await pending(id)) await DBOS.send(w.workflowID, to, 'wake'); return code }, history})
