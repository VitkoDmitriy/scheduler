#!/usr/bin/env node
/**
 * Q10 Step 2 Experiment (architect-audit)
 * Hypothesis: if the service waits after `exit` for the end of both streams, at most 100 ms,
 * the last line of stderr is no longer lost, and the wait is normally a few milliseconds.
 *
 * Variants:
 *   - no_wait:    snapshot stderr immediately in child.on('exit') and destroy streams
 *   - wait_100ms: in child.on('exit'), start cleanup (for detached_holder) immediately and wait
 *                 for both stdout & stderr 'end' (or 100 ms timeout), then snapshot & destroy.
 *
 * Kinds (Node 24, 8 concurrent commands, 48 ends per kind and variant):
 *   1. short_fail:      writes final marker line to stderr and exits 1
 *   2. flood_64m_sh:    shell writes 32 MiB stdout + 32 MiB stderr (64 MiB total) + final marker
 *                       line on stderr, drained continuously into 8 KiB tail ring buffers, exits 1
 *   3. flood_64m_bin:   single process writes 64 MiB stdout + final marker line on stderr and
 *                       exits 1 immediately (no shell wait between final write and exit)
 *   4. detached_holder: spawns a detached child (setsid sleep 30) inheriting stdout & stderr,
 *                       writes final marker line to stderr, exits 1; at `exit`, cleanup immediately
 *                       kills the leftover process (as in Q07).
 */
