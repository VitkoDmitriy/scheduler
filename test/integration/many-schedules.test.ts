import assert from 'node:assert/strict';
import { randomUUID } from 'node:crypto';
import { after, before, beforeEach, describe, test } from 'node:test';
import { setTimeout as sleep } from 'node:timers/promises';
import { ComposeProject, hasEnded, waitUntil, type Json } from './compose-project.ts';

const OBSERVER = 'test/integration/compose.observer.yaml';
const ZONES = ['Europe/Berlin', 'America/New_York', 'America/Vancouver', 'Asia/Kolkata'];
/** Together far more than the 5 s that the database allows for a transaction, on any machine. */
const SCHEDULES = 600;
const SAVING_MS = 10;
const INTERVAL_MS = 2_000;
const WORK = `echo "$(date +%s%3N) $SCHEDULER_DUE_TIME $SCHEDULER_IDEMPOTENCY_KEY" >> /data/$LEDGER
  until [ -e "/data/$LEDGER-end" ]; do sleep 0.05; done`;

interface Renewal {
  readonly id: string;
  readonly dueAt: number;
  readonly time: number;
  readonly transaction: string;
  /** The number of the owner of the database at that moment. */
  readonly owner: number;
}

/** What the database of the test notes itself. Only in tables of its own. */
const NOTES = `
  create schema noted;
  create table noted.renewals (position bigserial, id uuid, due_at timestamptz,
    time timestamptz default clock_timestamp(), transaction text default pg_current_xact_id()::text,
    owner bigint);
  create table noted.interruptions (time timestamptz default clock_timestamp());
  -- Whoever changes this schedule, or commits an interruption (null), is held and logs the mark.
  create table noted.held (id uuid, mark text);
  create function noted.hold(held_mark text) returns void language plpgsql as $$ begin
    if held_mark is not null then
      raise log '%', held_mark;
      perform pg_sleep(30);
    end if;
  end $$;
  create function noted.renewal() returns trigger language plpgsql as $$ begin
    perform noted.hold((select mark from noted.held where id = new.id));
    perform pg_sleep(tg_argv[0]::float8 / 1000);
    insert into noted.renewals (id, due_at, owner)
      select new.id, new.next_due_at, number from public.ownership;
    return new;
  end $$;
  create function noted.interruption() returns trigger language plpgsql as $$ begin
    perform noted.hold((select mark from noted.held where id is null));
    insert into noted.interruptions default values;
    return new;
  end $$;
  create constraint trigger interruption after update on attempts deferrable initially deferred
    for each row when (new.result = 'interrupted') execute function noted.interruption();`;

/** The service with many cron schedules that are not due for months. */
class ManySchedules {
  readonly project: ComposeProject;
  /** By the ID of the schedule. */
  readonly #rightDueTimes = new Map<string, number>();

  constructor(project: ComposeProject) {
    this.project = project;
  }

