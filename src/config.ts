import { Client } from 'pg';

export interface Config {
  readonly host: string;
  readonly port: number;
  readonly databaseUrl: string;
  /** How many commands run at the same time. */
  readonly places: number;
  /** The most processes and threads of one command. */
  readonly processesPerCommand: number;
}

/** A setting with a value that the service cannot work with. */
export class ConfigError extends Error {}

/** The only place that reads the environment of the service. */
export function readConfig(env: NodeJS.ProcessEnv): Config {
  return {
    host: host(env),
    port: wholeNumber(env, 'PORT', { fallback: 3000, min: 0, max: 65535 }),
    databaseUrl: databaseUrl(env),
    places: wholeNumber(env, 'PLACES', { fallback: 8, min: 1, max: 1_000 }),
    processesPerCommand: wholeNumber(env, 'PROCESSES_PER_COMMAND', {
      fallback: 512,
      min: 1,
      max: 100_000,
    }),
  };
}

function host(env: NodeJS.ProcessEnv): string {
  const text = env['HOST'] ?? '127.0.0.1';
  // Node.js would take a blank address for all addresses.
  if (text.trim() === '') throw new ConfigError('HOST must not be blank');
  return text;
}

/** The value can contain a password, so no message repeats it, also not the one of the driver. */
function databaseUrl(env: NodeJS.ProcessEnv): string {
  const text = env['DATABASE_URL'] ?? '';
  if (!/^postgres(ql)?:\/\//.test(text) || !isUnderstoodByDriver(text)) {
    throw new ConfigError('DATABASE_URL must be set to a valid postgres:// address');
  }
  return text;
}

function isUnderstoodByDriver(url: string): boolean {
  try {
    new Client({ connectionString: url }); // Only reads the address, does not connect.
    return true;
  } catch {
    return false;
  }
}

function wholeNumber(
  env: NodeJS.ProcessEnv,
  name: string,
  { fallback, min, max }: { fallback: number; min: number; max: number },
): number {
  const text = env[name];
  if (text === undefined) return fallback;
  const value = /^\d+$/.test(text) ? Number(text) : NaN;
  if (!(value >= min && value <= max)) {
    throw new ConfigError(`${name} must be a whole number from ${min} to ${max}, not "${text}"`);
  }
  return value;
}