import { spawn } from 'node:child_process';
import { mkdtempSync, readFileSync, rmSync, existsSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { performance } from 'node:perf_hooks';

const CONCURRENCY = 8;
const RUNS_PER_CELL = 48; // >= 40 ends per kind and variant
const TAIL_BYTES = 8192;
const MARKER = 'ERR_LAST_LINE_MARKER_Q10';
const tmpDir = mkdtempSync(join(tmpdir(), 'q10-exp-'));

function makeRing(limit) {
  let buf = Buffer.alloc(0);
  let total = 0;
  return {
    push(chunk) {
      total += chunk.length;
      if (chunk.length >= limit) {
        buf = chunk.subarray(chunk.length - limit);
      } else {
        const comb = Buffer.concat([buf, chunk]);
        buf = comb.length > limit ? comb.subarray(comb.length - limit) : comb;
      }
    },
    text() { return buf.toString('utf8'); },
    bytes() { return total; },
  };
}

function runOne(kind, variant, id) {
  return new Promise((resolve) => {
    const pidFile = join(tmpDir, `holder-${kind}-${variant}-${id}.pid`);
    let child;
    if (kind === 'short_fail') {
      child = spawn('/bin/sh', ['-c', `printf '%s\\n' '${MARKER}' >&2; exit 1`], { stdio: ['ignore', 'pipe', 'pipe'] });
    } else if (kind === 'flood_64m_sh') {
      // 32 MiB stdout + 32 MiB stderr (= 64 MiB total) + final marker line on stderr
      const cmd = `dd if=/dev/zero bs=65536 count=512 2>/dev/null; { dd if=/dev/zero bs=65536 count=512 2>/dev/null; } >&2; printf '%s\\n' '${MARKER}' >&2; exit 1`;
      child = spawn('/bin/sh', ['-c', cmd], { stdio: ['ignore', 'pipe', 'pipe'] });
    } else if (kind === 'flood_64m_bin') {
      // Single process writing 32 MiB stdout + 32 MiB stderr + final marker on stderr via writeSync then exit(1)
      const js = `const fs=require('fs');const b=Buffer.alloc(65536,65);` +
        `for(let i=0;i<512;i++)fs.writeSync(1,b);` +
        `for(let i=0;i<512;i++)fs.writeSync(2,b);` +
        `fs.writeSync(2,'${MARKER}\\n');process.exit(1);`;
      child = spawn(process.execPath, ['-e', js], { stdio: ['ignore', 'pipe', 'pipe'] });
    } else if (kind === 'detached_holder') {
      const cmd = `setsid sleep 30 & echo $! > '${pidFile}'; printf '%s\\n' '${MARKER}' >&2; exit 1`;
      child = spawn('/bin/sh', ['-c', cmd], { stdio: ['ignore', 'pipe', 'pipe'] });
    }

    const outRing = makeRing(TAIL_BYTES);
    const errRing = makeRing(TAIL_BYTES);
    let outEnded = false;
    let errEnded = false;
    let settled = false;
    let exitAt = null;
    let timer = null;

    const cleanupHolder = () => {
      if (kind !== 'detached_holder') return;
      try {
        if (existsSync(pidFile)) {
          const hpid = Number(readFileSync(pidFile, 'utf8').trim());
          if (Number.isInteger(hpid) && hpid > 1) {
            try { process.kill(hpid, 'SIGKILL'); } catch {}
          }
        }
      } catch {}
    };

    const finish = (timedOut) => {
      if (settled) return;
      settled = true;
      if (timer) clearTimeout(timer);
      const waitMs = exitAt === null ? 0 : performance.now() - exitAt;
      const errText = errRing.text();
      const missing = !errText.includes(MARKER);
      const totalBytes = outRing.bytes() + errRing.bytes();
      try { child.stdout.destroy(); } catch {}
      try { child.stderr.destroy(); } catch {}
      cleanupHolder();
      resolve({ missing, waitMs, timedOut, totalBytes, outEnded, errEnded });
    };

    child.stdout.on('data', (c) => outRing.push(c));
    child.stderr.on('data', (c) => errRing.push(c));
    child.stdout.on('end', () => {
      outEnded = true;
      if (exitAt !== null && variant === 'wait_100ms' && errEnded) finish(false);
    });
    child.stderr.on('end', () => {
      errEnded = true;
      if (exitAt !== null && variant === 'wait_100ms' && outEnded) finish(false);
    });

    child.on('exit', () => {
      exitAt = performance.now();
      cleanupHolder();
      if (variant === 'no_wait') {
        finish(false);
      } else {
        if (outEnded && errEnded) {
          finish(false);
        } else {
          timer = setTimeout(() => finish(true), 100);
        }
      }
    });
  });
}

async function runCell(kind, variant) {
  const results = [];
  let nextId = 0;
  async function worker() {
    while (true) {
      const id = nextId++;
      if (id >= RUNS_PER_CELL) break;
      results.push(await runOne(kind, variant, id));
    }
  }
  const t0 = performance.now();
  await Promise.all(Array.from({ length: CONCURRENCY }, () => worker()));
  const elapsedS = (performance.now() - t0) / 1000;
  const missing = results.filter((r) => r.missing).length;
  const timedOut = results.filter((r) => r.timedOut).length;
  const waits = results.map((r) => r.waitMs).sort((a, b) => a - b);
  const p50 = waits[Math.floor(waits.length * 0.5)];
  const p95 = waits[Math.floor(waits.length * 0.95)];
  const maxW = waits[waits.length - 1];
  const minBytes = Math.min(...results.map((r) => r.totalBytes));
  return { kind, variant, n: results.length, missing, timedOut, p50, p95, maxW, minBytes, elapsedS };
}

console.log(`Node ${process.version} | platform=${process.platform} ${process.arch} | concurrency=${CONCURRENCY} | runs_per_cell=${RUNS_PER_CELL}`);
const kinds = ['short_fail', 'flood_64m_sh', 'flood_64m_bin', 'detached_holder'];
const variants = ['no_wait', 'wait_100ms'];
const tAll = performance.now();
for (const kind of kinds) {
  for (const variant of variants) {
    const r = await runCell(kind, variant);
    console.log(
      `${r.kind.padEnd(16)} ${r.variant.padEnd(11)} n=${r.n} missing=${String(r.missing).padStart(2)}/${r.n} ` +
      `timedOut=${String(r.timedOut).padStart(2)} wait_ms(p50/p95/max)=${r.p50.toFixed(2)}/${r.p95.toFixed(2)}/${r.maxW.toFixed(2)} ` +
      `min_B=${r.minBytes} elapsed=${r.elapsedS.toFixed(2)}s`
    );
  }
}
console.log(`Total elapsed: ${((performance.now() - tAll) / 1000).toFixed(2)}s`);
rmSync(tmpDir, { recursive: true, force: true });
