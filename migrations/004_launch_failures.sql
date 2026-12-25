-- Not started: the operating system could not create the process, so nothing was executed.
-- Unknown: only interrupted attempts came before, and there can be no further one.
alter table attempts drop constraint attempts_result_check;
alter table attempts drop constraint attempts_end_is_known;
-- The reason is a fixed code, the detail says it in words.
alter table attempts add column reason text;
alter table attempts add column detail text;
alter table attempts add constraint attempts_result_check
  check (result in ('succeeded', 'failed', 'interrupted', 'not_started'));
alter table attempts add constraint attempts_end_is_known
  check ((ended_at is not null) = (result is not null and result in ('succeeded', 'failed')));
alter table attempts add constraint attempts_not_started_has_reason check (
  (reason is not null) = (result is not null and result = 'not_started')
  and (detail is not null) = (reason is not null)
);

alter table occurrences drop constraint occurrences_outcome_check;
alter table occurrences add constraint occurrences_outcome_check
  check (outcome in ('succeeded', 'failed', 'not_started', 'unknown'));
