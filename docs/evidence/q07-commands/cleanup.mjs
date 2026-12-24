// A stand-in service. Runs one command with one way of cleaning up, next to a healthy neighbour, and reports when it believes that nothing is left.
import {spawn, spawnSync} from 'node:child_process'
import {appendFileSync, readFileSync, readdirSync} from 'node:fs'
const {METHOD, COMMAND} = process.env, sleep = ms => new Promise(r => setTimeout(r, ms)), say = (...x) => appendFileSync('/ledger/service', x.join(' ') + '\n')
const run = (command, uid, marker) => {
  const options = {stdio: 'ignore', detached: true, env: {PATH: process.env.PATH, MARK: marker}}
  if (METHOD === 'user') return spawn('/bin/sh', ['-c', command], {...options, uid: +uid, gid: +uid})
  if (METHOD === 'helper') return spawn('/app/helper', [command], options)
  if (METHOD === 'helper+user') return spawn('/app/helper', [command], {...options, env: {...options.env, CMD_UID: uid}})
  return spawn('sh', ['-c', command], options)
}
const pids = test => readdirSync('/proc').filter(p => /^\d+$/.test(p) && +p !== process.pid).filter(p => { try { return test(p) } catch { return false } })
const alive = p => !/^State:\s+Z/m.test(readFileSync(`/proc/${p}/status`, 'utf8'))
const left = {
  group: child => pids(p => alive(p) && +readFileSync(`/proc/${p}/stat`, 'utf8').split(') ')[1].split(' ')[2] === child.pid),
  marker: () => pids(p => alive(p) && readFileSync(`/proc/${p}/environ`, 'utf8').includes('MARK=job')),
  user: () => pids(p => /^Uid:\s+20001\b/m.test(readFileSync(`/proc/${p}/status`, 'utf8'))),
}
left.helper = left['helper+user'] = () => []      // the helper ends only when nothing is left
const end = {
  group: child => { try { process.kill(-child.pid, 'SIGKILL') } catch {} },
  marker: () => { for (const p of left.marker()) try { process.kill(+p, 'SIGKILL') } catch {} },
  user: () => spawnSync('/bin/sh', ['-c', 'kill -9 -1'], {uid: 20001, gid: 20001}).status === 0,      // the kernel signals every process of this user in one step
}
end.helper = end['helper+user'] = () => {}
const neighbour = run('while :; do echo x >> /ledger/neighbour; sleep .1; done', '20002', 'neighbour')
neighbour.on('exit', () => say('neighbour ended'))
await sleep(500)
const child = run(COMMAND, '20001', 'job'), t = Date.now()
child.on('exit', async (code, signal) => {
  say('exit', code ?? signal, Date.now() - t)
  for (let i = 0; i < 100; i++) { const killed = end[METHOD](child); if ((METHOD !== 'user' || killed) && !left[METHOD](child).length) return say('clean', Date.now() - t); await sleep(20) }
  say('blocked', left[METHOD](child).length)
})
setInterval(() => appendFileSync('/ledger/heartbeat', 'x\n'), 100)
