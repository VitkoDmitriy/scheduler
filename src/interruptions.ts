import {
  afterAcceptance,
  afterResume,
  afterSuccess,
  judgeInterruptions,
  type Circumstances,
  type ServiceLife,
  type Trouble,
} from './crash-loops.ts';
import type { Queries } from './db/database.ts';

// Reads and saves what the rules for crash loops need. It decides nothing itself.

/** As one column, with all moments in milliseconds. */
export const TROUBLE = `json_build_object('strikes', strikes, 'interruptions', interruptions,
  'since', ${inMs('trouble_since')}, 'lastInterruptedAt', ${inMs('last_interrupted_at')},
  'lastRunMs', last_run_ms, 'deadline', ${inMs('start_deadline')},
  'heldUntil', ${inMs('held_until')})`;

interface Troubled {
  readonly id: string;
  readonly trouble: Trouble;
}

/** How many attempts were interrupted, and the moment from which the waits after them count. */
export interface Interrupted {
  readonly count: number;
  readonly decidedAt: Date;
}

/**
 * Begins a new life of the service. Attempts without a result were interrupted, and all of their
 * schedules are judged together, unless the service was asked to stop.
 */
export async function recordInterrupted(queries: Queries): Promise<Interrupted> {
  const lives = await queries.query<{ beganAt: number; seenAt: number; isStopping: boolean }>(
    `select ${inMs('began_at')} as "beganAt", ${inMs('seen_at')} as "seenAt",
       is_stopping as "isStopping"
     from service_lives order by id`,
  );
  const now = Date.now();
  const last = lives.at(-1);
  await queries.query('insert into service_lives (began_at, seen_at) values ($1, $1)', [
    new Date(now),
  ]);
  const interrupted = await queries.query<Troubled & { startedAt: number }>(
    `update attempts set result = 'interrupted' from schedules
     where result is null and schedules.id = schedule_id
     returning schedules.id, ${TROUBLE} as trouble, ${inMs('started_at')} as "startedAt"`,
  );
  if (interrupted.length > 0 && !last?.isStopping) {
    const circumstances = {
      lives: [...lives, { beganAt: now, seenAt: now }],
      longestLimitMs: await readLongestLimit(queries),
      othersHeldUntil: await readHeldUntil(
        queries,
        interrupted.map(({ id }) => id),
      ),
    };
    const judged = judgeInterruptions(interrupted, {
      ...circumstances,
      diedAt: last?.seenAt ?? now,
      now,
    });
    await saveTroubles(
      queries,
      Array.from(judged, ([{ id }, trouble]) => ({ id, trouble })),
    );
  }
  // No trouble reaches back to them any more.
  await queries.query(
    `delete from service_lives where id < (select max(id) from service_lives) and seen_at < coalesce(
       (select min(trouble_since) from schedules where state <> 'deleted'), 'infinity')`,
  );
  return { count: interrupted.length, decidedAt: new Date(now) };
}

/** In the transaction that accepts a due time. */
export async function noteAcceptance(
  queries: Queries,
  { id, trouble }: Troubled,
  { dueAt, now }: { dueAt: Date; now: Date },
): Promise<void> {
  if (trouble.since === null) return;
  const [success] = await queries.query<{ endedAt: Date }>(
    `select ended_at as "endedAt" from attempts where schedule_id = $1 and result = 'succeeded'
     order by due_at desc limit 1`,
    [id],
  );
  const changed = afterAcceptance(trouble, {
    ...(await readCircumstances(queries, id)),
    now: now.getTime(),
    couldStartAt: Math.max(dueAt.getTime(), success?.endedAt.getTime() ?? 0),
  });
  await saveTroubles(queries, [{ id, trouble: changed }]);
}

