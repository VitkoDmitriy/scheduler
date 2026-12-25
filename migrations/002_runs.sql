-- The first due time that is neither accepted nor skipped yet. Everything before it is accounted for.
alter table schedules add column next_due_at timestamptz(3);
update schedules set next_due_at = created_at + interval_seconds * interval '1 second';
alter table schedules alter column next_due_at set not null;
create index schedules_by_due_time on schedules (next_due_at) where state = 'active';

-- An accepted due time. Open until it has an outcome.
create table occurrences (
  schedule_id uuid not null references schedules (id),
  due_at timestamptz(3) not null,
  accepted_at timestamptz(3) not null,
  outcome text check (outcome in ('succeeded', 'failed')),
  primary key (schedule_id, due_at)
);
-- A schedule runs one occurrence at a time.
create unique index one_open_occurrence on occurrences (schedule_id) where outcome is null;

create table attempts (
  id uuid primary key,
  schedule_id uuid not null,
  due_at timestamptz(3) not null,
  number integer not null check (number >= 1),
  started_at timestamptz(3) not null,
  result text check (result in ('succeeded', 'failed')),
  ended_at timestamptz(3),
  duration_ms bigint,
  exit_code integer,
  signal text,
  unique (schedule_id, due_at, number),
  foreign key (schedule_id, due_at) references occurrences (schedule_id, due_at),
  check ((result is null) = (ended_at is null))
);
-- Two running attempts would be an overlap.
create unique index one_attempt_without_result on attempts (schedule_id) where result is null;

-- One entry for each gap, however many due times it contains.
create table skipped_ranges (
  schedule_id uuid not null references schedules (id),
  first_due_at timestamptz(3) not null,
  last_due_at timestamptz(3) not null,
  due_times bigint not null check (due_times >= 1),
  accepted_due_at timestamptz(3) not null,
  primary key (schedule_id, last_due_at),
  check (first_due_at <= last_due_at)
);
