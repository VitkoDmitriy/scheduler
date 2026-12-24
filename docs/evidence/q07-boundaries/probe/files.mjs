// Q07: can a command with its own number write to a folder that is mounted from outside, such as the ledger of the kill test?
import {spawnSync} from 'node:child_process'
import {statSync} from 'node:fs'
process.umask(0o002)
for (const [name, dir] of Object.entries({'folder of the host, mode 755': '/host755', 'folder of the host, mode 777': '/host777', 'Linux volume, owner 1000, mode 755': '/vol/a', 'Linux volume, owner 1000, mode 777': '/vol/b', 'Linux volume, group of the commands, mode 775': '/vol/c'})) {
  const s = statSync(dir), r = spawnSync('/bin/sh', ['-c', 'echo x >> ledger && stat -c "%u:%g %a" ledger'], {uid: 10001, gid: 20000, cwd: dir, encoding: 'utf8'})
  console.log(`${name} (seen as ${s.uid}:${s.gid} ${(s.mode & 0o777).toString(8)}) | ${r.status ? 'REFUSED' : 'ok, file is ' + r.stdout.trim()}`)
}
