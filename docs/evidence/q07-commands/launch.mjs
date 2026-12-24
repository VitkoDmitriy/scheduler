// Q07: how Node.js reports a launch as another user, in a container with no-new-privileges.
import {spawn} from 'node:child_process'
import {mkdirSync} from 'node:fs'
mkdirSync('/closed', {mode: 0o700})
const look = (name, options, command, shell = '/bin/sh') => new Promise(r => {
  let p
  try { p = spawn(shell, ['-c', command], {uid: 20001, gid: 20000, cwd: '/tmp', ...options}) } catch (e) { console.log(`${name}: not started, thrown at once: ${e.code}`); return r() }
  let out = '', failed
  p.stdout?.on('data', d => out += d); p.stderr?.on('data', d => out += d)
  p.on('error', e => { failed = e.code }).on('close', c => { console.log(`${name}: ${failed ? 'not started, ' + failed : 'exit ' + c} ${JSON.stringify(out.trim())}`); r() })
})
await look('normal', {}, 'id -u; id -G; grep NoNew /proc/self/status')
await look('directory missing', {cwd: '/nope'}, 'pwd')
await look('directory closed to the user', {cwd: '/closed'}, 'pwd; ls')
await look('shell missing', {}, 'pwd', '/bin/nope')
await look('arguments too large', {}, 'x'.repeat(200000))
await look('program missing', {}, 'nope')
await look('program with the setuid flag', {}, 'su -c id < /dev/null')
