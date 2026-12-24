// The same for every candidate: the command, the clock, the HTTP contract.
import http from 'node:http'
import {spawn} from 'node:child_process'
export const PERIOD = 3000, WAIT = +(process.env.WAIT ?? 2000), RETRIES = 1, ANCHOR = +process.env.ANCHOR
export const sleep = ms => new Promise(r => setTimeout(r, ms))
export const lastDue = now => ANCHOR + Math.floor((now - ANCHOR) / PERIOD) * PERIOD
// Resolves as soon as the process exists. `ended` resolves with the exit code.
export const launch = async (id, due) => {
  if (process.env.GAP) await sleep(+process.env.GAP)      // only for gaps.py: a slow launch
  return start(id, due)
}
const start = (id, due) => new Promise((ok, no) => {
  const child = spawn('sh', ['-c', `LOG=$1; echo "S $0 $(date +%s%3N) $SCHEDULER_IDEMPOTENCY_KEY" >> /ledger/$1; n=$(grep -c ^S /ledger/$1); set -- ${id === 's' ? process.env.CMDS : ''}
    [ $n -le $# ] && shift $((n - 1)) && c=$1 || c=${id === 's' ? '0:0.3' : process.env.OTHERS ?? '0:0.3'}
    case $c in hang) sleep 60;; crash) sleep 1; kill -9 $PPID;; *) sleep \${c#*:}; echo "E $0 $(date +%s%3N) \${c%:*}" >> /ledger/$LOG; exit \${c%:*};; esac`, String(due), id], {stdio: 'ignore', detached: true, env: {...process.env, SCHEDULER_IDEMPOTENCY_KEY: `${id}/${new Date(due).toISOString()}`}})
  const ended = new Promise(r => child.on('exit', r))
  child.on('error', no).on('spawn', () => ok({ended}))
})
export const serve = ({create, change, history}) => http.createServer(async (q, r) => {
  const [, id, action] = q.url.split('/'), to = {pause: 'paused', resume: 'active', delete: 'deleted'}[action]
  try { if (action === 'create') { await create(id); r.end() } else if (to) { r.statusCode = await change(id, to); r.end() } else r.end(JSON.stringify(await history(id))) } catch (e) { r.statusCode = 503; r.end(e.message) }
}).listen(3000)
