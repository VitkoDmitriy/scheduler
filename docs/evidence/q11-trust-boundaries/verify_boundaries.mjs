import { execFileSync } from 'node:child_process';
import http from 'node:http';
import fs from 'node:fs';

const APP_DIR = 'app';
const PROJECT = 'audit-sec-778';
const PORT = 39147;
const ENV = { ...process.env, SCHEDULER_PORT: String(PORT) };

function compose(...args) {
  return execFileSync('docker', ['compose', '-p', PROJECT, ...args], {
    cwd: APP_DIR,
    env: ENV,
    encoding: 'utf8',
    stdio: ['ignore', 'pipe', 'pipe'],
  });
}

function rawHttp({ method, path, headers = {}, body = undefined }) {
  return new Promise((resolve, reject) => {
    const req = http.request(
      { host: '127.0.0.1', port: PORT, method, path, headers },
      (res) => {
        const chunks = [];
        res.on('data', (c) => chunks.push(c));
        res.on('end', () => {
          resolve({
            status: res.statusCode,
            headers: res.headers,
            body: Buffer.concat(chunks).toString('utf8'),
          });
        });
      },
    );
    req.on('error', reject);
    if (body !== undefined) req.write(body);
    req.end();
  });
}

async function waitHealth(maxMs = 30_000) {
  const deadline = Date.now() + maxMs;
  while (Date.now() < deadline) {
    try {
      const r = await rawHttp({ method: 'GET', path: '/healthz' });
      if (r.status === 200) return r;
    } catch {}
    await new Promise((r) => setTimeout(r, 300));
  }
  throw new Error('service did not become healthy');
}

async function waitAttemptDone(id, maxMs = 20_000) {
  const deadline = Date.now() + maxMs;
  while (Date.now() < deadline) {
    const r = await rawHttp({ method: 'GET', path: `/schedules/${id}/history` });
    const data = JSON.parse(r.body);
    const occ = data.entries?.find((e) => e.type === 'occurrence');
    if (occ && ['succeeded', 'failed'].includes(occ.state)) return occ;
    await new Promise((r) => setTimeout(r, 300));
  }
  throw new Error(`schedule ${id} did not finish`);
}

const out = [];
const log = (...a) => {
  const line = a.join(' ');
  out.push(line);
  console.log(line);
};

