-- When the end of an occurrence was saved is not known, only a time shortly before. Until then it was
-- certainly unfinished. Null: still unfinished, or unknown.
alter table occurrences drop constraint occurrences_end_is_known;
alter table occurrences rename column ended_at to unfinished_until;

-- The migration before this one took the acceptance where it knew no end. That says nothing.
update occurrences set unfinished_until = null
where unfinished_until = accepted_at and not exists (
  select from attempts
  where attempts.schedule_id = occurrences.schedule_id and attempts.due_at = occurrences.due_at
    and attempts.ended_at is not null
);

-- The occurrence before these due times, if something is known about it. Null: nothing is known.
alter table occurrences rename column unfinished_due_at to previous_due_at;
alter table skipped_ranges rename column unfinished_due_at to previous_due_at;
