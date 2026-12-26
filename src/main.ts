import { setTimeout as sleep } from 'node:timers/promises';
import { pino } from 'pino';
import { ConfigError, readConfig } from './config.ts';
import { Counters } from './counters.ts';
import { Database } from './db/database.ts';
import { migrateWhenReachable, MigrationError } from './db/migrate.ts';
import { AnotherOwner, Ownership, type OwnershipState } from './db/ownership.ts';
import { Engine } from './engine.ts';
import { GapCounter } from './gap-counter.ts';
import { HistoryStore } from './history.ts';
import { createApp } from './http/app.ts';
import type { ErrorCode } from './http/errors.ts';
import { RequestKeys } from './request-keys.ts';
import { RunStore } from './runs.ts';
import { ScheduleStore } from './schedules.ts';
import { checkEnvironment, UnsupportedEnvironment } from './start-check.ts';

/** From the signal on, for everything that a stop still waits for. Compose waits longer. */
const STOP_LIMIT_MS = 8_000;
const NOTE_STOP_AGAIN_AFTER_MS = 250;

async function main(): Promise<void> {
  const config = readConfig(process.env);
  await checkEnvironment(config);
  // The database can quote values in these, and an environment variable can be a secret.
  const log = pino({ redact: ['err.detail', 'err.where', 'err.cause.detail', 'err.cause.where'] });
  const ownership = new Ownership(config.databaseUrl, log, (error) => {
    // Whoever has taken over repeats what is unfinished here, so nothing may be saved any more. With
    // this process, Linux ends all of its commands.
    log.fatal(error.message);
    process.exit(1);
  });
  const database = new Database(config.databaseUrl, ownership, log);
  const counters = new Counters();
  const runs = new RunStore(database, counters);
  const engine = new Engine(runs, {
    places: config.places,
    processLimit: config.processesPerCommand,
    ownership,
    counters,
    log,
  });
  let ready = false;
  let isStopping = false;

  const app = createApp({
    schedules: new ScheduleStore(database),
    requestKeys: new RequestKeys(database),
    history: new HistoryStore(database),
    engine,
    findStartObstacle: () => (ready ? undefined : START_OBSTACLES[ownership.state]),
    isOwnershipCertain: () => ownership.isCertain,
    isStopping: () => isStopping,
    counters,
    isDatabaseReachable: () => database.isReachable(),
    logger: log,
  });

  const noteStop = async (hasEnded: () => boolean): Promise<void> => {
    for (let tries = 0; ; tries += 1) {
      try {
        return await runs.noteStop();
      } catch (error) {
        if (tries === 0) log.warn({ err: error }, 'the stop could not be saved yet');
        if (hasEnded()) return;
        await sleep(NOTE_STOP_AGAIN_AFTER_MS);
      }
    }
  };

  /** The lock is only released by the end of the process, so nobody takes over before. */
  const stop = async (signal: string): Promise<void> => {
    if (isStopping) return;
    isStopping = true;
    log.info({ signal }, 'stopping');
    // Whatever still runs is cut off by the end of this process. Nothing can save that as a failure.
    setTimeout(() => {
      log.warn('stopped before everything had ended. What is unfinished is repeated');
      process.exit(0);
    }, STOP_LIMIT_MS);
    // Before the service is ready there is nothing to wait for. HTTP is closed last, so that requests
    // are answered until then. Closing waits for the answers that are still missing.
    if (ready) {
      // What is cut off was no crash. Tried again only as long as something else still has to end.
      let hasEnded = false;
      const saved = noteStop(() => hasEnded);
      await engine.stop();
      hasEnded = true;
      await saved;
      await app.close();
    }
    log.info('stopped');
    process.exit(0);
  };
  for (const signal of ['SIGTERM', 'SIGINT']) process.on(signal, () => void stop(signal));

  await app.listen({ host: config.host, port: config.port });

  await ownership.take();
  await migrateWhenReachable(config.databaseUrl, ownership, log);
  await ownership.raiseNumber();
  await engine.recover();
  ready = true;
  await Promise.all([
    engine.run(),
    engine.showLife(),
    new GapCounter(database, ownership, counters, log).run(),
  ]);
}

const STARTING = { code: 'starting', message: 'The service is still starting' } as const;
const START_OBSTACLES: Record<OwnershipState, { code: ErrorCode; message: string }> = {
  waiting_for_database: {
    code: 'database_unavailable',
    message: 'The service is still starting. It waits for the database',
  },
  waiting_for_lock: {
    code: 'another_owner',
    message: 'The service is still starting. Another scheduler service is using its database',
  },
  taken: STARTING,
};

main().catch((error: unknown) => {
  const expected = [ConfigError, UnsupportedEnvironment, MigrationError, AnotherOwner].some(
    (type) => error instanceof type,
  );
  console.error('The service cannot start:', expected ? (error as Error).message : error);
  process.exit(1);
});
