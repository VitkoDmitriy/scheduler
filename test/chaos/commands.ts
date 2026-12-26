// The commands of the chaos mode. Each one writes to a ledger of its own, which the service cannot
// see, and leaves a process behind that holds a lock.

export const KINDS = ['works', 'slow', 'fails', 'fails_once', 'signal_once', 'hangs'] as const;
export type Kind = (typeof KINDS)[number];

/** What the command does after its start was noted. `$once` is true at the first try of a due time. */
const WORK: Record<Kind, string> = {
  works: 'sleep 0.3; finish ok 0',
  slow: 'sleep 2.5; finish ok 0',
  fails: 'sleep 0.2; finish failed 3',
  fails_once: 'sleep 0.2; $once && finish failed 3; finish ok 0',
  signal_once: 'sleep 0.2; $once && { note signal; kill -9 $$; }; finish ok 0',
  hangs: 'sleep 600',
};

const SETTINGS: Record<Kind, { intervalSeconds: number; retries: number }> = {
  works: { intervalSeconds: 1, retries: 0 },
  slow: { intervalSeconds: 3, retries: 1 },
  fails: { intervalSeconds: 2, retries: 1 },
  fails_once: { intervalSeconds: 3, retries: 1 },
  signal_once: { intervalSeconds: 3, retries: 1 },
  hangs: { intervalSeconds: 4, retries: 0 },
};

export function settingsFor(kind: Kind, ledger: string) {
  const file = `/data/${ledger}`;
  const command = `
    id=$(cat /proc/sys/kernel/random/uuid)
    flock --nonblock ${file}.lock true && lock=free || lock=taken
    note() { echo "$1 $id $(date +%s%3N) $SCHEDULER_IDEMPOTENCY_KEY $SCHEDULER_DUE_TIME $lock" >> ${file}; }
    finish() { note $1; echo "$id"; echo "$1" >&2; exit $2; }
    note start
    setsid env -i /bin/sh -c "exec 9> ${file}.lock; flock 9; exec sleep 600" &
    while flock --nonblock ${file}.lock true; do sleep 0.02; done
    tried="${file}.$SCHEDULER_DUE_TIME"
    [ -e "$tried" ] && once=false || once=true
    touch "$tried"
    ${WORK[kind]}`;
  return {
    name: ledger,
    command,
    ...SETTINGS[kind],
    // Short limits keep the waits after interruptions short as well.
    timeLimitSeconds: kind === 'hangs' ? 2 : 10,
    env: { CHAOS: ledger },
  };
}
