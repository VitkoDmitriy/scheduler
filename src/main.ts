import { setTimeout as sleep } from 'node:timers/promises';
import { pino } from 'pino';
import { ConfigError, readConfig } from './config.ts';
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

/** Without the database, a stop does not wait longer than this. */
const STOP_LIMIT_MS = 2_000;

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
  const runs = new RunStore(database);
  const engine = new Engine(runs, {
    places: config.places,
    processLimit: config.processesPerCommand,
    ownership,
    log,
  });
  let ready = false;

  // What this cuts off is repeated, but it was no crash. Before the service is ready, nothing runs.
  process.once('SIGTERM', () => {
    const saved = ready ? runs.noteStop() : Promise.resolve();
    void Promise.race([saved, sleep(STOP_LIMIT_MS)])
      .catch((error: unknown) => log.warn({ err: error }, 'the stop could not be saved'))
      .finally(() => process.exit(0));
  });

  const app = createApp({
    schedules: new ScheduleStore(database),
    requestKeys: new RequestKeys(database),
    history: new HistoryStore(database),
    engine,
    findStartObstacle: () => (ready ? undefined : START_OBSTACLES[ownership.state]),
    isOwnershipCertain: () => ownership.isCertain,
    isDatabaseReachable: () => database.isReachable(),
    logger: log,
  });
  await app.listen({ host: config.host, port: config.port });

  await ownership.take();
  await migrateWhenReachable(config.databaseUrl, ownership, log);
  await ownership.raiseNumber(database);
  await engine.recover();
  ready = true;
  await Promise.all([
    engine.run(),
    engine.showLife(),
    new GapCounter(database, ownership, log).run(),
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
  certain: STARTING,
  uncertain: STARTING,
};

main().catch((error: unknown) => {
  const expected = [ConfigError, UnsupportedEnvironment, MigrationError, AnotherOwner].some(
    (type) => error instanceof type,
  );
  console.error('The service cannot start:', expected ? (error as Error).message : error);
  process.exit(1);
});
