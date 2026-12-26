// Read-only check of the explicitly provided Compose fixture account.
// No application rows or secrets returned.
const pg = require('/app/node_modules/pg');
(async () => {
  const c = new pg.Client({connectionString: TEST_CONFIGURATION,connectionTimeoutMillis:2000});
  try {
    await c.connect();
    await c.query('BEGIN READ ONLY');
    const info = (await c.query("SELECT current_setting('is_superuser') AS superuser, current_setting('transaction_read_only') AS readonly")).rows[0];
    const privileges = (await c.query(`SELECT t AS relation,
      has_table_privilege(current_user,t,'SELECT') AS read,
      has_table_privilege(current_user,t,'INSERT') AS insert,
      has_table_privilege(current_user,t,'UPDATE') AS update,
      has_table_privilege(current_user,t,'DELETE') AS delete
      FROM unnest($1::text[]) AS t ORDER BY t`,
      [['schedules','occurrences','attempts','skipped_ranges','outputs','ownership','service_lives','request_keys']])).rows;
    await c.query('ROLLBACK');
    console.log(JSON.stringify({uid:process.getuid(),gid:process.getgid(),databaseUrlInherited:Object.hasOwn(process.env,'DATABASE_URL'),node:process.version,pg:require('/app/node_modules/pg/package.json').version,info,privileges}));
  } finally {await c.end()}
})().catch(()=>{console.error('permission check failed');process.exitCode=1});
