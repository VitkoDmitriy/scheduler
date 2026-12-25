import assert from 'node:assert/strict';
import { readdir, readFile } from 'node:fs/promises';
import { test } from 'node:test';

const MIGRATIONS = new URL('../../migrations/', import.meta.url);
const TRANSACTION_CONTROL =
  /(^|;)\s*(begin|start\s+transaction|commit|end|rollback|abort|savepoint|release|prepare\s+transaction)\b/i;

// The service notices a migration that ends its transaction only after that has taken effect.
test('no migration controls its transaction itself', async () => {
  const files = (await readdir(MIGRATIONS)).filter((name) => name.endsWith('.sql'));
  assert.ok(files.length > 0);
  for (const file of files) {
    const sql = await readFile(new URL(file, MIGRATIONS), 'utf8');
    assert.doesNotMatch(sql.replaceAll(/--.*$/gm, ''), TRANSACTION_CONTROL, file);
  }
  assert.match('alter table a add b text;\n  COMMIT;', TRANSACTION_CONTROL, 'it would be found');
});
