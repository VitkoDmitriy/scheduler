-- When the schedule was deleted. It is kept, because its history stays readable.
alter table schedules add column deleted_at timestamptz(3);
alter table schedules add constraint schedules_deletion_is_known
  check ((state = 'deleted') = (deleted_at is not null));

-- Why nothing followed, although a retry, a recovery or a first attempt was still possible.
alter table occurrences add column reason text check (reason = 'deleted');
alter table occurrences add constraint occurrences_reason_belongs_to_an_end
  check (reason is null or outcome is not null);

alter table skipped_ranges drop constraint skipped_ranges_reason_check;
alter table skipped_ranges add constraint skipped_ranges_reason_check
  check (reason in ('newer_due_time_accepted', 'paused', 'deleted'));
