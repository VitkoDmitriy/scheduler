// Candidate 4: Temporal. One workflow per schedule holds everything: state, history, waiting, retrying, recovering.
import {allHandlersFinished, condition, continueAsNew, defineQuery, defineSignal, defineUpdate, proxyActivities, setHandler, workflowInfo} from '@temporalio/workflow'
const {command} = proxyActivities({startToCloseTimeout: '365 days', heartbeatTimeout: '2s', retry: {initialInterval: '100ms', maximumInterval: '1s'}})
const {record} = proxyActivities({startToCloseTimeout: '2s', retry: {initialInterval: '200ms', maximumInterval: '1s'}})
export async function schedule({ANCHOR, PERIOD, WAIT, RETRIES, ROUNDS}, id, state = 'active', cursor = ANCHOR - PERIOD) {
  let open = null, launching = 0, attempts = 0, unsaved = []
  const lastDue = () => ANCHOR + Math.floor((Date.now() - ANCHOR) / PERIOD) * PERIOD
  const skip = (upTo, why) => {
    const first = cursor + PERIOD
    if (upTo < first) return
    unsaved.push({key: `gap ${first}`, first, last: upTo, count: (upTo - first) / PERIOD + 1, why})
    cursor = upTo
  }
  setHandler(defineQuery('history'), () => ({state, unsaved: open ? [...unsaved, open] : unsaved}))
  setHandler(defineSignal('launched'), n => { if (n === launching) launching = 0 })
  setHandler(defineUpdate('change'), async to => {
    await condition(() => !launching)      // the command may already be on its way to the worker
    if (state === 'deleted' && to !== 'deleted') return 409
    if (state === to) return 200
    skip(lastDue(), state === 'paused' ? 'paused' : (open ? 'busy, ' : '') + to)
    state = to
    return 200
  })
  const close = () => {
    const states = open.attempts.map(a => a.state)
    const end = ['success', 'failed', 'interrupted'].find(s => states.includes(s)) ?? 'not started'
    open.state = end === 'interrupted' ? 'unknown' : end
    unsaved.push(open)
    open = null
  }
  const save = async () => { for (let rows; (rows = [...unsaved]).length;) { await record(id, state, rows); unsaved = unsaved.filter(r => !rows.includes(r)) } }
  for (let round = 0; state !== 'deleted';) {
    await save()
    if (round >= ROUNDS || workflowInfo().continueAsNewSuggested) {      // the engine limits how long one history may get
      await condition(allHandlersFinished)
      if (!unsaved.length && state !== 'deleted') await continueAsNew({ANCHOR, PERIOD, WAIT, RETRIES, ROUNDS}, id, state, cursor)
      continue
    }
    if (state === 'paused') { await condition(() => state !== 'paused'); continue }
    const due = lastDue()
    if (due <= cursor) { await condition(() => state !== 'active', due + PERIOD - Date.now()); continue }
    skip(due - PERIOD, 'newer')
    cursor = due
    round++
    open = {key: `occurrence ${due}`, due, state: 'open', attempts: []}
    for (let failures = 0; ;) {
      await condition(() => state !== 'paused')
      if (state === 'deleted') break
      const attempt = {due, state: 'running'}
      open.attempts.push(attempt)
      launching = ++attempts
      const {state: outcome, ended} = await command(id, due, attempts)
      attempt.state = outcome
      launching = 0
      if (attempt.state === 'success' || attempt.state === 'failed' && ++failures > RETRIES) break
      if (attempt.state === 'failed') await condition(() => state === 'deleted', Math.max(1, ended + WAIT - Date.now()))      // from the end of the command, also if the result arrives late
    }
    close()
  }
  await save()
  await record(id, state, [])
}
