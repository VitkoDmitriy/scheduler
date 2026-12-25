import { pino } from 'pino';
import { ConfigError, readConfig } from './config.ts';
import { Database } from './db/database.ts';
import { migrateWhenReachable, MigrationError } from './db/migrate.ts';
import { Engine } from './engine.ts';
import { createApp } from './http/app.ts';
import { RunStore } from './runs.ts';
import { ScheduleStore } from './schedules.ts';

async function main(): Promise<void> {
  const config = readConfig(process.env);
  const log = pino();
  const database = new Database(config.databaseUrl, log);
  const runs = new RunStore(database);
  let ready = false;

  const app = createApp({
    schedules: new ScheduleStore(database),
    runs,
    isReady: () => ready,
    isDatabaseReachable: () => database.isReachable(),
    logger: log,
  });
  await app.listen({ host: config.host, port: config.port });

  await migrateWhenReachable(config.databaseUrl, log);
  ready = true;
  await new Engine(runs, log).run();
}

main().catch((error: unknown) => {
  const expected = error instanceof ConfigError || error instanceof MigrationError;
  console.error('The service cannot start:', expected ? error.message : error);
  process.exit(1);
});
