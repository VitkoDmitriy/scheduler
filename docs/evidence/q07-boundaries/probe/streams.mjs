// Q07: 'exit' and 'close' of a command whose helper keeps stdout open. As the service with its restricted rights.
import {spawn} from 'node:child_process'
const uid = 10001, sleep = ms => new Promise(r => setTimeout(r, ms))
const as = (command, stdio) => spawn('/bin/sh', ['-c', command], {uid, gid: 20000, stdio})
const kill = () => new Promise(r => as('kill -9 -1', 'ignore').on('exit', r))
const look = async (name, command, cleanOn) => {
  const t = Date.now(), child = as(command, ['ignore', 'pipe', 'pipe']), seen = {}; let bytes = 0
  child.stdout.on('data', d => bytes += d.length); child.stderr.on('data', () => {})
  for (const e of ['exit', 'close']) child.on(e, () => { seen[e] = Date.now() - t; seen[e + 'Bytes'] = bytes; if (e === cleanOn) kill() })
  while (!seen.close && Date.now() - t < 4000) await sleep(10)
  console.log(`${name} | clean-up on '${cleanOn}' | exit after ${seen.exit} ms, ${seen.exitBytes} bytes read | ${seen.close ? `close after ${seen.close} ms, ${seen.closeBytes} bytes read` : 'close did not come within 4 s, the helper lives on'}`)
  await kill(); await sleep(50)
}
const helper = '(trap "" TERM; setsid sleep 600) & sleep .3; echo done'
await look('no helper', 'echo done', 'exit')
await look('helper holds stdout', helper, 'close')
await look('helper holds stdout', helper, 'exit')
await look('5 MB of output, no helper', 'head -c 5000000 /dev/zero', 'exit')
await look('5 MB of output, helper holds stdout', helper + '; head -c 5000000 /dev/zero', 'exit')
