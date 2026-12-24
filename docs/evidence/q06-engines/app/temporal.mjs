import {Client} from '@temporalio/client'
import {NativeConnection, Worker} from '@temporalio/worker'
import {Context} from '@temporalio/activity'
import pg from 'pg'
import {ANCHOR, PERIOD, RETRIES, WAIT, launch, serve} from './common.mjs'
const address = process.env.TEMPORAL, taskQueue = process.env.NAME, own = id => `${process.env.NAME}-${id}`
const connection = await NativeConnection.connect({address, keepAlive: {interval: '10s', timeout: '2s'}}), client = new Client({connection})
const pool = new pg.Pool({connectionString: process.env.DB, max: 3})
pool.on('error', () => {})
await pool.query(`create table if not exists sched(id text primary key, state text)`)
await pool.query(`create table if not exists history(sched text, key text, data jsonb, primary key(sched, key))`)
// The server repeats an activity if it has heard nothing for 2 s. Then the command may still be running here, or its result may be known. Only if this process knows nothing, the attempt was interrupted.
const live = new Map()
async function command(id, due, n) {
  const {attempt, workflowExecution: {workflowId, runId}} = Context.current().info
  const beat = setInterval(() => Context.current().heartbeat(), 500)
  try {
    let latest = live.get(id)
    if (!latest || due > latest.due || due === latest.due && n > latest.n) live.set(id, latest = {due, n, start: attempt > 1 ? null : launch(id, due).then(({ended}) => ({ended, at: ended.then(() => Date.now())}))})
    const started = due === latest.due && n === latest.n ? await latest.start : null      // a delivery of an older attempt must not launch any more
    if (!started) return {state: 'interrupted'}
    await client.workflow.getHandle(workflowId, runId).signal('launched', n)
    return {state: (await started.ended) === 0 ? 'success' : 'failed', ended: await started.at}
  } finally { clearInterval(beat) }
}
async function record(id, state, rows) {
  await pool.query('insert into sched values($1, $2) on conflict(id) do update set state = $2', [id, state])
  for (const {key, ...data} of rows) await pool.query('insert into history values($1, $2, $3) on conflict(sched, key) do update set data = $3', [id, key, data])
}
const worker = await Worker.create({connection, taskQueue, stickyQueueScheduleToStartTimeout: '500ms', workflowBundle: {codePath: process.env.BUNDLE ?? '/app/flow-bundle.js'}, activities: {command, record}})
worker.run().catch(e => { console.log('error', e.message); process.exit(1) })
const saved = async id => (await pool.query('select state from sched where id = $1', [id])).rows[0]?.state
const create = id => client.workflow.start('schedule', {workflowId: own(id), taskQueue, args: [{ANCHOR, PERIOD, WAIT, RETRIES, ROUNDS: 3}, id], workflowIdReusePolicy: 'REJECT_DUPLICATE'})
const change = async (id, to) => await saved(id) === 'deleted' ? (to === 'deleted' ? 200 : 409) : client.workflow.getHandle(own(id)).executeUpdate('change', {args: [to]})
async function history(id) {
  const now = await saved(id) === 'deleted' ? {state: 'deleted', unsaved: []} : await client.workflow.getHandle(own(id)).query('history')
  const {rows} = await pool.query('select key, data from history where sched = $1', [id])
  const all = Object.values({...Object.fromEntries(rows.map(r => [r.key, r.data])), ...Object.fromEntries(now.unsaved.map(r => [r.key, r]))})
  const occurrences = all.filter(r => r.attempts).sort((a, b) => a.due - b.due)
  return {state: now.state, occurrences, attempts: occurrences.flatMap(o => o.attempts), gaps: all.filter(r => r.count)}
}
serve({create, change, history})
