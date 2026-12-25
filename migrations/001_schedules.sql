-- Operating system users for commands. Given out in order and never again, not even after a deletion.
create sequence schedule_user_numbers as integer minvalue 30000 maxvalue 59998 no cycle;

create table schedules (
  id uuid primary key,
  user_number integer not null unique default nextval('schedule_user_numbers'),
  name text,
  command text not null,
  interval_seconds integer not null check (interval_seconds >= 1),
  timezone text not null,
  env jsonb not null,
  working_directory text,
  retries integer not null check (retries between 0 and 5),
  time_limit_seconds integer not null check (time_limit_seconds between 1 and 86400),
  state text not null default 'active' check (state in ('active', 'paused', 'deleted')),
  created_at timestamptz(3) not null
);
