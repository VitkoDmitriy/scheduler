-- The end of the output of completed attempts. Only the latest ones of a schedule are kept.
create table outputs (
  attempt_id uuid primary key references attempts (id),
  schedule_id uuid not null references schedules (id),
  -- The order in which the attempts of a schedule have completed.
  position bigint generated always as identity,
  stdout bytea not null,
  stdout_truncated boolean not null,
  stdout_incomplete boolean not null,
  stderr bytea not null,
  stderr_truncated boolean not null,
  stderr_incomplete boolean not null
);
create unique index outputs_of_schedule on outputs (schedule_id, position);
