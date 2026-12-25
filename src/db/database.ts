import type { FastifyBaseLogger } from 'fastify';
import { DatabaseError, Pool, type PoolClient, type QueryResultRow } from 'pg';
import { BEGIN, withLimits } from './connection.ts';

const CONNECT_LIMIT_MS = 5_000;
/** Provisional limits, until Q08. The database server itself ends a transaction that takes longer. */
const SERVER_LIMITS = { lock_timeout: 500, transaction_timeout: 5_000 };
/** Ends the waiting for a database that accepts a query but never answers it. */
const ANSWER_LIMIT_MS = 10_000;
const HEALTH_QUERY = { text: 'select 1', query_timeout: 2_000 };

/** The database gave no usable answer in time. It can be unknown whether a change was saved. */
export class DatabaseUnavailable extends Error {}

/** Sends queries, either each on its own or as part of a transaction. */
export interface Queries {
  query<Row extends QueryResultRow>(text: string, values?: unknown[]): Promise<Row[]>;
}

export class Database implements Queries {
  readonly #pool: Pool;

  constructor(url: string, log: FastifyBaseLogger) {
    this.#pool = new Pool({
      ...withLimits(url, SERVER_LIMITS),
      connectionTimeoutMillis: CONNECT_LIMIT_MS,
      query_timeout: ANSWER_LIMIT_MS,
      keepAlive: true,
    });
    // An idle connection that breaks is replaced by the pool. Without a listener it would end the process.
    this.#pool.on('error', (error) => {
      log.warn({ err: error }, 'an idle database connection was lost');
    });
  }

  query<Row extends QueryResultRow>(text: string, values: unknown[] = []): Promise<Row[]> {
    return send(this.#pool, text, values);
  }

  /**
   * Runs the work in one short transaction. After any error the connection is closed and never used
   * again: the server then rolls back, unless it is already carrying out the COMMIT.
   */
  transaction<T>(work: (queries: Queries) => Promise<T>): Promise<T> {
    return this.#transact(BEGIN, work);
  }

  /** Several queries that all see the same moment. Changes nothing and waits for no lock. */
  snapshot<T>(work: (queries: Queries) => Promise<T>): Promise<T> {
    return this.#transact('begin isolation level repeatable read read only', work);
  }

  async #transact<T>(begin: string, work: (queries: Queries) => Promise<T>): Promise<T> {
    const client = await this.#connect();
    // A connection that breaks between two queries. The next query reports it.
    const ignore = () => undefined;
    client.on('error', ignore);
    try {
      await send(client, begin);
      const result = await work({ query: (text, values) => send(client, text, values) });
      await send(client, 'commit');
      client.off('error', ignore);
      client.release();
      return result;
    } catch (error) {
      client.release(true);
      throw error;
    }
  }

  async #connect(): Promise<PoolClient> {
    try {
      return await this.#pool.connect();
    } catch (error) {
      throw new DatabaseUnavailable(describeError(error), { cause: error });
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

async function send<Row extends QueryResultRow>(
  target: Pool | PoolClient,
  text: string,
  values: unknown[] = [],
): Promise<Row[]> {
  try {
    return (await target.query<Row>(text, values)).rows;
  } catch (error) {
    throw isAnswer(error) ? error : new DatabaseUnavailable(describeError(error), { cause: error });
  }
}

/**
 * The database refused what it was asked for. Not an answer in this sense: it is starting, stopping
 * or overloaded (08, 53, 57P), the lock is taken (55P03) or the transaction took too long (25P03, 25P04).
 */
export function isAnswer(error: unknown): error is DatabaseError {
  return error instanceof DatabaseError && !/^(08|53|57P|55P03|25P0[34])/.test(error.code ?? '');
}

export function describeError(error: unknown): string {
  if (error instanceof AggregateError) return error.errors.map(describeError).join(', ');
  return error instanceof Error ? error.message : String(error);
}
