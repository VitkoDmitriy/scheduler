// Candidate 2: pg-boss delivers, our tables decide. Every job is only a prompt to look at the tables.
import {PgBoss} from 'pg-boss'
import {randomUUID} from 'node:crypto'
import {RETRIES, WAIT, lastDue, PERIOD, launch, serve, sleep} from './common.mjs'
import {accept, change, close, create, history, locked, schedules, setup, turn} from './store.mjs'
const running = new Map(), unlaunched = new Map()
const boss = new PgBoss({connectionString: process.env.DB, max: 3, schedule: false, superviseIntervalSeconds: 1, monitorIntervalSeconds: 1})
boss.on('error', () => {})
const QUEUE = 'schedule'
// The next prompt is saved in the same transaction as the decision that needs it.
const prompt = (run, id, at) => boss.send(QUEUE, {id}, {startAfter: new Date(at), db: {executeSql: async (text, values) => ({rows: await run(text, values)})}})
const decide = id => locked(id, async (run, sched) => {
  const start = async due => {
    const attempt = randomUUID()
    unlaunched.set(id, attempt)
    await run('insert into attempt(id, sched, due) values($1, $2, $3)', [attempt, id, due])
    return {id: attempt, due}
  }
  const [open] = await run(`select due from occ where sched = $1 and state = 'open'`, [id])
  if (!open) {
    const due = await accept(run, sched)
    if (due) return start(due)
    if (sched.state === 'active') await prompt(run, id, lastDue(sched.now) + PERIOD)
    return null
  }
  const [last] = await run('select * from attempt where sched = $1 and due = $2 order by n desc limit 1', [id, open.due])
  if (last.state === 'running' && last.id === unlaunched.get(id)) return sched.state === 'active' ? last : null
  if (last.state === 'running') await run(`update attempt set state = 'interrupted' where id = $1`, [last.id])
  if (sched.state === 'deleted') return void await close(run, sched, open.due, 'deleted')
  if (sched.state === 'paused') return null
  if (last.state === 'failed' && sched.now < last.ended + WAIT) return void await prompt(run, id, last.ended + WAIT)
  return start(open.due)
})
const save = (id, attempt, due, ok, ended) => locked(id, async (run, sched) => {
  const changed = await run(`update attempt set state = $2, ended = $3 where id = $1 and state = 'running' returning id`, [attempt, ok ? 'success' : 'failed', ended])
  if (!changed.length) return
  const [{failures}] = await run(`select count(*)::int failures from attempt where sched = $1 and due = $2 and state = 'failed'`, [id, due])
  if (ok || failures > RETRIES || sched.state === 'deleted') await close(run, sched, due, sched.state === 'deleted' ? 'deleted' : null)
})
async function finish(id, {id: attempt, due}, ended) {
  const ok = (await ended) === 0, at = Date.now()
  while (!(await save(id, attempt, due, ok, at).then(() => true, () => false))) await sleep(200)
  running.delete(id)
  while (!(await boss.send(QUEUE, {id}).catch(() => null))) await sleep(200)      // only now, because a prompt is used up while something is still running
}
const handle = ([{data: {id}}]) => turn(id, async () => {
  if (running.has(id)) return
  const next = await decide(id)
  if (!next) return
  const {ended} = await launch(id, next.due)
  running.set(id, next.id)
  unlaunched.delete(id)
  finish(id, next, ended)
})
await setup()
await boss.start()
await boss.createQueue(QUEUE, {retryLimit: 1e6, retryDelay: 1, heartbeatSeconds: 10})
await boss.work(QUEUE, {pollingIntervalSeconds: 0.5}, handle)
for (const id of await schedules()) await boss.send(QUEUE, {id})      // after a restart nothing may be waiting any more, so ask once
const wake = id => boss.send(QUEUE, {id})
serve({create: async id => { await create(id); await wake(id) }, change: async (id, to) => { const code = await change(id, to, () => running.has(id), () => unlaunched.get(id)); if (code === 200) await wake(id); return code }, history})