/** In the transaction that saves a success. */
export async function noteSuccess(
  queries: Queries,
  { id, trouble }: Troubled,
  { dueAt, endedAt }: { dueAt: Date; endedAt: Date },
): Promise<void> {
  if (trouble.since === null) return;
  const attempts = await queries.query(
    'select from attempts where schedule_id = $1 and due_at = $2 limit 2',
    [id, dueAt],
  );
  const changed = afterSuccess(trouble, {
    ...(await readCircumstances(queries, id)),
    endedAt: endedAt.getTime(),
    isFirstAttempt: attempts.length === 1,
  });
  await saveTroubles(queries, [{ id, trouble: changed }]);
}

/** In the transaction that resumes a schedule. */
export async function noteResume(
  queries: Queries,
  { id, trouble }: Troubled,
  now: Date,
): Promise<void> {
  await saveTroubles(queries, [{ id, trouble: afterResume(trouble, now.getTime()) }]);
}

/** Renewed again and again, so that the next start knows until when the service was there. */
export async function saveSignOfLife(queries: Queries): Promise<void> {
  await queries.query(
    'update service_lives set seen_at = $1 where id = (select max(id) from service_lives)',
    [new Date()],
  );
}

/** Whatever is cut off from now on was not interrupted by a crash. */
export async function saveStop(queries: Queries): Promise<void> {
  await queries.query(
    `update service_lives set is_stopping = true, seen_at = $1
     where id = (select max(id) from service_lives)`,
    [new Date()],
  );
}

async function readCircumstances(queries: Queries, id: string): Promise<Circumstances> {
  return {
    lives: await queries.query<ServiceLife>(
      `select ${inMs('began_at')} as "beganAt", ${inMs('seen_at')} as "seenAt"
       from service_lives order by id`,
    ),
    longestLimitMs: await readLongestLimit(queries),
    othersHeldUntil: await readHeldUntil(queries, [id]),
  };
}

async function readLongestLimit(queries: Queries): Promise<number> {
  const [row] = await queries.query<{ seconds: number | null }>(
    `select max(time_limit_seconds) as seconds from schedules where state = 'active'`,
  );
  return (row?.seconds ?? 0) * 1_000;
}

/** Of all active schedules but these. */
async function readHeldUntil(queries: Queries, except: string[]): Promise<number[]> {
  const held = await queries.query<{ heldUntil: number }>(
    `select ${inMs('held_until')} as "heldUntil" from schedules
     where state = 'active' and held_until is not null and id <> all ($1::uuid[])`,
    [except],
  );
  return held.map(({ heldUntil }) => heldUntil);
}

/**
 * One statement for all of them, because a statement for each took too long for one transaction. No
 * schedule may be in it twice: it has at most one attempt without a result.
 */
async function saveTroubles(queries: Queries, troubled: readonly Troubled[]): Promise<void> {
  const list = <T>(choose: (trouble: Trouble) => T) => troubled.map((one) => choose(one.trouble));
  const times = (choose: (trouble: Trouble) => number | null) =>
    list(choose).map((moment) => (moment === null ? null : new Date(moment)));
  await queries.query(
    `update schedules set strikes = changed.strikes, interruptions = changed.interruptions,
       trouble_since = changed.since, last_interrupted_at = changed.last_interrupted_at,
       last_run_ms = changed.last_run_ms, start_deadline = changed.deadline,
       held_until = changed.held_until
     from unnest($1::uuid[], $2::integer[], $3::integer[], $4::timestamptz[], $5::timestamptz[],
         $6::bigint[], $7::timestamptz[], $8::timestamptz[])
       as changed (id, strikes, interruptions, since, last_interrupted_at, last_run_ms, deadline,
         held_until)
     where schedules.id = changed.id`,
    [
      troubled.map(({ id }) => id),
      list(({ strikes }) => strikes),
      list(({ interruptions }) => interruptions),
      times(({ since }) => since),
      times(({ lastInterruptedAt }) => lastInterruptedAt),
      list(({ lastRunMs }) => lastRunMs),
      times(({ deadline }) => deadline),
      times(({ heldUntil }) => heldUntil),
    ],
  );
}

function inMs(column: string): string {
  return `(extract(epoch from ${column}) * 1000)::float8`;
}
