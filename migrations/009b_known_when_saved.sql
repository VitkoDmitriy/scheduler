-- The history names only what was known when something was saved. Comparing times cannot replace that.

-- Whether a failure led to a planned retry is known when it is saved. A deletion can come before it or
-- after it, and two times that are equal do not show which.
alter table attempts add column retry_planned boolean not null default false;

-- The occurrence that was unfinished at the last decision about due times (acceptance, pause, resume).
-- The due times of the next decision name it. For older ones that have ended, nothing is known.
alter table schedules add column unfinished_due_at timestamptz(3);
update schedules set unfinished_due_at = (
  select due_at from occurrences where schedule_id = schedules.id and outcome is null
);
