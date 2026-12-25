import type { FastifyBaseLogger } from 'fastify';
import { DatabaseError, Pool, type QueryResultRow } from 'pg';

const CONNECT_LIMIT_MS = 5_000;
/** Ends the waiting for a database that accepts a query but never answers it. */
const ANSWER_LIMIT_MS = 10_000;
const HEALTH_QUERY = { text: 'select 1', query_timeout: 2_000 };

/** The database gave no answer, so it is unknown whether a change was saved. */
export class DatabaseUnavailable extends Error {}

export class Database {
  readonly #pool: Pool;

  constructor(url: string, log: FastifyBaseLogger) {
    this.#pool = new Pool({
      connectionString: url,
      connectionTimeoutMillis: CONNECT_LIMIT_MS,
      query_timeout: ANSWER_LIMIT_MS,
      keepAlive: true,
    });
    // An idle connection that breaks is replaced by the pool. Without a listener it would end the process.
    this.#pool.on('error', (error) => {
      log.warn({ err: error }, 'an idle database connection was lost');
    });
  }

  async query<Row extends QueryResultRow>(text: string, values: unknown[] = []): Promise<Row[]> {
    try {
      return (await this.#pool.query<Row>(text, values)).rows;
    } catch (error) {
      throw isAnswer(error)
        ? error
        : new DatabaseUnavailable(describeError(error), { cause: error });
    }
  }

  async isReachable(): Promise<boolean> {
    try {
      await this.#pool.query(HEALTH_QUERY);
      return true;
    } catch {
      return false;
    }
  }
}

/** The database answered with an error, and not because it is starting, stopping or overloaded. */
export function isAnswer(error: unknown): error is DatabaseError {
  return error instanceof DatabaseError && !/^(08|53|57P)/.test(error.code ?? '');
}

export function describeError(error: unknown): string {
  if (error instanceof AggregateError) return error.errors.map(describeError).join(', ');
  return error instanceof Error ? error.message : String(error);
}
