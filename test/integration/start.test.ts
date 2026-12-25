import assert from 'node:assert/strict';
import { after, before, describe, test } from 'node:test';
import { ComposeProject, waitUntil } from './compose-project.ts';

describe('start with the database', () => {
  let project: ComposeProject;

  before(async () => {
    project = await ComposeProject.create('test/integration/compose.migration.yaml');
  });
  after(() => project.remove());

  test('the service starts before its database and waits for it', async () => {
    await project.compose('up', '--detach', '--build', '--no-deps', 'scheduler');
    await project.waitForHealth(503);
    const started = await project.serviceStart();

    await project.compose('up', '--detach');

    await project.waitForHealth(200);
    assert.equal(await project.serviceStart(), started, 'the service was not restarted');
  });

  test('health follows the database without a restart of the service', async () => {
    const started = await project.serviceStart();

    await project.compose('stop', '--timeout', '5', 'db');
    await project.waitForHealth(503);
    await project.compose('start', 'db');

    await project.waitForHealth(200);
    assert.equal(await project.serviceStart(), started, 'the service was not restarted');
  });

  test('the service can also be restarted while the database is away', async () => {
    await project.compose('stop', '--timeout', '5', 'db');
    await project.compose('restart', '--timeout', '1', 'scheduler');
    await project.waitForHealth(503);

    await project.compose('start', 'db');

    await project.waitForHealth(200);
  });

  test('the service comes back by itself after a crash', async () => {
    const started = await project.serviceStart();

    await project.crashService();

    await waitUntil('the service starts again', async () => {
      return (await project.serviceStart()) !== started;
    });
    await project.waitForHealth(200);
  });

  test('data survives down and up, and no migration is applied again', async () => {
    await project.sql(`insert into migration_probe values ('saved by the test')`);

    await project.compose('down', '--timeout', '1');
    await project.compose('up', '--detach');
    await project.waitForHealth(200);

    const notes = await project.sql('select note from migration_probe order by note');
    assert.deepEqual(notes.split('\n'), ['applied', 'saved by the test']);
  });
});

describe('start with a migration that ends its transaction', () => {
  let project: ComposeProject;

  before(async () => {
    project = await ComposeProject.create('test/integration/compose.rollback-migration.yaml');
  });
  after(() => project.remove());

  test('the service stops with a clear message and does not record the migration', async () => {
    await project.compose('up', '--detach', '--build');

    assert.equal(await project.waitForServiceEnd(), 1);
    assert.match(
      await project.compose('logs', '--no-color', 'scheduler'),
      /The service cannot start: migration 902_rollback\.sql failed: .*transaction/,
    );
    const recorded = `select count(*) from schema_migrations where name = '902_rollback.sql'`;
    assert.equal(await project.sql(recorded), '0');
  });
});

describe('start over a connection that loses answers', () => {
  let project: ComposeProject;

  before(async () => {
    project = await ComposeProject.create('test/integration/compose.losing-proxy.yaml');
  });
  after(() => project.remove());

  test('the service gives up waiting, tries again and gets ready', async () => {
    await project.compose('up', '--detach', '--build');

    await project.waitForHealth(200);

    const proxy = await project.compose('logs', '--no-color', 'proxy');
    assert.match(proxy, /withholding the answer to the lock/, 'the case really happened');
  });
});

describe('start with a migration that fails', () => {
  let project: ComposeProject;

  before(async () => {
    project = await ComposeProject.create('test/integration/compose.broken-migration.yaml');
  });
  after(() => project.remove());

  test('the service stops with a clear message and leaves nothing half done', async () => {
    await project.compose('up', '--detach', '--build');

    assert.equal(await project.waitForServiceEnd(), 1);
    assert.match(
      await project.compose('logs', '--no-color', 'scheduler'),
      /The service cannot start: migration 901_broken\.sql failed: function this_function_does_not_exist\(\) does not exist/,
    );
    assert.equal(await project.sql(`select to_regclass('half_done') is null`), 't');
  });
});
