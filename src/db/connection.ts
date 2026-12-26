import type { ClientConfig } from 'pg';

/**
 * Lock first only works if whatever follows the lock sees what others have saved until then. With a
 * stricter level, everything is read as it was before the wait. A database can have another default.
 */
export const BEGIN = 'begin isolation level read committed read write';

/**
 * Address and settings for a connection on which our limits always apply. The driver prefers what
 * the address says, so everything there that concerns a limit is left out. Other settings are kept.
 */
export function withLimits(
  url: string,
  serverLimits: Readonly<Record<string, number | string>>,
): Pick<ClientConfig, 'connectionString' | 'options'> {
  const [address = '', query = ''] = url.split(/\?(.*)/s);
  const settings = new URLSearchParams(query);
  const ownOptions = settings.getAll('options');
  for (const name of new Set(settings.keys())) {
    if (name === 'options' || /timeout/i.test(name)) settings.delete(name);
  }
  // If the server gets a setting twice, the last one counts.
  const limits = Object.entries(serverLimits).map(([name, value]) => `-c ${name}=${value}`);
  return {
    connectionString: settings.size > 0 ? `${address}?${settings}` : address,
    options: [...ownOptions, ...limits].join(' '),
  };
}
