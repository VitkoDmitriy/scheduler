-- Operating system users for commands. Given out in order and never again, not even after a deletion.
create sequence schedule_user_numbers as integer minvalue 30000 maxvalue 59998 no cycle;

create table schedules (
  id uuid primary key,
  user_number integer not null unique default nextval('schedule_user_numbers'),
  name text,
  command text not null,
  interval_seconds integer check (interval_seconds >= 1),
  timezone text not null,
  env jsonb not null,
  working_directory text,
  retries integer not null check (retries between 0 and 5),
  time_limit_seconds integer not null check (time_limit_seconds between 1 and 86400),
  state text not null default 'active' check (state in ('active', 'paused', 'deleted')),
  created_at timestamptz(3) not null,
  -- The first due time that is neither accepted nor skipped yet.
  next_due_at timestamptz(3) not null,
  -- Since when the schedule is paused. Null if it is not.
  paused_at timestamptz(3),
  -- When the schedule was deleted. It is kept, because its history stays readable.
  deleted_at timestamptz(3),
  -- Stored as it was given.
  cron text,
  -- The occurrence that was unfinished at the last decision about due times (acceptance, pause,
  -- resume). The due times of the next decision name it.
  unfinished_due_at timestamptz(3),
  -- Up to this moment, every due time is accepted or skipped. The next one always comes after it,
  -- whatever the time zone data say after an update of the image.
  decided_until timestamptz(3) not null,
  -- What the rules for crash loops remember (src/crash-loops.ts).
  strikes integer not null default 0,
  interruptions integer not null default 0,
  trouble_since timestamptz(3),
  last_interrupted_at timestamptz(3),
  last_run_ms bigint,
  start_deadline timestamptz(3),
  held_until timestamptz(3),
  constraint schedules_have_one_rule check ((cron is null) <> (interval_seconds is null)),
  constraint schedules_pause_is_known check ((state = 'paused') = (paused_at is not null)),
  constraint schedules_deletion_is_known check ((state = 'deleted') = (deleted_at is not null))
);
create index schedules_by_due_time on schedules (next_due_at) where state = 'active';

-- An accepted due time. Open until it has an outcome.
create table occurrences (
  schedule_id uuid not null references schedules (id),
  due_at timestamptz(3) not null,
  accepted_at timestamptz(3) not null,
  -- Unknown: only interrupted attempts came before, and there can be no further one.
  outcome text check (outcome in ('succeeded', 'failed', 'not_started', 'unknown')),
  -- When its end was saved is not known, only a time shortly before. Until then it was certainly
  -- unfinished. Null: still unfinished, or unknown.
  unfinished_until timestamptz(3),
  -- The occurrence before this due time, if something is known about it. Null: nothing is known.
  previous_due_at timestamptz(3),
  -- Why nothing followed, although a retry, a recovery or a first attempt was still possible.
  reason text check (reason = 'deleted'),
  primary key (schedule_id, due_at),
  constraint occurrences_schedule_id_unfinished_due_at_fkey
    foreign key (schedule_id, previous_due_at) references occurrences (schedule_id, due_at),
  constraint occurrences_reason_belongs_to_an_end check (reason is null or outcome is not null)
);
-- A schedule runs one occurrence at a time.
create unique index one_open_occurrence on occurrences (schedule_id) where outcome is null;

create table attempts (
  id uuid primary key,
  schedule_id uuid not null,
  due_at timestamptz(3) not null,
  number integer not null check (number >= 1),
  started_at timestamptz(3) not null,
  -- Interrupted: the service died before it could save a result. When and how the command ended is
  -- unknown. Not started: the operating system could not create the process.
  result text check (result in ('succeeded', 'failed', 'interrupted', 'not_started')),
  ended_at timestamptz(3),
  duration_ms bigint,
  exit_code integer,
  signal text,
  -- Why it was not started: a fixed code, and the detail says it in words.
  reason text,
  detail text,
  -- Whether the command was still running at its time limit, and whether the service could kill it
  -- then. Null as long as the end is not known.
  limit_reached boolean,
  kill_worked boolean,
  -- Known when the failure is saved. A deletion can come before it or after it, and two times that
  -- are equal do not show which.
  retry_planned boolean not null default false,
  unique (schedule_id, due_at, number),
  foreign key (schedule_id, due_at) references occurrences (schedule_id, due_at),
  constraint attempts_end_is_known
    check ((ended_at is not null) = (result is not null and result in ('succeeded', 'failed'))),
  constraint attempts_not_started_has_reason check (
    (reason is not null) = (result is not null and result = 'not_started')
    and (detail is not null) = (reason is not null)
  ),
  constraint attempts_limit_is_known check (
    (ended_at is null) = (limit_reached is null) and (ended_at is null) = (kill_worked is null)
  )
);
-- Two running attempts would be an overlap.
create unique index one_attempt_without_result on attempts (schedule_id) where result is null;

-- One entry for each gap, however many due times it contains.
create table skipped_ranges (
  schedule_id uuid not null references schedules (id),
  first_due_at timestamptz(3) not null,
  last_due_at timestamptz(3) not null,
  -- Null: not counted yet.
  due_times bigint check (due_times >= 1),
  accepted_due_at timestamptz(3),
  -- As in an occurrence.
  previous_due_at timestamptz(3),
  -- The rule that skipped these due times, and when that was decided.
  reason text not null check (reason in ('newer_due_time_accepted', 'paused', 'deleted')),
  decided_at timestamptz(3) not null,
  -- What belongs to the rule. Without a resume, the due times had already passed before the pause.
  paused_at timestamptz(3),
  resumed_at timestamptz(3),
  primary key (schedule_id, last_due_at),
  check (first_due_at <= last_due_at),
  constraint skipped_ranges_schedule_id_unfinished_due_at_fkey
    foreign key (schedule_id, previous_due_at) references occurrences (schedule_id, due_at),
  constraint skipped_ranges_rule_is_known check (
    (reason = 'newer_due_time_accepted') = (accepted_due_at is not null)
    and (reason = 'paused') = (paused_at is not null)
  )
);
-- For the search for ranges that still have to be counted.
create index skipped_ranges_uncounted on skipped_ranges (schedule_id, last_due_at)
  where due_times is null;

-- When the service was there. Each start adds a row and then renews its last sign of life.
create table service_lives (
  id bigint generated always as identity primary key,
  began_at timestamptz(3) not null,
  seen_at timestamptz(3) not null,
  -- It was asked to stop. What was still running then was not interrupted by a crash.
  is_stopping boolean not null default false
);

-- Requests that a client may repeat, with the answer that they got. Kept for good.
create table request_keys (
  -- The same key for another kind of request is another key.
  kind text not null check (kind in ('create_schedule', 'import')),
  key text not null check (length(key) between 1 and 255),
  -- SHA-256 of the body, byte for byte.
  fingerprint bytea not null check (length(fingerprint) = 32),
  -- The answer as it was sent. Only null inside of the transaction that claims the key.
  status smallint,
  body text,
  primary key (kind, key)
);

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

-- Raised by every service that takes over this database. So a service that has lost its lock for a
-- while notices that another one was the owner in the meantime.
create table ownership (
  is_only_row boolean primary key default true check (is_only_row),
  number bigint not null
);
insert into ownership (number) values (0);
