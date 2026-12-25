import { randomUUID } from 'node:crypto';
import { setTimeout as sleep } from 'node:timers/promises';
import type { FastifyBaseLogger } from 'fastify';
import { startCommand, type RunningCommand } from './commands.ts';
import type { RunStore } from './runs.ts';
import { Turns } from './turns.ts';

/** How often the service looks for due work. Provisional, until Q15. */
const LOOK_EVERY_MS = 200;
const SAVE_AGAIN_AFTER_MS = 250;

/** Finds due work, starts it and saves the results. */
export class Engine {
  readonly #runs: RunStore;
  readonly #log: FastifyBaseLogger;
  readonly #turns = new Turns();
  /** Schedules with a decision in progress, or a command whose result is not saved yet. */
  readonly #busy = new Set<string>();
  /** Attempts of this process that may be saved but were not launched, by schedule. */
  readonly #notLaunched = new Map<string, string>();

  constructor(runs: RunStore, log: FastifyBaseLogger) {
    this.#runs = runs;
    this.#log = log;
  }

  /** The only place that looks for due work. Never ends. */
  async run(): Promise<never> {
    for (;;) {
      try {
        for (const id of await this.#runs.findWork(new Date())) {
          if (!this.#busy.has(id)) void this.#advance(id);
        }
      } catch (error) {
        this.#log.warn({ err: error }, 'cannot look for due work');
      }
      await sleep(LOOK_EVERY_MS);
    }
  }

  /** One step for a schedule: decide, start the command if there is one, and see it to its end. */
  async #advance(scheduleId: string): Promise<void> {
    this.#busy.add(scheduleId);
    try {
      const attemptId = this.#notLaunched.get(scheduleId) ?? randomUUID();
      const command = await this.#turns.take(scheduleId, () => this.#launch(scheduleId, attemptId));
      if (command) await this.#saveUntilItWorks(scheduleId, attemptId, command);
    } catch (error) {
      // Nothing was started. The next look decides again.
      this.#log.warn({ err: error, scheduleId }, 'a schedule could not be advanced');
    } finally {
      this.#busy.delete(scheduleId);
    }
  }

  /**
   * Decision and launch are one turn, so that no other request for this schedule comes between them.
   * The command starts after the transaction has ended and its lock is released.
   */
  async #launch(scheduleId: string, attemptId: string): Promise<RunningCommand | undefined> {
    // Kept until the command runs: if an answer is lost, the next decision finds the same attempt.
    this.#notLaunched.set(scheduleId, attemptId);
    const launch = await this.#runs.decide(scheduleId, attemptId, new Date());
    const command = launch && (await startCommand(launch));
    if (command) this.#notLaunched.delete(scheduleId);
    return command;
  }

  /** The end is known, so the command is never repeated, however long saving it takes. */
  async #saveUntilItWorks(
    scheduleId: string,
    attemptId: string,
    command: RunningCommand,
  ): Promise<void> {
    const end = await command.end;
    for (;;) {
      try {
        return await this.#turns.take(scheduleId, () =>
          this.#runs.saveResult(scheduleId, attemptId, end),
        );
      } catch (error) {
        this.#log.warn({ err: error, scheduleId }, 'a result could not be saved yet');
        await sleep(SAVE_AGAIN_AFTER_MS);
      }
    }
  }
}
