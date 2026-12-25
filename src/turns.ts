/**
 * One turn at a time per schedule: decisions, launches, results and requests of the same schedule
 * wait for each other. Different schedules never do.
 */
export class Turns {
  readonly #last = new Map<string, Promise<void>>();

  take<T>(scheduleId: string, work: () => Promise<T>): Promise<T> {
    const result = (this.#last.get(scheduleId) ?? Promise.resolve()).then(work);
    const ended = result.then(
      () => undefined,
      () => undefined,
    );
    this.#last.set(scheduleId, ended);
    void ended.then(() => {
      if (this.#last.get(scheduleId) === ended) this.#last.delete(scheduleId);
    });
    return result;
  }
}
