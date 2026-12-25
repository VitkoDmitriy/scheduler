-- When the end of an occurrence was saved. From then on, its schedule was free again.
alter table occurrences add column ended_at timestamptz(3);
update occurrences set ended_at = coalesce(
  (select max(attempts.ended_at) from attempts
   where attempts.schedule_id = occurrences.schedule_id and attempts.due_at = occurrences.due_at),
  accepted_at
) where outcome is not null;
alter table occurrences add constraint occurrences_end_is_known
  check ((outcome is null) = (ended_at is null));

-- The earlier occurrence that was unfinished when these due times passed, if there was one.
alter table occurrences add column unfinished_due_at timestamptz(3);
alter table occurrences add foreign key (schedule_id, unfinished_due_at)
  references occurrences (schedule_id, due_at);
alter table skipped_ranges add column unfinished_due_at timestamptz(3);
alter table skipped_ranges add foreign key (schedule_id, unfinished_due_at)
  references occurrences (schedule_id, due_at);

-- Null: still being counted.
alter table skipped_ranges alter column due_times drop not null;
