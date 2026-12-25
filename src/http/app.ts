import Fastify, { type FastifyBaseLogger, type FastifyInstance } from 'fastify';
import { errorBody, registerErrorAnswers } from './errors.ts';

export interface AppOptions {
  /** Why the service cannot work at the moment, or undefined if it can. */
  findHealthProblem: () => Promise<string | undefined>;
  logger?: FastifyBaseLogger;
}

export function createApp({ findHealthProblem, logger }: AppOptions): FastifyInstance {
  const app: FastifyInstance = logger ? Fastify({ loggerInstance: logger }) : Fastify();
  registerErrorAnswers(app);

  app.get('/healthz', async (_request, reply) => {
    const problem = await findHealthProblem();
    if (problem !== undefined) return reply.code(503).send(errorBody('unavailable', problem));
    return { status: 'ok' };
  });

  return app;
}