try {
  log('=== Starting isolated 778e001 Compose stack ===');
  compose('up', '-d', '--build');
  await waitHealth();
  log('Service healthy on 127.0.0.1:' + PORT);

  // Create a baseline synthetic schedule (paused right after) to test cross-origin & DB tampering
  const baseBody = JSON.stringify({
    name: 'baseline-synthetic',
    command: 'echo baseline-ok',
    intervalSeconds: 3600,
    env: { SYNTHETIC_SECRET: 'demo-value-123' },
  });
  const baseRes = await rawHttp({
    method: 'POST',
    path: '/schedules',
    headers: { 'content-type': 'application/json', 'content-length': Buffer.byteLength(baseBody) },
    body: baseBody,
  });
  const baseId = JSON.parse(baseRes.body).id;
  log(`Created baseline schedule: ${baseId} (status=${baseRes.status})`);

  // --- PART (b): Host header & CORS simple-request checks ---
  log('\n=== PART (b): Host header validation (DNS rebinding server-side check) ===');
  for (const tc of [
    { name: 'GET /healthz with foreign Host', method: 'GET', path: '/healthz', headers: { host: 'rebind.example:3000' } },
    { name: 'GET /export with foreign Host', method: 'GET', path: '/export', headers: { host: 'rebind.example:3000' } },
    {
      name: 'POST /schedules with foreign Host + JSON',
      method: 'POST',
      path: '/schedules',
      headers: { host: 'rebind.example:3000', 'content-type': 'application/json' },
      body: JSON.stringify({ name: 'via-foreign-host', command: 'echo host-check', intervalSeconds: 3600 }),
    },
  ]) {
    const r = await rawHttp({
      method: tc.method,
      path: tc.path,
      headers: {
        ...tc.headers,
        ...(tc.body ? { 'content-length': Buffer.byteLength(tc.body) } : {}),
      },
      body: tc.body,
    });
    log(`  [${tc.name}] -> HTTP ${r.status}, ACAO=${r.headers['access-control-allow-origin'] ?? 'none'}, body=${r.body.slice(0, 120)}`);
    if (tc.method === 'POST' && r.status === 201) {
      const createdId = JSON.parse(r.body).id;
      await rawHttp({ method: 'DELETE', path: `/schedules/${createdId}` });
    }
  }

  log('\n=== PART (b): CORS preflight & simple-request checks (all state-changing routes) ===');
  const jsonPayload = JSON.stringify({ command: 'echo cors', intervalSeconds: 3600 });
  const importPayload = JSON.stringify({ version: 1, schedules: [{ command: 'echo cors', intervalSeconds: 3600 }] });
  const corsCases = [
    { name: 'OPTIONS /schedules (preflight)', method: 'OPTIONS', path: '/schedules', headers: { origin: 'http://evil.example', 'access-control-request-method': 'POST', 'access-control-request-headers': 'content-type' } },
    { name: 'POST /schedules text/plain (simple)', method: 'POST', path: '/schedules', headers: { origin: 'http://evil.example', 'content-type': 'text/plain' }, body: jsonPayload },
    { name: 'POST /schedules form-urlencoded (simple)', method: 'POST', path: '/schedules', headers: { origin: 'http://evil.example', 'content-type': 'application/x-www-form-urlencoded' }, body: 'command=echo&intervalSeconds=60' },
    { name: 'POST /schedules multipart/form-data (simple)', method: 'POST', path: '/schedules', headers: { origin: 'http://evil.example', 'content-type': 'multipart/form-data; boundary=x' }, body: '--x--\r\n' },
    { name: 'POST /schedules no Content-Type', method: 'POST', path: '/schedules', headers: { origin: 'http://evil.example' }, body: jsonPayload },
    { name: 'POST /import text/plain (simple)', method: 'POST', path: '/import', headers: { origin: 'http://evil.example', 'content-type': 'text/plain' }, body: importPayload },
    { name: 'POST /import form-urlencoded (simple)', method: 'POST', path: '/import', headers: { origin: 'http://evil.example', 'content-type': 'application/x-www-form-urlencoded' }, body: 'version=1' },
    { name: 'POST /import multipart/form-data (simple)', method: 'POST', path: '/import', headers: { origin: 'http://evil.example', 'content-type': 'multipart/form-data; boundary=x' }, body: '--x--\r\n' },
    { name: 'POST /import no Content-Type', method: 'POST', path: '/import', headers: { origin: 'http://evil.example' }, body: importPayload },
    { name: 'POST /schedules/<known-id>/pause no Content-Type (simple)', method: 'POST', path: `/schedules/${baseId}/pause`, headers: { origin: 'http://evil.example' } },
    { name: 'POST /schedules/<known-id>/resume text/plain (simple)', method: 'POST', path: `/schedules/${baseId}/resume`, headers: { origin: 'http://evil.example', 'content-type': 'text/plain' }, body: '' },
    { name: 'POST /schedules/<known-id>/pause form-urlencoded (simple)', method: 'POST', path: `/schedules/${baseId}/pause`, headers: { origin: 'http://evil.example', 'content-type': 'application/x-www-form-urlencoded' }, body: 'a=1' },
    { name: 'POST /schedules/<known-id>/pause multipart/form-data (simple)', method: 'POST', path: `/schedules/${baseId}/pause`, headers: { origin: 'http://evil.example', 'content-type': 'multipart/form-data; boundary=x' }, body: '--x--\r\n' },
    { name: 'POST /schedules/<random-id>/pause text/plain (unknown ID)', method: 'POST', path: '/schedules/00000000-0000-4000-8000-000000000001/pause', headers: { origin: 'http://evil.example', 'content-type': 'text/plain' }, body: '' },
    { name: 'OPTIONS /schedules/<known-id> DELETE (preflight)', method: 'OPTIONS', path: `/schedules/${baseId}`, headers: { origin: 'http://evil.example', 'access-control-request-method': 'DELETE' } },
  ];
  for (const tc of corsCases) {
    const r = await rawHttp({
      method: tc.method,
      path: tc.path,
      headers: {
        ...tc.headers,
        ...(tc.body !== undefined ? { 'content-length': Buffer.byteLength(tc.body) } : {}),
      },
      body: tc.body,
    });
    log(`  [${tc.name}] -> HTTP ${r.status}, ACAO=${r.headers['access-control-allow-origin'] ?? 'none'}, body=${r.body.slice(0, 100)}`);
  }

  // --- PART (a): Scheduled command accessing PostgreSQL using built-in image tools ---
  log('\n=== PART (a): Scheduled command accessing PostgreSQL with built-in Node + /app/node_modules/pg ===');
  const probeScript = [
    'node -e \'',
    'const { Client } = require("/app/node_modules/pg");',
    'const fs = require("node:fs");',
    '(async () => {',
    '  let procEnvReadable = false;',
    '  try { fs.readFileSync("/proc/1/environ"); procEnvReadable = true; } catch {}',
    '  const c = new Client("postgres://scheduler:scheduler@db:5432/scheduler");',
    '  await c.connect();',
    '  const role = (await c.query("select current_user, rolsuper from pg_roles where rolname = current_user")).rows[0];',
    '  const scheds = (await c.query("select count(*)::int as n, array_agg(name) as names, array_agg(env) as envs from schedules")).rows[0];',
    '  const occBefore = (await c.query("select count(*)::int as n from occurrences")).rows[0].n;',
    '  const attBefore = (await c.query("select count(*)::int as n from attempts")).rows[0].n;',
    '  const ownBefore = (await c.query("select number::text from ownership")).rows[0].number;',
    '  await c.query("begin");',
    '  const delRes = await c.query("delete from attempts");',
    '  const updRes = await c.query("update occurrences set outcome = $1", ["succeeded"]);',
    '  await c.query("rollback");',
    '  const ins = await c.query("insert into skipped_ranges (schedule_id, first_due_at, last_due_at, due_times, reason, decided_at) select id, now(), now(), 42, $1, now() from schedules where name = $2 returning schedule_id", ["deleted", "baseline-synthetic"]);',
    '  const bump = await c.query("update ownership set number = number + 1 returning number::text");',
    '  const summary = JSON.stringify({ uid: process.getuid(), gid: process.getgid(), procEnvReadable, role, schedCount: scheds.n, sawEnvSecret: JSON.stringify(scheds.envs).includes("demo-value-123"), occBefore, attBefore, canDeleteAttemptsRows: delRes.rowCount, canUpdateOccurrencesRows: updRes.rowCount, insertedFakeSkippedFor: ins.rows[0]?.schedule_id ?? null, ownershipBefore: ownBefore, ownershipAfter: bump.rows[0]?.number });',
    '  fs.writeFileSync("/data/probe-result.json", summary);',
    '  console.log(summary);',
    '  await c.end();',
    '})().catch(e => { console.error(e.message); process.exit(1); });',
    '\'',
  ].join(' ');

  const probeBody = JSON.stringify({
    name: 'db-boundary-probe',
    command: probeScript,
    intervalSeconds: 3600,
  });
  // Create with intervalSeconds: 1 so it runs once immediately, then pause it!
  const probeBodyRun = JSON.stringify({
    name: 'db-boundary-probe',
    command: probeScript,
    intervalSeconds: 1,
  });
  const probeCreate = await rawHttp({
    method: 'POST',
    path: '/schedules',
    headers: { 'content-type': 'application/json', 'content-length': Buffer.byteLength(probeBodyRun) },
    body: probeBodyRun,
  });
  const probeId = JSON.parse(probeCreate.body).id;
  log(`Created probe schedule: ${probeId}`);

  await new Promise((r) => setTimeout(r, 3500));
  await waitHealth(20_000);
  await rawHttp({ method: 'POST', path: `/schedules/${probeId}/pause` });
  const logsAfter = compose('logs', '--tail=60', 'scheduler');
  const probeFile = compose('exec', '-T', 'scheduler', 'cat', '/data/probe-result.json').trim();
  const baseHist = await rawHttp({ method: 'GET', path: `/schedules/${baseId}/history` });
  log('Probe /data/probe-result.json:');
  log('  ' + probeFile);
  log('Baseline history after probe (check for forged skipped range dueTimes=42):');
  log('  ' + baseHist.body);
  log('Scheduler logs excerpt (checking for ownership takeover exit):');
  for (const line of logsAfter.split('\n').filter((l) => /owner|taken over|fatal|stopping|interrupted/i.test(l)).slice(-10)) {
    log('  ' + line);
  }
} finally {
  log('\n=== Cleaning up isolated Compose stack ===');
  try {
    compose('down', '--volumes', '--remove-orphans');
    log('Cleanup complete.');
  } catch (e) {
    log('Cleanup error: ' + e.message);
  }
  fs.writeFileSync(
    'verify_boundaries.out',
    out.join('\n') + '\n',
  );
}
