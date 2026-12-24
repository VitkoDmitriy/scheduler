// Q07: which files can a nightly job still use on the next day? Three ways to give commands an identity. Day 2 runs in a new container with the same volume.
// Usage inside the container: node identity.mjs <day>
import {spawnSync} from 'node:child_process'
import {mkdirSync, chmodSync, existsSync} from 'node:fs'
process.umask(0o002)
const day = +process.argv[2]
// The pool gives out the lowest free number. On day 2 another schedule is already running, so the job gets the next one.
const uid = {'one user for all': [1000, 1000, 1000], 'pool of numbers': [10000, 10001, 10000], 'number per schedule': [10000, 10000, 10001]}      // job on day 1, job on day 2, another schedule on day 2
const run = (id, dir, command) => spawnSync('/bin/sh', ['-c', command], {uid: id, gid: 20000, cwd: dir, env: {PATH: process.env.PATH, HOME: `/tmp/home-${id}`}, encoding: 'utf8'})
const jobs = {
  'append to a report': ['echo a > report', 'echo b >> report'],
  'private file, such as a token': ['(umask 077; echo secret > token)', 'cat token'],
  'keep times when copying': ['echo a > copy', 'cp -p /etc/hostname copy'],
  'make a script executable': ['echo true > script', 'chmod +x script'],
  'update a git checkout': ['git init -q repo && cd repo && git -c user.name=a -c user.email=a@b commit -q --allow-empty -m a', 'cd repo && git log --oneline'],
  'delete old files': ['mkdir -p old && touch old/x', 'rm -r old'],
}
for (const [name, [first, second, other]] of Object.entries(uid)) {
  const dir = '/data/' + name.replaceAll(' ', '-')
  if (!existsSync(dir)) { mkdirSync(dir); chmodSync(dir, 0o777) }
  for (const [job, commands] of Object.entries(jobs)) {
    const r = run(day === 1 ? first : second, dir, commands[day - 1])
    if (day === 2 || r.status) console.log(`${name} | ${job} | ${r.status ? 'FAILS: ' + r.stderr.trim().split('\n')[0].slice(0, 90) : 'ok'}`)
  }
  if (day === 2) console.log(`${name} | another schedule reads the private file | ${run(other, dir, 'cat token').status ? 'refused' : 'POSSIBLE'}`)
}
