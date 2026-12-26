-- What the rules for crash loops remember about each schedule (src/crash-loops.ts).
alter table schedules add column strikes integer not null default 0;
alter table schedules add column interruptions integer not null default 0;
alter table schedules add column trouble_since timestamptz(3);
alter table schedules add column last_interrupted_at timestamptz(3);
alter table schedules add column last_run_ms bigint;
alter table schedules add column start_deadline timestamptz(3);
alter table schedules add column held_until timestamptz(3);

-- When the service was there. Each start adds a row and then renews its last sign of life.
create table service_lives (
  id bigint generated always as identity primary key,
  began_at timestamptz(3) not null,
  seen_at timestamptz(3) not null,
  -- It was asked to stop. What was still running then was not interrupted by a crash.
  is_stopping boolean not null default false
);
