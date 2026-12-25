import { setImmediate as nextLook, setTimeout as sleep } from 'node:timers/promises';
import type { FastifyBaseLogger } from 'fastify';
import { Client } from 'pg';
import { withLimits } from './connection.ts';
import { DatabaseUnavailable, describeError, type Database } from './database.ts';

const LOCK = `hashtext('scheduler_owner')`;
/** An owner that has died is gone by then, see the keepalives below. */
const LOCK_LIMIT_MS = 10_000;
const LOCK_AGAIN_AFTER_MS = 200;
const CONNECT_AGAIN_AFTER_MS = 500;
const CONNECT_LIMIT_MS = 5_000;
const WATCH_EVERY_MS = 1_000;
const ANSWER_LIMIT_MS = 2_000;
/** Its limit is the one of `failWithoutAnswer`. This one only has to be longer. */
const WATCH_QUERY = { text: 'select 1', query_timeout: 10 * ANSWER_LIMIT_MS };
/** After about 8 s without a sign of life, PostgreSQL gives up the connection and its lock. */
const KEEPALIVES = {
  tcp_keepalives_idle: 4,
  tcp_keepalives_interval: 2,
  tcp_keepalives_count: 2,
};

/** Another service uses this database, or has used it meanwhile. This one has to end. */
export class AnotherOwner extends Error {}

/** It is not certain that this service is the only one. The change was not made. */
export class NotOwner extends DatabaseUnavailable {}

export type OwnershipState = 'waiting_for_database' | 'waiting_for_lock' | 'certain' | 'uncertain';

/**
 * Makes sure that only one service changes the database: the owner holds a lock on a connection of
 * its own. If that connection breaks, the service cannot know whether it is still the owner. Then
 * nothing may be started or saved until it has the lock again and nobody else had it meanwhile.
 */
export class Ownership {
  readonly #url: string;
  readonly #log: FastifyBaseLogger;
  readonly #onAnotherOwner: (error: AnotherOwner) => void;
  #state: OwnershipState = 'waiting_for_database';
  #holder: Client | undefined;
  /** What this service has raised the number to. Null until then: it has not changed anything. */
  #number: string | null = null;
  #certainty = Promise.withResolvers<void>();

  /** `onAnotherOwner` is only called after the lock was taken for the first time. */
  constructor(url: string, log: FastifyBaseLogger, onAnotherOwner: (error: AnotherOwner) => void) {
    this.#url = url;
    this.#log = log;
    this.#onAnotherOwner = onAnotherOwner;
  }

  get state(): OwnershipState {
    return this.#state;
  }

  get isCertain(): boolean {
    return this.#state === 'certain';
  }

  whenCertain(): Promise<void> {
    return this.#certainty.promise;
  }

  assertCertain(): void {
    if (!this.isCertain) throw new NotOwner('it is uncertain whether this service is the owner');
  }

  /** Waits for the database without a limit, but not for another owner. Changes nothing. */
  async take(): Promise<void> {
    let lastReason = '';
    let answersSince: number | undefined;
    for (;;) {
      const client = this.#createClient();
      try {
        await client.connect();
        answersSince ??= performance.now();
        await this.#takeLock(client, answersSince + LOCK_LIMIT_MS);
        this.#hold(client);
        return;
      } catch (error) {
        discard(client);
        if (error instanceof AnotherOwner) throw error;
        answersSince = undefined;
        if (this.#number === null) this.#state = 'waiting_for_database';
        const reason = describeError(error);
        if (reason !== lastReason) this.#log.warn({ reason }, 'waiting for the database');
        lastReason = reason;
        await sleep(CONNECT_AGAIN_AFTER_MS);
      }
    }
  }

  /** Has to come before anything of an earlier owner is changed. */
  async raiseNumber(database: Database): Promise<void> {
    for (;;) {
      await this.whenCertain();
      try {
        // If the answer is lost, it is raised once more. Nobody else can hold the lock meanwhile.
        const [row] = await database.transaction((queries) =>
          queries.query<{ number: string }>(
            'update ownership set number = number + 1 returning number::text as number',
          ),
        );
        if (!row) throw new Error('the number of the owner is missing');
        this.#number = row.number;
        return;
      } catch (error) {
        if (!(error instanceof DatabaseUnavailable)) throw error;
        this.#log.warn({ err: error }, 'cannot take over the database yet');
        await sleep(CONNECT_AGAIN_AFTER_MS);
      }
    }
  }

  async #takeLock(client: Client, deadline: number): Promise<void> {
    for (;;) {
      // Before the lock as well, so that another owner is noticed without waiting for it.
      await this.#checkNumber(client);
      const { rows } = await client.query<{ isTaken: boolean }>(
        `select pg_try_advisory_lock(${LOCK}) as "isTaken"`,
      );
      if (rows[0]?.isTaken) return this.#checkNumber(client);
      if (this.#number === null) this.#state = 'waiting_for_lock';
      if (performance.now() > deadline) {
        throw new AnotherOwner(
          'another scheduler service is using this database, and only one may run at a time. ' +
            'Stop the other one, or give this one a database of its own',
        );
      }
      await sleep(LOCK_AGAIN_AFTER_MS);
    }
  }

  async #checkNumber(client: Client): Promise<void> {
    if (this.#number === null) return;
    const { rows } = await client.query<{ number: string }>(
      'select number::text as number from ownership',
    );
    if (rows[0]?.number !== this.#number) {
      throw new AnotherOwner(
        'another scheduler service has taken over this database while the connection was lost',
      );
    }
  }

  #hold(client: Client): void {
    this.#holder = client;
    this.#state = 'certain';
    this.#certainty.resolve();
    client.on('error', () => this.#lose(client));
    client.on('end', () => this.#lose(client));
    void this.#watch(client);
  }

  async #watch(client: Client): Promise<void> {
    while (this.#holder === client) {
      await sleep(WATCH_EVERY_MS);
      try {
        await Promise.race([client.query(WATCH_QUERY), failWithoutAnswer()]);
      } catch {
        this.#lose(client);
      }
    }
  }

  #lose(client: Client): void {
    if (this.#holder !== client) return;
    this.#holder = undefined;
    this.#state = 'uncertain';
    this.#certainty = Promise.withResolvers();
    this.#log.warn('it is uncertain whether this service is still the owner of the database');
    discard(client);
    this.take().then(
      () => this.#log.info('this service is still the owner of the database'),
      (error: unknown) => {
        if (!(error instanceof AnotherOwner)) throw error;
        this.#onAnotherOwner(error);
      },
    );
  }

  #createClient(): Client {
    const client = new Client({
      ...withLimits(this.#url, KEEPALIVES),
      connectionTimeoutMillis: CONNECT_LIMIT_MS,
      query_timeout: ANSWER_LIMIT_MS,
      keepAlive: true,
    });
    // A connection that breaks also rejects the running query, which is where it is handled.
    client.on('error', () => undefined);
    return client;
  }
}

/**
 * If the service itself was held up, for example by a large import, the time is over before an answer
 * that has arrived meanwhile was read. So that one is read before giving up.
 */
async function failWithoutAnswer(): Promise<never> {
  await sleep(ANSWER_LIMIT_MS);
  await nextLook();
  throw new Error(`no answer within ${ANSWER_LIMIT_MS} ms`);
}

/** Nothing depends on the end of the connection, and waiting for it could take forever. */
function discard(client: Client): void {
  void client.end().catch(() => undefined);
}
