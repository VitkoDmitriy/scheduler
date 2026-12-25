-- Up to this moment, every due time is accepted or skipped. The next one always comes after it, whatever
-- the time zone data say after an update of the image.
alter table schedules add column decided_until timestamptz(3);
update schedules set decided_until = greatest(
  created_at,
  (select max(due_at) from occurrences where schedule_id = schedules.id),
  (select max(last_due_at) from skipped_ranges where schedule_id = schedules.id)
);
alter table schedules alter column decided_until set not null;
