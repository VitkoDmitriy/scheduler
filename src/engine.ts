import { randomUUID } from 'node:crypto';
import { setTimeout as sleep } from 'node:timers/promises';
import type { FastifyBaseLogger } from 'fastify';
import { cleanUp, type Blocked } from './clean-up.ts';
import type { Counters } from './counters.ts';
import { startCommand, type RunningCommand } from './commands.ts';
import { DatabaseUnavailable, EndedAtLimit } from './db/database.ts';
import { chooseStarts, isHeld, isSuspect, waitsForOthers } from './crash-loops.ts';
import type { Ownership } from './db/ownership.ts';
import { describeLaunchFailure, type LaunchFailure } from './launch-failures.ts';
import type {
  Launch,
  LimitResult,
  Owed,
  ProcessEnd,
  RunStore,
  WaitingStart,
  UndecidedWork,
} from './runs.ts';
import type { Schedule } from './schedules.ts';
import { enforceLimit } from './time-limit.ts';
import { Turns } from './turns.ts';

/** How often the service looks for due work if nothing wakes it earlier. No promise about starts. */
const LOOK_EVERY_MS = 200;
const SAVE_AGAIN_AFTER_MS = 250;
const SIGN_OF_LIFE_EVERY_MS = 1_000;
/** A helper that has worked needs far less to say so. */
const KILL_REPORT_MS = 100;
/** How often a stop looks whether everything has ended. */
const STOP_LOOK_EVERY_MS = 20;
/** After a start that did not work, but can work later. */
const START_AGAIN_AFTER_MS = 1_000;

/** What keeps an accepted occurrence from starting. */
export type Obstacle = 'last_run_not_cleaned_up' | 'waits_after_interruptions' | 'no_place';

/** A wait after repeated interruptions. */
export interface InterruptionWait {
  /** Null if it is not known, because another schedule that was interrupted repeatedly is running. */
  readonly until: Date | null;
}

/** Why an accepted occurrence is not running. An unknown reason is never replaced by a guess. */
export interface WaitingReason {
  readonly reason:
    Obstacle | 'cannot_be_started' | Undecided['reason'] | 'start_not_confirmed' | 'unknown';
  readonly detail?: string;
  readonly until?: Date | null;
}

export interface WaitingWork {
  /** Occurrences without a place. Whoever has waited longest is first. */
  readonly forPlace: readonly WaitingStart[];
  /** Schedules that wait because they were interrupted repeatedly. */
  readonly suspects: number;
  /** When the oldest unfinished occurrence with an interrupted attempt was accepted. */
  readonly oldestInterrupted: Date | null;
}

/** Why the next decision about a schedule is not saved, although the database works. */
export interface Undecided {
  readonly reason: 'decision_refused' | 'decision_timed_out';
  /** When the first try failed, also if the reason has changed since. */
  readonly since: Date;
}

interface Refusal extends Undecided {
  /** The first due time that could not be accepted. Null if it was the start of an accepted one. */
  readonly undecidedFrom: Date | null;
}

type Started = { launch: Launch; command: RunningCommand };

/** What only this process knows about an attempt, because it is not saved. */
export interface CurrentAttempt {
  readonly id: string;
  /** Null as long as the command has not been launched, even if the attempt is already saved. */
  readonly launchedAt: Date | null;
  /** Null as long as the command runs. Known before the result is saved. */
  readonly end: (ProcessEnd & Partial<LimitResult>) | null;
}

