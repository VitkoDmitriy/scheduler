// Q06 stage 1: every engine with its own schedules, retries and pause. Due every 3 s, one retry 2 s after a failure.
import http from 'node:http'; import {spawn} from 'node:child_process'; import {existsSync, writeFileSync} from 'node:fs'
const {ENGINE, CMDS, DB, NAME} = process.env, S = 's'
// n-th start in the ledger decides what the command does: exit code:seconds, hang or crash (kills the service). Not listed: works, 0.3 s.
export const command = (key, beat) => new Promise((ok, no) => {
  const c = spawn('sh', ['-c', `echo "S $0 $(date +%s%3N)" >> /ledger/log; n=$(grep -c ^S /ledger/log); set -- ${CMDS}; [ $n -le $# ] && shift $((n - 1)) && c=$1 || c=0:0.3
    case $c in hang) sleep 60;; crash) sleep 1; kill -9 $PPID;; *) sleep \${c#*:}; echo "E $0 $(date +%s%3N)" >> /ledger/log; exit \${c%:*};; esac`, String(key)], {stdio: 'ignore', detached: true})
  const t = beat && setInterval(beat, 500); c.on('error', no).on('exit', code => { clearInterval(t); ok(code) })
})
const must = async key => { if (await command(key)) throw new Error('command failed') }
const engines = {
  async pgboss() {
    const {PgBoss} = await import('pg-boss'); const b = new PgBoss({connectionString: DB, max: 4, superviseIntervalSeconds: 1, monitorIntervalSeconds: 1, cronMonitorIntervalSeconds: 1, cronWorkerIntervalSeconds: 1}); b.on('error', e => console.log('error', e.message)); await b.start()
    if (!(await b.getQueue(S))) { await b.createQueue(S, {policy: process.env.POLICY ?? 'exclusive', retryLimit: +(process.env.LIMIT ?? 1), retryDelay: 2, heartbeatSeconds: 10}); await b.schedule(S, '*/3 * * * * *', {}, {precision: 'second', missed: 'once', ...(process.env.POLICY === 'key_strict_fifo' && {singletonKey: S})}) }
    await b.work(S, {pollingIntervalSeconds: .5}, async ([j]) => must(j.id))
    return {pause: () => b.pauseQueue(S), resume: () => b.resumeQueue(S), history: async () => (await b.findJobs(S)).map(j => [j.id.slice(0, 8), j.state, 'retries ' + j.retryCount, JSON.stringify(j.output)?.slice(0, 80)])}
  },
  async dbos() {
    const {DBOS} = await import('@dbos-inc/dbos-sdk'); DBOS.setConfig({name: 'q6', systemDatabaseUrl: DB, logLevel: 'error', applicationVersion: '1', runAdminServer: false})
    const f = DBOS.registerWorkflow(async when => { await DBOS.runStep(() => must(when.toISOString()), {name: 'command', retriesAllowed: true, durableRetries: true, maxAttempts: 2, intervalSeconds: 2}) }, {name: 'job'})
    await DBOS.launch(); await DBOS.registerQueue('one', {globalConcurrency: 1, minPollingIntervalMs: 200})
    if (!(await DBOS.getSchedule(S))) await DBOS.createSchedule({scheduleName: S, workflowFn: f, schedule: '*/3 * * * * *', options: {queueName: 'one'}})
    return {pause: () => DBOS.pauseSchedule(S), resume: () => DBOS.resumeSchedule(S), history: async () => (await DBOS.listWorkflows({})).map(w => [w.workflowID.slice(-24), w.status, 'recoveries ' + w.recoveryAttempts])}
  },
  async bullmq() {
    const {Queue, Worker, withBackend, createPostgresBackend} = await import('bullmq'); const B = withBackend(createPostgresBackend), connection = {connectionString: DB, migrate: true}, q = new B.Queue(S, {connection}); q.on('error', e => console.log('error', e.message)); await q.waitUntilReady()
    if (!(await q.getJobSchedulers()).length) await q.upsertJobScheduler(S, {every: 3000}, {opts: {attempts: 2, backoff: {type: 'fixed', delay: 2000}}})
    new B.Worker(S, j => must(j.id), {connection, concurrency: 1, lockDuration: 2000, stalledInterval: 1000, maxStalledCount: +(process.env.LIMIT ?? 1)}).on('error', e => console.log('error', e.message))
    return {pause: () => q.pause(), resume: () => q.resume(), history: async () => (await q.getJobs()).map(j => [j.id, j.finishedOn ? (j.failedReason ?? 'done') : 'open', 'attempts ' + j.attemptsMade, 'stalled ' + j.stalledCounter])}
  },
  async temporal() {
    const {Client, Connection} = await import('@temporalio/client'), {Worker, NativeConnection, bundleWorkflowCode} = await import('@temporalio/worker'), {Context} = await import('@temporalio/activity')
    const address = process.env.TEMPORAL, client = new Client({connection: await Connection.connect({address})}), schedule = client.schedule.getHandle(NAME), wf = client.workflowService
    if (!existsSync('/ledger/started')) { writeFileSync('/ledger/started', ''); await client.schedule.create({scheduleId: NAME, spec: {intervals: [{every: 3000}]}, policies: {overlap: 'BUFFER_ONE', catchupWindow: '1 day'}, action: {type: 'startWorkflow', workflowType: 'job', workflowId: NAME, taskQueue: NAME, args: [1]}}) }
    const w = await Worker.create({connection: await NativeConnection.connect({address}), taskQueue: NAME, workflowBundle: {codePath: '/app/bundle.js'}, activities: {command: key => command(key, () => Context.current().heartbeat())}}); w.run().catch(e => console.log('error', e.message))
    const open = async () => { const r = []; for await (const x of client.workflow.list({query: `WorkflowType='job' AND ExecutionStatus IN ('Running', 'Paused')`})) if (x.workflowId.startsWith(NAME + '-')) r.push(x); return r }
    const each = async (what, more) => { if (process.env.FLOW) for (const x of await open()) await wf[what]({namespace: 'default', workflowId: x.workflowId, runId: x.runId, identity: 'test', reason: 'test', requestId: String(Date.now()), ...more}).catch(e => console.log('error', what, e.message)) }
    return {pause: async () => { await schedule.pause(); await each('pauseWorkflowExecution') }, resume: async () => { await each('unpauseWorkflowExecution'); await schedule.unpause() }, history: async () => { const r = []; for await (const x of client.workflow.list({query: `WorkflowType='job'`})) if (x.workflowId.startsWith(NAME + '-')) r.push([x.workflowId.slice(-20), x.status.name, 'events ' + x.historyLength]); const d = await schedule.describe(); return [...r, ['missed', d.info.numActionsMissedCatchupWindow, 'skipped', d.info.numActionsSkippedOverlap]] }}
  },
}
const e = await engines[ENGINE](); console.log('ready', Date.now())
http.createServer(async (q, r) => { try { const x = await e[q.url.slice(1)](); r.end(JSON.stringify(x ?? null)) } catch (err) { console.log('error', q.url, err.message); r.statusCode = 500; r.end(err.message) } }).listen(3000)
