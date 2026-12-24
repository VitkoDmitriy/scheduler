// Q07: a process limit for each user, set by the shell that starts the command. Usage: node nproc.mjs <one | seven | work | other | killer | shared>
import {spawn} from 'node:child_process'
import {readFileSync, readdirSync} from 'node:fs'
const LIMIT = process.env.LIMIT ?? '512', way = process.argv[2], sleep = ms => new Promise(r => setTimeout(r, ms)), base = +(process.env.USER_BASE ?? 10000 + Math.floor(Math.random() * 40000))
const as = (uid, args, limit = true, out) => new Promise(r => { let text = ''; try { const c = spawn('/bin/sh', limit ? ['-c', `ulimit -p ${LIMIT} && exec /bin/sh -c "$1"`, 'sh', args] : ['-c', args], {uid, gid: 20000, stdio: ['ignore', out ? 'pipe' : 'ignore', out ? 'pipe' : 'ignore'], detached: true}); if (out) for (const s of [c.stdout, c.stderr]) s.on('data', d => { text += d }); c.on('error', e => r(e.code)).on(out ? 'close' : 'exit', (code, s) => r(out ? `${s ?? code} ${text.trim().split('\n')[0].slice(0, 110)}` : s ?? code)) } catch (e) { r(e.code) } })
const left = uid => readdirSync('/proc').filter(p => /^\d+$/.test(p)).filter(p => { try { return new RegExp(`^Uid:\\s+${uid}\\b`, 'm').test(readFileSync(`/proc/${p}/status`, 'utf8')) } catch (e) { if (['ENOENT', 'ESRCH'].includes(e.code)) return false; throw e } }).length
const clean = async uid => { const t = Date.now(); let k; do { k = await as(uid, 'kill -9 -1', false); await sleep(20) } while ((k !== 0 || left(uid)) && Date.now() - t < 5000); return left(uid) || k !== 0 ? `NOT CLEAN (${k})` : `clean after ${Date.now() - t} ms` }
const bomb = 'exec bash -c "while :; do sleep 600 & done" 2>/dev/null', cg = f => readFileSync('/sys/fs/cgroup/' + f, 'utf8').trim()
if (way === 'one' || way === 'seven') {
  const bombs = Array.from({length: way === 'one' ? 1 : 7}, (_, i) => base + i); let ended = 0; for (const u of bombs) as(u, bomb).then(() => { ended++ })
  let ok = 0, no = 0, longest = 0; const until = Date.now() + 7000
  while (Date.now() < until) { const t = Date.now(); (await as(base + 100, 'node -e "0" && (true | true)')) === 0 ? ok++ : no++; longest = Math.max(longest, Date.now() - t) }
  if (bombs.some(u => left(u) < +LIMIT)) { console.log('not the planned load'); process.exit(1) }
  console.log(`${way} of 8 places fill up | processes of each: ${bombs.map(left).join(' ')} | all in the container ${cg('pids.current')} of ${cg('pids.max')}, ${Math.round(cg('memory.current') / 1e6)} MB | neighbour: ${ok} runs ok, ${no} failed, longest ${longest} ms | commands ended by themselves: ${ended} | ${(await Promise.all(bombs.map(clean))).join(', ')}`)
}
if (way === 'work') for (const [name, c] of [['node', 'node -e "setTimeout(()=>{},700)"'], ['8 workers in one node', 'node -e "const {Worker}=require(\'worker_threads\');for(let i=0;i<8;i++)new Worker(\'setTimeout(()=>{},700)\',{eval:true})"'], ['12 node processes at once', 'for i in 1 2 3 4 5 6 7 8 9 10 11 12; do node -e "setTimeout(()=>{},700)" & p="$p $!"; done; for q in $p; do wait $q || exit 1; done'], ['npm that runs a script', 'mkdir -p $HOME/x && cd $HOME/x && echo "{\\"scripts\\":{\\"test\\":\\"node -e 0\\"}}" > package.json && npm test']]) {
  let peak = 0; const watch = setInterval(() => { let n = 0; for (const p of readdirSync('/proc')) try { const s = readFileSync(`/proc/${p}/status`, 'utf8'); if (new RegExp(`^Uid:\\s+${base}\\b`, 'm').test(s)) n += +s.match(/^Threads:\s+(\d+)/m)[1] } catch {} peak = Math.max(peak, n) }, 20)
  const end = await Promise.race([as(base, `export HOME=/tmp/h; ${c}`, true, true), sleep(8000).then(() => 'NEVER, hangs for 8 s')]); await clean(base); clearInterval(watch); console.log(`limit ${LIMIT} | ${name} | exit ${end.slice(0, 90)} | most processes and threads at once ${peak}`)
}
if (way === 'other') { console.log(`${process.env.NAME} | user ${base} | ${process.env.BOMB ? (as(base, bomb), await sleep(6000), `fills up: ${left(base)} processes`) : (await sleep(4000), `a small command: ${await as(base, 'true | true; node -e "console.log(1)"', true, true)}`)}`) }
if (way === 'killer') for (let i = 0; i < 8; i++) {      // the limit comes from the container and so also holds for the process that cleans up
  const u = base + i * 2; as(u, 'exec bash -c "while :; do sleep 600 & done" 2>/dev/null', false); for (let n = 0; left(u) < +LIMIT && n < 200; n++) await sleep(50); if (left(u) < +LIMIT) { console.log('not the planned load'); process.exit(1) }; await sleep(300)
  const t = Date.now(); let tries = 0, k; const seen = []; do { tries++; k = await as(u, 'kill -9 -1', false); seen.push(k); await sleep(20) } while ((k !== 0 || left(u)) && Date.now() - t < 5000)
  console.log(`limit set for the container | another command meanwhile ${await as(u + 1, 'true | true', false)} | clean-up: ${left(u) || k !== 0 ? 'NOT CLEAN' : 'clean'} after ${tries} tries, answers ${[...new Set(seen)]}`)
}
if (way === 'shared') {      // another container keeps more processes of the same user than the limit allows. Can this one still end its own command?
  const c = spawn('/bin/sh', process.env.BY === 'shell' ? ['-c', `ulimit -p ${LIMIT} && exec /bin/sh -c "$1"`, 'sh', 'sleep 60'] : ['-c', 'sleep 60'], {uid: base, gid: 20000, stdio: 'ignore', detached: true}); let start = 'starts'; c.on('error', e => { start = `cannot start (${e.code})` }); await sleep(5000)
  const seen = []; for (let i = 0; i < 5; i++) { seen.push(await as(base, 'kill -9 -1', false)); await sleep(100) }
  console.log(`limit set by ${process.env.BY === 'shell' ? 'the shell that starts the command' : 'the container'} | a command ${start} while others use the same number | clean-up: ${left(base) ? 'NOT CLEAN' : 'clean'}, answers ${seen.join(' ')}`)
}
process.exit()
