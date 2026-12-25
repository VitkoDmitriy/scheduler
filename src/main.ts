import { ConfigError, readConfig } from './config.ts';
import { createApp } from './http/app.ts';

async function main(): Promise<void> {
  const config = readConfig(process.env);
  const app = createApp({ logger: true });
  await app.listen({ host: config.host, port: config.port });
}

main().catch((error: unknown) => {
  console.error('The service cannot start:', error instanceof ConfigError ? error.message : error);
  process.exit(1);
});