  async create(count: number): Promise<void> {
    const month = ((new Date().getUTCMonth() + 6) % 12) + 1;
    const schedules = Array.from({ length: count }, (_, index) => ({
      command: 'true',
      cron: `${index % 60} ${index % 24} 15 ${month} *`,
      timezone: ZONES[index % ZONES.length],
    }));
    const { status, body } = await this.project.post('/import', { version: 1, schedules });
    assert.equal(status, 201);
    assert.equal(body.ids.length, count);
    // The service only shows the next due time of active ones.
    await this.project.sql(`update schedules set state = 'active', paused_at = null; ${NOTES}`);
    for (const { id, nextDueAt } of (await this.project.get('/schedules')).body.schedules) {
      this.#rightDueTimes.set(id, Date.parse(nextDueAt));
    }
    assert.equal(this.#rightDueTimes.size, count);
  }

  /** In the order in which every start has to go through them. */
  get ids(): string[] {
    return [...this.#rightDueTimes.keys()].sort();
  }

  /**
   * Only while the service is down. As if new time zone data moved every due time, one half to an
   * earlier moment, the other half to a later one. Some of them are paused. From now on, saving one
   * takes the given time.
   */
  async makeOutdated(savingMs: number): Promise<void> {
    await this.project.sql(`
      drop trigger if exists renewal on schedules;
      truncate noted.renewals, noted.interruptions, noted.held;
      update schedules set next_due_at = next_due_at +
          case when user_number % 2 = 0 then interval '1 hour' else interval '-1 hour' end,
        state = case when user_number % 3 = 0 then 'paused' else 'active' end,
        paused_at = case when user_number % 3 = 0 then now() end
      where cron is not null and state <> 'deleted';
      create trigger renewal before update on schedules for each row
        when (new.cron is not null and new.next_due_at <> old.next_due_at)
        execute function noted.renewal(${savingMs});`);
  }

  /** Gets the service ready in any case, whatever the test before has left behind. */
  async reset(): Promise<void> {
    await this.project.sql(`drop trigger if exists renewal on schedules; delete from noted.held`);
    await this.project.compose('restart', '--timeout', '5', 'scheduler');
    await this.project.waitForHealth(200);
  }

  /**
   * Starts the service and kills it as soon as it changes this schedule, or at the COMMIT of the
   * interruptions (null), when everything else in that transaction is done.
   */
  async startAndKillAt(id: string | null): Promise<void> {
    const mark = `held ${randomUUID()}`;
    const held = id === null ? 'null' : `'${id}'`;
    await this.project.sql(`insert into noted.held values (${held}, '${mark}')`);
    const db = this.project.followLog('db');
    try {
      await this.project.compose('start', 'scheduler');
      await waitUntil('the service is held', async () => db.read().includes(mark));
      assert.equal((await this.project.get('/schedules')).status, 503);
      await this.project.kill();
    } finally {
      db.stop();
      await this.project.sql('delete from noted.held');
    }
  }

  /** All that are committed. */
  async readRenewals(): Promise<Renewal[]> {
    const inMs = (column: string) => `(extract(epoch from ${column}) * 1000)::bigint`;
    const rows = await this.project.sql(`select id, ${inMs('due_at')}, ${inMs('time')}, transaction,
      owner from noted.renewals order by position`);
    return rows
      .split('\n')
      .filter((row) => row !== '')
      .map((row) => {
        const [id = '', dueAt, time, transaction = '', owner] = row.split('|');
        return {
          id,
          dueAt: Number(dueAt),
          time: Number(time),
          transaction,
          owner: Number(owner),
        };
      });
  }

  /** Each of them was saved once, however often the service has started, and is right. */
  async assertRenewed(ids = this.ids): Promise<Renewal[]> {
    const renewals = await this.readRenewals();
    const sorted = renewals.map(({ id, dueAt }) => [id, dueAt]).sort();
    assert.deepEqual(
      sorted,
      ids.map((id) => [id, this.#rightDueTimes.get(id)]),
    );
    return renewals;
  }
}

describe('the start with many cron schedules', { concurrency: true }, () => {
  const createProject = async (count: number, ...files: string[]): Promise<ManySchedules> => {
    const project = await ComposeProject.create(OBSERVER, ...files);
    await project.compose('up', '--detach', '--build');
    await project.waitForHealth(200);
    const many = new ManySchedules(project);
    await many.create(count);
    return many;
  };
  const readStarts = async (project: ComposeProject, ledger: string) =>
    (await project.readLedger(ledger)).map(([time, dueTime, key]) => ({
      time: Number(time),
      dueTime,
      key,
    }));

  describe('and a database that saves slowly', { concurrency: false }, () => {
    let many: ManySchedules;
    let project: ComposeProject;
    before(async () => {
      many = await createProject(SCHEDULES);
      ({ project } = many);
    });
    after(() => project.remove());
    beforeEach(() => many.reset());

    /** Its command runs until the sign `<ledger>-end`. It is due every 2 s. */
    const createWork = async (ledger: string): Promise<string> => {
      const settings = {
        command: WORK,
        intervalSeconds: INTERVAL_MS / 1_000,
        env: { LEDGER: ledger },
      };
      const { id } = await project.createSchedule(settings);
      await waitUntil('a running command', async () => {
        return (await project.readLedger(ledger).catch(() => [])).length === 1;
      });
      return id;
    };
    /** The interrupted run is completed by a second attempt, which began after the recovery. */
    const assertCompleted = async (id: string, ledger: string): Promise<void> => {
      await waitUntil('the second attempt', async () => {
        return (await project.readLedger(ledger)).length >= 2;
      });
      const [first, second] = await readStarts(project, ledger);
      assert.deepEqual([second?.dueTime, second?.key], [first?.dueTime, first?.key]);
      const renewed = (await many.readRenewals()).map(({ time }) => time);
      const recorded = (
        await project.sql(
          'select (extract(epoch from time) * 1000)::bigint from noted.interruptions',
        )
      ).split('\n');
      assert.equal(recorded.length, 1, 'the interruption was recorded once');
      const recoveredAt = Math.max(...renewed, Number(recorded[0]));
      assert.ok(second && second.time >= recoveredAt, 'it started before the end of the recovery');

      const schedule = (await project.get(`/schedules/${id}`)).body;
      assert.deepEqual([schedule.interruptions, schedule.isSuspect], [1, false]);
      await project.giveSign(`${ledger}-end`);
      const readFirst = async () =>
        (await project.history(id)).find(({ dueAt }) => dueAt === first?.dueTime);
      await waitUntil('its end', async () => hasEnded(await readFirst()));
      assert.deepEqual(
        (await readFirst()).attempts.map(({ state }: Json) => state),
        ['interrupted', 'succeeded'],
      );
      // What it missed is one gap. Each due time is in one entry, and none is missing.
      let entries: Json[] = [];
      await waitUntil('the due time after the gap', async () => {
        entries = (await project.history(id)).reverse();
        return entries.filter(({ type }) => type === 'occurrence').length >= 2;
      });
      let next = Date.parse(first?.dueTime ?? '');
      for (const { type, dueAt, firstDueAt, lastDueAt, dueTimes } of entries) {
        const [from, to] = type === 'skipped' ? [firstDueAt, lastDueAt] : [dueAt, dueAt];
        assert.equal(from, new Date(next).toISOString());
        const count = (Date.parse(to) - Date.parse(from)) / INTERVAL_MS + 1;
        if (type === 'skipped') assert.equal(dueTimes, count);
        next = Date.parse(to) + INTERVAL_MS;
      }
      assert.equal(entries.filter(({ type }) => type === 'skipped').length, 1);
      assert.equal((await project.request('DELETE', `/schedules/${id}`)).status, 200);
    };

    /**
     * Starts the service, which gets no further than to the page with the schedule in the middle: that
     * one is locked, so nothing of its page is changed. Until the returned function unlocks it.
     */
    const startUpToThePage = async (): Promise<() => Promise<void>> => {
      const middle = many.ids[SCHEDULES / 2];
      const unlock = await project.holdTransaction(
        `select from schedules where id = '${middle}' for update`,
      );
      const db = project.followLog('db');
      // The log also has the refusals of earlier tests. Only those after this line count.
      const line = `locked ${randomUUID()}`;
      const isRefused = () => {
        const [, ...later] = db.read().split(line);
        return later.at(-1)?.includes('canceling statement due to lock timeout') ?? false;
      };
      try {
        await project.sql(`do $$ begin raise log '${line}'; end $$`);
        await project.compose('start', 'scheduler');
        await waitUntil('the page is refused', async () => isRefused());
        const { status, body } = await project.get('/schedules');
        assert.deepEqual([status, body.error.code], [503, 'starting']);
        const saved = (await many.readRenewals()).length;
        assert.ok(saved > 0, 'the pages before it are saved');
        assert.ok(saved <= SCHEDULES / 2, 'but nothing after it');
        return unlock;
      } catch (error) {
        await unlock();
        throw error;
      } finally {
        db.stop();
      }
    };

    test('the service gets ready, although all of them together take too long', async () => {
      const id = await createWork('slow');
      await project.kill();
      await many.makeOutdated(SAVING_MS);
      await project.compose('start', 'scheduler');

      await project.waitForHealth(200);

      const renewals = await many.assertRenewed();
      const [first, last] = [renewals[0]?.time ?? NaN, renewals.at(-1)?.time ?? NaN];
      assert.ok(last - first > 5_000, `inconclusive: all of them took only ${last - first} ms`);
      await assertCompleted(id, 'slow');
    });

    test('killed between two pages, in a page and at the end, it goes on and counts nothing twice', async () => {
      const id = await createWork('killed');
      await project.kill();
      await many.makeOutdated(SAVING_MS);

      const unlock = await startUpToThePage();
      await project.kill().finally(unlock);

      const last = many.ids[SCHEDULES - 1] ?? '';
      await many.startAndKillAt(last);
      assert.ok((await many.readRenewals()).every(({ id }) => id !== last));

      await many.startAndKillAt(null);
      assert.equal(await project.sql('select count(*) from noted.interruptions'), '0');

      await project.compose('start', 'scheduler');
      await project.waitForHealth(200);

      await many.assertRenewed();
      await assertCompleted(id, 'killed');
    });

    test('somebody takes over between two pages: the service saves nothing more', async () => {
      await project.kill();
      await many.makeOutdated(SAVING_MS);
      const unlock = await startUpToThePage();
      const started = await project.serviceStart();

      let other = NaN;
      try {
        const raise = 'update ownership set number = number + 1 returning number';
        other = Number(await project.sql(raise));
        // It ends, and Docker starts the next one.
        await waitUntil('it has ended', async () => (await project.serviceStart()) !== started);
      } finally {
        await unlock();
      }
      await project.waitForHealth(200);

      const owners = (await many.assertRenewed()).map(({ owner }) => owner);
      assert.ok(owners.includes(other - 1), 'inconclusive: it had saved nothing before');
      assert.ok(!owners.includes(other), 'it went on, although somebody had taken over');
    });

    test('exactly one page and one schedule more: none is left out', async () => {
      const renewAll = async (ids?: string[]) => {
        await project.kill();
        await many.makeOutdated(0);
        await project.compose('start', 'scheduler');
        await project.waitForHealth(200);
        return many.assertRenewed(ids);
      };
      const pages = Map.groupBy(await renewAll(), ({ transaction }) => transaction);
      const pageSize = Math.max(...[...pages.values()].map(({ length }) => length));
      assert.ok(pageSize < SCHEDULES, 'all of them were saved in one transaction');

      for (const count of [pageSize + 1, pageSize]) {
        const left = many.ids.slice(0, count);
        await project.sql(`update schedules set state = 'deleted', deleted_at = now(), paused_at = null
          where cron is not null and state <> 'deleted' and id not in ('${left.join("','")}')`);
        await renewAll(left);
      }
    });

    test('several schedules interrupted together: each keeps its own values', async () => {
      // What is known about them from before, and what has to follow. In the order of their starts.
      const [long, short] = ['1 hour', '0 s'];
      const cases = [
        { ledger: 'longest', strikes: 5, before: 6, since: long, isSuspect: true, waitMs: null },
        { ledger: 'fourth', strikes: 3, before: 7, since: long, isSuspect: true, waitMs: 10_000 },
        { ledger: 'new', strikes: 0, before: 0, since: null, isSuspect: false, waitMs: null },
        { ledger: 'third', strikes: 2, before: 3, since: short, isSuspect: true, waitMs: 5_000 },
        { ledger: 'once', strikes: 1, before: 5, since: short, isSuspect: false, waitMs: null },
      ];
      const works: ((typeof cases)[number] & { id: string })[] = [];
      for (const one of cases) works.push({ ...one, id: await createWork(one.ledger) });
      await project.kill();
      await project.sql('truncate noted.interruptions');
      for (const { id, strikes, before, since } of works) {
        if (since === null) continue;
        const moment = `now() - interval '${since}'`;
        await project.sql(`update schedules set strikes = ${strikes}, interruptions = ${before},
          trouble_since = ${moment}, last_interrupted_at = ${moment} where id = '${id}'`);
      }

      await many.startAndKillAt(null);
      assert.equal(await project.sql('select count(*) from noted.interruptions'), '0');
      await project.compose('start', 'scheduler');
      await project.waitForHealth(200);

      /** What the service has recorded last, and what it shows now. */
      const read = async () => {
        const { schedules } = (await project.get('/schedules')).body;
        const log = await project.compose('logs', '--no-color', '--no-log-prefix', 'scheduler');
        const lines = log.split('\n').filter((line) => line.startsWith('{'));
        const recorded = lines
          .map((line): Json => JSON.parse(line))
          .findLast(({ msg }) => msg === 'an earlier process was interrupted');
        const decided = Date.parse(recorded?.decidedAt);
        const shown = works.map(({ id, ledger }) => {
          const one = schedules.find((schedule: Json) => schedule.id === id);
          const until = one.waitsAfterInterruptions?.until ?? null;
          const waitMs = until && Date.parse(until) - decided;
          return { ledger, interruptions: one.interruptions, isSuspect: one.isSuspect, waitMs };
        });
        return { interrupted: recorded?.interrupted, decided, shown };
      };
      const { interrupted, decided, shown } = await read();
      assert.equal(interrupted, works.length);
      assert.deepEqual(
        shown,
        works.map(({ ledger, before, isSuspect, waitMs }) => {
          return { ledger, interruptions: before + 1, isSuspect, waitMs };
        }),
      );
      assert.equal(await project.sql('select count(*) from noted.interruptions'), '5');

      // The rest shows only later. `longest` runs meanwhile, so the other suspects wait for it.
      const sleepUntil = (moment: number) => sleep(Math.max(0, moment - Date.now()));
      await sleepUntil(decided + 10_000);
      await project.kill();
      await project.compose('start', 'scheduler');
      await project.waitForHealth(200);
      const [longest] = (await read()).shown;
      assert.equal(longest?.waitMs, 40_000, 'only trouble that has lasted long allows such a wait');

      // Both could start now. The one with the shorter last run is first, however late that is.
      await waitUntil('the next start of `third`', async () => {
        return (await project.readLedger('third')).length === 2;
      });
      assert.equal((await project.readLedger('fourth')).length, 1, 'it ran longer than `third`');
      // After short trouble, nobody waits longer than 25 s for others. `fourth` still has to.
      await sleepUntil(decided + 25_000);
      const { schedules } = (await project.get('/schedules')).body;
      const fourth = schedules.find(({ id }: Json) => id === works[1]?.id);
      assert.deepEqual(fourth.waitsAfterInterruptions, { until: null });
    });
  });

  describe('and an answer that is lost', () => {
    let many: ManySchedules;
    before(async () => {
      many = await createProject(
        SCHEDULES,
        'test/integration/compose.lost-answer-proxy.yaml',
        'test/integration/compose.lost-page-answer.yaml',
      );
    });
    after(() => many.project.remove());

    test('a page that is saved, although the service does not learn it, has no further effect', async () => {
      const { project } = many;
      await project.kill();
      await many.makeOutdated(0);
      await project.compose('start', 'scheduler');
      await project.waitForHealth(200);

      const log = await project.compose('logs', '--no-color', '--no-log-prefix', 'proxy');
      assert.match(log, /withholding the answer to the commit/);
      await many.assertRenewed();
    });
  });
});
