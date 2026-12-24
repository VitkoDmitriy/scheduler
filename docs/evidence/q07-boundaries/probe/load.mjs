// Q07: eight equal jobs with 4 or 8 places. Usage: node load.mjs <cpu | wait>
import {spawn} from 'node:child_process'
import {readFileSync} from 'node:fs'
const kind = process.argv[2], body = kind === 'cpu' ? 'const a=Buffer.alloc(1e8,1);let x=0;const c=process.cpuUsage();while(process.cpuUsage(c).user<1.5e6)x++' : 'const a=Buffer.alloc(1e8,1);setTimeout(()=>{},1500)'
for (const places of [4, 8]) {
  const t = Date.now(); let running = 0, peak = 0; const took = []; const queue = Array(8).fill(0)
  const watch = setInterval(() => { peak = Math.max(peak, +readFileSync('/sys/fs/cgroup/memory.current', 'utf8')) }, 50)
  await new Promise(done => { const next = () => { if (!queue.length && !running) return done(); while (running < places && queue.length) { queue.pop(); running++; const s = Date.now(); spawn('node', ['-e', body], {stdio: 'ignore'}).on('exit', code => { if (code !== 0) { console.log('a job failed'); process.exit(1) } took.push(Date.now() - s); running--; next() }) } }; next() })
  clearInterval(watch); console.log(`${kind} | ${places} places | all done after ${((Date.now() - t) / 1000).toFixed(1)} s | one job ${(Math.max(...took) / 1000).toFixed(1)} s | peak memory ${Math.round(peak / 1e6)} MB`)
}
