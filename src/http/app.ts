import Fastify, { type FastifyInstance } from 'fastify';
import { registerErrorAnswers } from './errors.ts';

export function createApp(options: { logger?: boolean } = {}): FastifyInstance {
  const app = Fastify({ logger: options.logger ?? false });
  registerErrorAnswers(app);

  app.get('/healthz', () => ({ status: 'ok' }));

  return app;
}
