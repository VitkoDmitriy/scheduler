import {proxyActivities, workflowInfo, sleep} from '@temporalio/workflow'
const {command} = proxyActivities({startToCloseTimeout: '1 day', heartbeatTimeout: '2s', retry: {initialInterval: '100ms', maximumInterval: '1s'}})
// native: one workflow per due time, started by a Temporal Schedule. Failures of the command are counted here, crashes are retried by the server.
export async function job(retries) { for (let n = 0; ; n++) { const code = await command(workflowInfo().workflowId); if (!code) return 'success'; if (n >= retries) return 'failed'; await sleep(2000) } }