/** Finds due work, starts it, saves the results and cleans up. */
export class Engine {
  readonly #runs: RunStore;
  readonly #placeCount: number;
  readonly #processLimit: number;
  readonly #ownership: Pick<Ownership, 'isCertain' | 'whenCertain'>;
  readonly #counters: Counters;
  readonly #log: FastifyBaseLogger;
  readonly #turns = new Turns();
  #isStopping = false;
  /** Schedules with a decision in progress, or a command whose result is not saved yet. */
  readonly #busy = new Set<string>();
  /** Schedules whose last command has ended, but whose clean-up is not confirmed yet. */
  readonly #cleaning = new Map<string, Blocked | null>();
  /** Schedules that hold a place, and whether their command was launched. Until its clean-up. */
  readonly #places = new Map<string, 'reserved' | 'launched'>();
  /** Suspects that are being started or are running, until their result is saved (Q08). */
  readonly #suspects = new Set<string>();
  /**
   * Resolved when something has changed that can allow a start. Never without a change, and after an
   * error only if its schedule waits: work that cannot be done would then keep the loop busy.
   */
  #change = Promise.withResolvers<void>();
  /** The latest attempt that this process has decided on, by schedule. */
  readonly #attempts = new Map<string, CurrentAttempt>();
  /** Why the last launch of a schedule failed, until one works. */
  readonly #launchProblems = new Map<string, LaunchFailure>();
  /** The decision about a schedule that could not be saved last. Another one may be saved since. */
  readonly #refusals = new Map<string, Refusal>();
  /** When a start last failed that can work later, in milliseconds. Until one works. */
  readonly #failedStarts = new Map<string, number>();

  constructor(
    runs: RunStore,
    options: {
      places: number;
      processLimit: number;
      ownership: Pick<Ownership, 'isCertain' | 'whenCertain'>;
      counters: Counters;
      log: FastifyBaseLogger;
    },
  ) {
    this.#runs = runs;
    this.#placeCount = options.places;
    this.#processLimit = options.processLimit;
    this.#ownership = options.ownership;
    this.#counters = options.counters;
    this.#log = options.log;
  }

  /** Why the clean-up of a schedule cannot be confirmed. Nothing of it is started until then. */
  findBlocked(scheduleId: string): Blocked | null {
    return this.#cleaning.get(scheduleId) ?? null;
  }

  /** The present state of all places. Known without the database. */
  describePlaces(): { total: number; taken: number; blockedSchedules: number } {
    const taken = [...this.#places.values()].filter((use) => use === 'launched').length;
    const blockedSchedules = [...this.#cleaning.values()].filter((blocked) => blocked).length;
    return { total: this.#placeCount, taken, blockedSchedules };
  }

  /** Work that could go on now, but has to wait. Undefined if the database does not say it soon. */
  async describeWaiting(now: Date): Promise<WaitingWork | undefined> {
    // One that is being started, runs, or has ended without a saved result waits for no place. Its
    // result can also be saved while the database answers, and then only this still tells.
    const wereBusy = new Set(this.#busy);
    let open;
    try {
      open = await this.#runs.summarizeOpen(now);
    } catch (error) {
      this.#log.warn({ err: error }, 'cannot look for waiting work');
      return undefined;
    }
    const { owed, oldestInterrupted } = open;
    const waiting = owed.filter(({ id }) => !wereBusy.has(id) && !this.#busy.has(id));
    // A start that is saved but not launched needs a place like any other.
    const findWaitingFor = (reason: Obstacle) =>
      waiting.filter((one) => this.explainWaiting(one, false).reason === reason);
    return {
      forPlace: findWaitingFor('no_place'),
      suspects: findWaitingFor('waits_after_interruptions').length,
      oldestInterrupted,
    };
  }

  /** Why the next decision about a schedule is not saved, and since when. An outage is no reason. */
  findRefusal({ id, undecidedFrom }: UndecidedWork): Undecided | null {
    const refusal = this.#refusals.get(id);
    if (!refusal) return null;
    // Whatever has decided about this due time since then, also if its confirmation was lost.
    const isDecided =
      refusal.undecidedFrom && refusal.undecidedFrom.getTime() !== undecidedFrom.getTime();
    return isDecided ? null : refusal;
  }

  /** Has to end before the service answers or starts anything. Waits for the database if needed. */
  async recover(): Promise<void> {
    // Each page is a transaction of its own, because all of them together can take too long for one.
    // Before the interruptions, because the waits after those count from the moment of recording.
    let page: string | null = null;
    do {
      const last: string | null = page;
      page = await this.#repeatUntilSaved('cannot renew the next due times yet', () =>
        this.#runs.renewNextDueTimes(last),
      );
    } while (page !== null);
    const { count: interrupted, decidedAt } = await this.#repeatUntilSaved(
      'cannot record interruptions yet',
      () => this.#runs.recordInterruptions(),
    );
    if (interrupted > 0) {
      this.#log.warn({ interrupted, decidedAt }, 'an earlier process was interrupted');
    }
  }

  /** Only for work that has no further effect if it was saved, but its answer was lost. */
  async #repeatUntilSaved<T>(problem: string, save: () => Promise<T>): Promise<T> {
    for (;;) {
      try {
        return await save();
      } catch (error) {
        if (!(error instanceof DatabaseUnavailable)) throw error;
        this.#log.warn({ err: error }, problem);
        await sleep(LOOK_EVERY_MS);
      }
    }
  }

  /**
   * Takes its turn, so a launch that was decided before has happened when this is confirmed, and
   * nothing is launched afterwards.
   */
  pause(scheduleId: string): Promise<Schedule | undefined> {
    return this.#turns.take(scheduleId, async () => {
      const schedule = await this.#runs.pause(scheduleId);
      // Nothing is tried until the resume, and what stands in the way can be gone by then.
      this.#refusals.delete(scheduleId);
      return schedule;
    });
  }

