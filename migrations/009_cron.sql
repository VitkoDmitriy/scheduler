-- A schedule has either an interval or a cron expression. The expression is stored as it was given.
alter table schedules add column cron text;
alter table schedules alter column interval_seconds drop not null;
alter table schedules add constraint schedules_have_one_rule
  check ((cron is null) <> (interval_seconds is null));

-- For the search for ranges that still have to be counted.
create index skipped_ranges_uncounted on skipped_ranges (schedule_id, last_due_at)
  where due_times is null;
