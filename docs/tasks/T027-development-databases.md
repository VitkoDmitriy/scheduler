# T027 Refuse the database of a development version

**Decided by the lead engineer** (`llm-log/architect.md`, entry 777).

**Objective:** a database that this version doesn't know leads to a clear message, not to a wrong history.

**Needs:** every ticket that adds a migration. Before T026, which tests the restarts of the final form.

**Behavior**
1. `schema_migrations` already contains the names of all applied migrations. **If it contains a name that this version doesn't have, the service doesn't start.** It checks this before it applies anything, under the same lock, and changes nothing in the database.
2. The message says what was found, that the database comes from another version, that nothing was changed, and what to do: start the matching version, or use a new, empty volume and keep the old one. It ends like the other expected errors at the start, without a stack trace.
3. **All migrations until now become one file with a new name,** for example `001_initial.sql`, with the same resulting schema. So every database of a development version has names that the delivered version doesn't know. Steps that only convert old rows go away.
4. After the delivery, migrations are only added, never changed or merged. `migrations/README.md` says so.

**Acceptance criteria**
1. The service refuses a database with an unknown name, with the message. Schema and rows are the same before and after.
2. The schema from the one file is the same as from all the single files. Compare it once with `pg_dump --schema-only` and report the result. **Also compare the rows that the migrations themselves create,** for example that of `ownership`. A comparison of the schema doesn't show them.
3. An empty database works. After an ordinary restart, and after `docker compose down` and `up` with the same volume, schedules, history and owed work are still there. Use the existing tests where they show it already.

**Not included:** converting old databases, a version number of its own, any automatic deletion.

**Definition of Done:** as in T002.
