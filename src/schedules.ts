import { randomUUID } from 'node:crypto';
import { isAnswer, type Database } from './db/database.ts';
import type { DueRule } from './due-times.ts';

/** What a caller decides about a schedule. */
export interface ScheduleSettings {
  readonly name: string | null;
  readonly command: string;
  readonly intervalSeconds: number;
  readonly timezone: string;
  readonly env: Readonly<Record<string, string>>;
  readonly workingDirectory: string | null;
  readonly retries: number;
  readonly timeLimitSeconds: number;
}

export type ScheduleState = 'active' | 'paused' | 'deleted';

export interface Schedule extends ScheduleSettings {
  readonly id: string;
  readonly state: ScheduleState;
  readonly createdAt: Date;
}

/** Every schedule needs a user number of its own, and all of them have been given out. */
export class NoUserNumberLeft extends Error {}

const COLUMNS = `id, name, command, interval_seconds as "intervalSeconds", timezone, env,
  working_directory as "workingDirectory", retries, time_limit_seconds as "timeLimitSeconds",
  state, created_at as "createdAt"`;

const SEQUENCE_EXHAUSTED = '2200H';

export function dueRule(schedule: Schedule): DueRule {
  return { start: schedule.createdAt, intervalSeconds: schedule.intervalSeconds };
}

export class ScheduleStore {
  readonly #database: Database;

  constructor(database: Database) {
    this.#database = database;
  }

  async create(settings: ScheduleSettings): Promise<Schedule> {
    try {
      const [schedule] = await this.#database.query<Schedule>(
        `insert into schedules (id, name, command, interval_seconds, timezone, env,
           working_directory, retries, time_limit_seconds, created_at)
         values ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10)
         returning ${COLUMNS}`,
        [
          randomUUID(),
          settings.name,
          settings.command,
          settings.intervalSeconds,
          settings.timezone,
          settings.env,
          settings.workingDirectory,
          settings.retries,
          settings.timeLimitSeconds,
          new Date(),
        ],
      );
      if (!schedule) throw new Error('the database returned no schedule');
      return schedule;
    } catch (error) {
      if (isAnswer(error) && error.code === SEQUENCE_EXHAUSTED) {
        throw new NoUserNumberLeft('No user number is left for another schedule', { cause: error });
      }
      throw error;
    }
  }

  async find(id: string): Promise<Schedule | undefined> {
    const [schedule] = await this.#database.query<Schedule>(
      `select ${COLUMNS} from schedules where id = $1`,
      [id],
    );
    return schedule;
  }

  /** All schedules that are not deleted, in the order of their creation. */
  list(): Promise<Schedule[]> {
    return this.#database.query<Schedule>(
      `select ${COLUMNS} from schedules where state <> 'deleted' order by created_at, id`,
    );
  }
}