  async resume(scheduleId: string): Promise<Schedule | undefined> {
    const schedule = await this.#turns.take(scheduleId, () => this.#runs.resume(scheduleId));
    this.#change.resolve();
    return schedule;
  }

  /** Takes its turn like a pause. What becomes of a start depends on whether it was launched. */
  async delete(scheduleId: string): Promise<Schedule | undefined> {
    const schedule = await this.#turns.take(scheduleId, () => {
      const attempt = this.#attempts.get(scheduleId);
      return this.#runs.delete(
        scheduleId,
        attempt && {
          id: attempt.id,
          isLaunched: attempt.launchedAt !== null,
          failure: this.#launchProblems.get(scheduleId),
        },
      );
    });
    this.#launchProblems.delete(scheduleId);
    this.#refusals.delete(scheduleId);
    return schedule;
  }

  /**
   * From now on nothing is accepted or started, also not what is already saved. Returns when every
   * command has ended, is cleaned up and has a saved result, however long that takes.
   */
  async stop(): Promise<void> {
    this.#isStopping = true;
    while (this.#busy.size + this.#places.size + this.#cleaning.size > 0) {
      await sleep(STOP_LOOK_EVERY_MS);
    }
  }

  /** The only place that looks for due work. Ends when the service stops. */
  async run(): Promise<void> {
    while (!this.#isStopping) {
      await this.#ownership.whenCertain();
      // Before reading, so that no change in the meantime is missed.
      this.#change = Promise.withResolvers();
      try {
        const now = new Date();
        const [due, owed] = await Promise.all([this.#runs.findDue(now), this.#runs.findOwed(now)]);
        if (this.#isStopping) return;
        // Needs no place, and also happens during the clean-up. Only the start has to wait.
        for (const work of due) if (!this.#busy.has(work.id)) void this.#accept(work);
        this.#fillPlaces(owed);
      } catch (error) {
        this.#log.warn({ err: error }, 'cannot look for due work');
      }
      await Promise.race([this.#change.promise, sleep(LOOK_EVERY_MS)]);
    }
  }

  /**
   * Whoever has waited longest is first. Whoever could not start goes to the end, as if it had begun
   * to wait only then. So it holds up nobody, however long a look takes and however many there are.
   */
  #fillPlaces(owed: readonly WaitingStart[]): void {
    for (const id of this.#failedStarts.keys()) {
      if (!owed.some((one) => one.id === id)) this.#failedStarts.delete(id);
    }
    const waitsSince = ({ id, since }: WaitingStart) =>
      Math.max(since.getTime(), this.#failedStarts.get(id) ?? 0);
    const free = owed
      .filter(({ id }) => !this.#busy.has(id) && !this.#cleaning.has(id))
      .toSorted((one, other) => waitsSince(one) - waitsSince(other));
    const isSuspectRunning = this.#suspects.size > 0;
    for (const { id, trouble } of chooseStarts(free, { now: Date.now(), isSuspectRunning })) {
      if (this.#places.size >= this.#placeCount) return;
      if (isSuspect(trouble)) this.#suspects.add(id);
      void this.#advance(id);
    }
  }

  /** Renews the sign of life of the service. Never ends. */
  async showLife(): Promise<never> {
    for (;;) {
      await sleep(SIGN_OF_LIFE_EVERY_MS);
      try {
        await this.#runs.noteAlive();
      } catch (error) {
        // The next one that works also covers the time in between.
        this.#log.warn({ err: error }, 'cannot save a sign of life');
      }
    }
  }

  /** Undefined if nothing of the schedule has to wait because of interruptions. */
  findInterruptionWait(owed: Owed): InterruptionWait | undefined {
    const { trouble } = owed;
    const { heldUntil } = trouble;
    const now = Date.now();
    if (heldUntil !== null && isHeld(owed, now)) {
      return { until: new Date(heldUntil) };
    }
    const isOtherRunning = this.#suspects.size > 0 && !this.#suspects.has(owed.id);
    return isOtherRunning && waitsForOthers(owed, now) ? { until: null } : undefined;
  }

  /**
   * Whether the occurrence that a schedule owes may start now, and if not, why. Undefined means that
   * nothing is known to stand in the way.
   */
  findObstacle(owed: Owed): Obstacle | undefined {
    const { id: scheduleId } = owed;
    if (this.#cleaning.has(scheduleId)) return 'last_run_not_cleaned_up';
    if (this.findInterruptionWait(owed)) return 'waits_after_interruptions';
    // A place that is only reserved can become free without a run, so it proves nothing.
    const { total, taken } = this.describePlaces();
    return !this.#places.has(scheduleId) && taken >= total ? 'no_place' : undefined;
  }

  /** `isStartSaved`: there is an attempt for it, but its command has not been launched. */
  explainWaiting(owed: Owed, isStartSaved: boolean): WaitingReason {
    // Always newer than a failed launch, because the decision before that launch has worked.
    const refusal = this.#refusals.get(owed.id);
    if (refusal?.undecidedFrom === null) return { reason: refusal.reason };
    const problem = this.#launchProblems.get(owed.id);
    if (problem) return { reason: 'cannot_be_started', detail: problem.detail };
    if (isStartSaved) return { reason: 'start_not_confirmed' };
    const reason = this.findObstacle(owed);
    if (reason !== 'waits_after_interruptions') return { reason: reason ?? 'unknown' };
    const detail = `${owed.trouble.interruptions} interrupted attempts. The cause is unknown`;
    return { reason, detail, ...this.findInterruptionWait(owed) };
  }

  /** Undefined if this process knows nothing about the attempt. */
  findAttempt(scheduleId: string, attemptId: string): CurrentAttempt | undefined {
    const attempt = this.#attempts.get(scheduleId);
    return attempt?.id === attemptId ? attempt : undefined;
  }

  /** The same without what happened after `moment`. */
  findAttemptAt(
    moment: Date,
    { scheduleId, attemptId }: { scheduleId: string; attemptId: string },
  ): CurrentAttempt | undefined {
    const attempt = this.findAttempt(scheduleId, attemptId);
    if (!attempt) return undefined;
    const { id, launchedAt, end } = attempt;
    if (!launchedAt || launchedAt > moment) return { id, launchedAt: null, end: null };
    return { id, launchedAt, end: end && end.endedAt <= moment ? end : null };
  }

  async #accept({ id: scheduleId, undecidedFrom }: UndecidedWork): Promise<void> {
    this.#busy.add(scheduleId);
    try {
      const isAccepted = await this.#turns.take(
        scheduleId,
        async () =>
          !this.#isStopping &&
          (await this.#decide({ scheduleId, undecidedFrom }, () =>
            this.#runs.accept(scheduleId, () => !this.#isStopping),
          )),
      );
      if (isAccepted) this.#change.resolve();
    } catch (error) {
      this.#log.warn({ err: error, scheduleId }, 'a due time could not be accepted yet');
    } finally {
      this.#busy.delete(scheduleId);
    }
  }

  /** Only within a turn, so that what is remembered always belongs to the latest decision. */
  async #decide<T>(
    { scheduleId, undecidedFrom }: { scheduleId: string; undecidedFrom: Date | null },
    save: () => Promise<T>,
  ): Promise<T> {
    try {
      const result = await save();
      this.#refusals.delete(scheduleId);
      return result;
    } catch (error) {
      const isAtLimit = error instanceof EndedAtLimit;
      if (isAtLimit || !(error instanceof DatabaseUnavailable)) {
        const reason = isAtLimit ? 'decision_timed_out' : 'decision_refused';
        const earlier = this.#refusals.get(scheduleId);
        const isSame = earlier?.undecidedFrom?.getTime() === undecidedFrom?.getTime();
        const since = earlier && isSame ? earlier.since : new Date();
        this.#refusals.set(scheduleId, { reason, since, undecidedFrom });
      }
      throw error;
    }
  }

  /** Takes a place, starts what the schedule owes and sees it to its end. */
  async #advance(scheduleId: string): Promise<void> {
    this.#busy.add(scheduleId);
    this.#places.set(scheduleId, 'reserved');
    try {
      const current = this.#attempts.get(scheduleId);
      const attemptId = current?.launchedAt === null ? current.id : randomUUID();
      const outcome = await this.#turns.take(scheduleId, () => this.#launch(scheduleId, attemptId));
      if (!outcome) {
        // Paused or deleted in the meantime. Others may be waiting for the place.
        this.#leavePlace(scheduleId);
        return;
      }
      if ('permanentReason' in outcome) {
        await this.#handleLaunchFailure(scheduleId, attemptId, outcome);
        // Saved like a result, so the next due time or another suspect can follow.
        if (outcome.permanentReason) this.#change.resolve();
        return;
      }
      const { launch, command } = outcome;
      const { startedAt } = command;
      const { userNumber, timeLimitSeconds: seconds } = launch.schedule;
      const limit = enforceLimit(command, { userNumber, seconds });
      const processEnd = await command.end;
      const attempt = { id: attemptId, launchedAt: startedAt };
      this.#attempts.set(scheduleId, { ...attempt, end: processEnd });
      // The clean-up ends every process of this user, also a helper that has just killed the command
      // and only has to say so. After any other end, there is nothing worth waiting for.
      if (processEnd.signal === 'SIGKILL') await Promise.race([limit, sleep(KILL_REPORT_MS)]);
      // Both begin at once and neither waits for the other.
      void this.#cleanUp(launch.schedule);
      const end = { ...processEnd, ...(await limit) };
      this.#attempts.set(scheduleId, { ...attempt, end });
      // No turn is taken during this wait. What it returns is fixed, however often it is saved.
      const output = await command.output;
      await this.#saveUntilItWorks(scheduleId, () =>
        this.#runs.saveResult(scheduleId, attemptId, { startedAt, end, output }),
      );
      this.#change.resolve();
    } catch (error) {
      // Nothing was started. The next look decides again.
      this.#log.warn({ err: error, scheduleId }, 'a schedule could not be advanced');
      // If the database is away, nobody else could start either. Otherwise only this one cannot.
      const isAway = error instanceof DatabaseUnavailable && !(error instanceof EndedAtLimit);
      if (!isAway && this.#places.get(scheduleId) === 'reserved') {
        await this.#letOthersGoFirst(scheduleId);
      }
    } finally {
      this.#busy.delete(scheduleId);
      this.#suspects.delete(scheduleId);
      if (this.#places.get(scheduleId) === 'reserved') this.#places.delete(scheduleId);
    }
  }

  /**
   * Decision and launch are one turn, so that no other request for this schedule comes between them.
   * The command starts after the transaction has ended and its lock is released.
   */
  async #launch(
    scheduleId: string,
    attemptId: string,
  ): Promise<Started | LaunchFailure | undefined> {
    if (this.#isStopping) return undefined;
    // Kept until the command runs: if an answer is lost, the next decision finds the same attempt.
    this.#attempts.set(scheduleId, { id: attemptId, launchedAt: null, end: null });
    const launch = await this.#decide({ scheduleId, undecidedFrom: null }, () =>
      this.#runs.start(scheduleId, attemptId),
    );
    if (!launch) return undefined;
    const mayStart = () => this.#ownership.isCertain && !this.#isStopping;
    let command: RunningCommand | undefined;
    try {
      command = await startCommand(launch, this.#processLimit, mayStart);
    } catch (error) {
      const failure = describeLaunchFailure(error);
      // Within this turn, because a deletion can have the next one, before the failure is saved.
      this.#launchProblems.set(scheduleId, failure);
      return failure;
    }
    // The attempt stays saved, and is used once it is certain again that nobody else starts it.
    if (!command) return undefined;
    this.#attempts.set(scheduleId, { id: attemptId, launchedAt: command.startedAt, end: null });
    this.#places.set(scheduleId, 'launched');
    if (launch.kind === 'recovery') this.#counters.recoveries += 1;
    if (launch.kind === 'retry') this.#counters.retries += 1;
    this.#launchProblems.delete(scheduleId);
    this.#failedStarts.delete(scheduleId);
    return { launch, command };
  }

  async #handleLaunchFailure(
    scheduleId: string,
    attemptId: string,
    { permanentReason, detail }: LaunchFailure,
  ): Promise<void> {
    this.#log.warn({ scheduleId, permanentReason, detail }, 'a command could not be started');
    if (permanentReason) {
      this.#leavePlace(scheduleId);
      await this.#saveUntilItWorks(scheduleId, () =>
        this.#runs.saveNotStarted(scheduleId, attemptId, permanentReason, detail),
      );
      this.#attempts.delete(scheduleId);
      this.#launchProblems.delete(scheduleId);
    } else {
      // The next decision reads the state again and finds the same attempt.
      await this.#letOthersGoFirst(scheduleId);
    }
  }

  /** Otherwise, whoever has waited longest and cannot start would always be the next one again. */
  async #letOthersGoFirst(scheduleId: string): Promise<void> {
    this.#failedStarts.set(scheduleId, Date.now());
    this.#suspects.delete(scheduleId);
    this.#leavePlace(scheduleId);
    // Only so that it is not tried all the time. The order does not depend on it.
    if (!this.#isStopping) await sleep(START_AGAIN_AFTER_MS);
  }

  async #cleanUp({ id, userNumber }: Schedule): Promise<void> {
    this.#cleaning.set(id, null);
    await cleanUp(userNumber, (blocked) => {
      if (this.#cleaning.get(id)?.reason !== blocked.reason) {
        this.#log.warn({ scheduleId: id, ...blocked }, 'a clean-up cannot be confirmed');
      }
      this.#cleaning.set(id, blocked);
    });
    this.#cleaning.delete(id);
    this.#leavePlace(id);
  }

  #leavePlace(scheduleId: string): void {
    this.#places.delete(scheduleId);
    this.#change.resolve();
  }

  /** What happened is known, so the command is never repeated, however long saving it takes. */
  async #saveUntilItWorks(scheduleId: string, save: () => Promise<void>): Promise<void> {
    for (;;) {
      await this.#ownership.whenCertain();
      try {
        return await this.#turns.take(scheduleId, save);
      } catch (error) {
        this.#log.warn({ err: error, scheduleId }, 'a result could not be saved yet');
        await sleep(SAVE_AGAIN_AFTER_MS);
      }
    }
  }
}
