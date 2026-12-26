import type { Queries } from './db/database.ts';
import type { Output } from './output.ts';
import type { Result } from './runs.ts';

/** So many completed attempts of a schedule keep their output. */
const KEPT_ATTEMPTS = 100;

/** Part of the transaction that saves the result. Clears everything that is no longer kept. */
export async function saveOutput(
  queries: Queries,
  { scheduleId, attemptId, output }: { scheduleId: string; attemptId: string; output: Output },
): Promise<void> {
  const { stdout, stderr } = output;
  await queries.query(
    `insert into outputs (schedule_id, attempt_id, stdout, stdout_truncated, stdout_incomplete,
       stderr, stderr_truncated, stderr_incomplete)
     values ($1, $2, $3, $4, $5, $6, $7, $8)`,
    [
      scheduleId,
      attemptId,
      stdout.bytes,
      stdout.truncated,
      stdout.incomplete,
      stderr.bytes,
      stderr.truncated,
      stderr.incomplete,
    ],
  );
  await queries.query(
    `delete from outputs where schedule_id = $1 and position <= (
       select position from outputs where schedule_id = $1 order by position desc offset $2 limit 1)`,
    [scheduleId, KEPT_ATTEMPTS],
  );
}

/** What is saved about the output of one attempt. */
export interface AttemptOutput {
  readonly attemptId: string;
  readonly result: Result | null;
  /** Null if it was never saved, or is no longer kept. */
  readonly output: Output | null;
}

interface OutputRow {
  attemptId: string;
  result: Result | null;
  stdout: Buffer | null;
  stdoutTruncated: boolean;
  stdoutIncomplete: boolean;
  stderr: Buffer | null;
  stderrTruncated: boolean;
  stderrIncomplete: boolean;
}

export async function findOutput(
  queries: Queries,
  attempt: { scheduleId: string; dueAt: Date; number: number },
): Promise<AttemptOutput | undefined> {
  const [row] = await queries.query<OutputRow>(
    `select attempts.id as "attemptId", result, stdout, stdout_truncated as "stdoutTruncated",
       stdout_incomplete as "stdoutIncomplete", stderr, stderr_truncated as "stderrTruncated",
       stderr_incomplete as "stderrIncomplete"
     from attempts left join outputs on attempt_id = attempts.id
     where attempts.schedule_id = $1 and due_at = $2 and number = $3`,
    [attempt.scheduleId, attempt.dueAt, attempt.number],
  );
  if (!row) return undefined;
  const { attemptId, result, stdout, stderr } = row;
  const output = stdout &&
    stderr && {
      stdout: { bytes: stdout, truncated: row.stdoutTruncated, incomplete: row.stdoutIncomplete },
      stderr: { bytes: stderr, truncated: row.stderrTruncated, incomplete: row.stderrIncomplete },
    };
  return { attemptId, result, output };
}
