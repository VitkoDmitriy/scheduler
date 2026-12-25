// Workload A with the pure rules of the product, for different lengths of a restart. No containers.
import * as rules from '../../../../src/crash-loops.ts';
const [beat, runs] = [Number(process.argv[2] ?? 1000), Number(process.argv[3] ?? 1000)];
const NEW = { strikes: 0, interruptions: 0, since: null, lastInterruptedAt: null, lastRunMs: null, deadline: null, heldUntil: null };
const KINDS = [['culprit', 3000, 2000], ['fast', 2000, 200], ['medium', 6000, 2000], ['long', 30000, 10000]] as const;
function one(restart: number) {
  const all: any[] = KINDS.map(([name, period, length]) => ({ name, period, length, trouble: NEW, last: -Infinity, owed: null, startedAt: null, freeAt: 0, worst: 0 })).sort(() => Math.random() - 0.5);
  let lives = [{ beganAt: -2000, seenAt: 0 }], killAt = Infinity, crashes = 0;
  const phase = Math.random() * beat;
  const more = () => ({ lives, longestLimitMs: 3_600_000 });
  for (let now = 0; now < 110_000; now += 10) {
    if (now >= killAt) {
      const life = lives.at(-1)!; const died = Math.max(life.beganAt, life.beganAt + Math.floor((now - life.beganAt) / beat) * beat);
      lives[lives.length - 1] = { ...life, seenAt: died }; crashes += 1;
      const back = Math.round((now + restart * (0.9 + 0.2 * Math.random())) / 10) * 10; lives = [...lives, { beganAt: back, seenAt: back }];
      const hit = all.filter((s) => s.startedAt !== null);
      const others = all.filter((s) => s.startedAt === null).map((s) => s.trouble.heldUntil ?? 0);
      for (const [s, t] of rules.judgeInterruptions(hit, { diedAt: died, now: back, ...more(), othersHeldUntil: others })) s.trouble = t;
      for (const s of hit) { s.startedAt = null; s.owed.attempts += 1; }
      killAt = Infinity; now = back;
    }
    for (const s of all) {
      if (s.startedAt !== null && now >= s.startedAt + s.length) {
        if (s.owed.due < 60_000) s.worst = Math.max(s.worst, now - s.owed.due);
        s.trouble = rules.afterSuccess(s.trouble, { endedAt: now, isFirstAttempt: s.owed.attempts === 0, ...more(), othersHeldUntil: all.filter((o) => o !== s).map((o) => o.trouble.heldUntil ?? 0) });
        s.last = s.owed.due; s.owed = null; s.startedAt = null; s.freeAt = now;
      }
      const due = Math.floor(now / s.period) * s.period;
      if (!s.owed && due > s.last) { s.owed = { due, attempts: 0 }; s.trouble = rules.afterAcceptance(s.trouble, { now, couldStartAt: Math.max(due, s.freeAt), ...more(), othersHeldUntil: [] }); }
    }
    const ready = all.filter((s) => s.owed && s.startedAt === null).map((s) => ({ s, trouble: s.trouble, isRetry: false }));
    const isSuspectRunning = all.some((s) => s.startedAt !== null && rules.isSuspect(s.trouble));
    for (const { s } of rules.chooseStarts(ready, { now, isSuspectRunning })) { s.startedAt = now + Math.floor(Math.random() * 6) * 10; if (s.name === 'culprit' && now < 59_000) killAt = s.startedAt + 1000; }
  }
  return Object.fromEntries(all.map((s) => [s.name, s.worst / 1000]).concat([['crashes', crashes]]));
}
for (const restart of (process.argv[4] ?? '').split(',').map(Number)) {
  const results = Array.from({ length: runs }, () => one(restart));
  const line = [['fast', 15.2], ['medium', 17], ['long', 25], ['medium', 25], ['crashes', 0.0085]].map(([n, limit]: any) => {
    const v = results.map((r: any) => r[n]).sort((a: number, b: number) => a - b);
    return `${n} over ${limit} s: ${((100 * v.filter((x: number) => x > limit).length) / v.length).toFixed(1)} %, worst ${v.at(-1)!.toFixed(1)}`;
  });
  const c = results.map((r: any) => r.crashes); console.log(`crashes ${Math.min(...c)}-${Math.max(...c)} | restart ${restart / 1000} s | ${line.join(' | ')}`);
}
