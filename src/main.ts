import { pino } from 'pino';
import { ConfigError, readConfig } from './config.ts';
import { migrateWhenReachable, MigrationError } from './db/migrate.ts';
import { createPool, isReachable } from './db/pool.ts';
import { createApp } from './http/app.ts';

async function main(): Promise<void> {
  const config = readConfig(process.env);
  const log = pino();
  const pool = createPool(config.databaseUrl, log);
  let ready = false;

  const app = createApp({
    logger: log,
    findHealthProblem: async () => {
      if (!(await isReachable(pool))) return 'The database cannot be reached';
      return ready ? undefined : 'The service is still preparing the database';
    },
  });
  await app.listen({ host: config.host, port: config.port });

  await migrateWhenReachable(config.databaseUrl, log);
  ready = true;
}

main().catch((error: unknown) => {
  const expected = error instanceof ConfigError || error instanceof MigrationError;
  console.error('The service cannot start:', expected ? error.message : error);
  process.exit(1);
});
