-- The service died before it could save a result. When and how the command ended is unknown.
alter table attempts drop constraint attempts_result_check;
alter table attempts drop constraint attempts_check;
alter table attempts add constraint attempts_result_check
  check (result in ('succeeded', 'failed', 'interrupted'));
alter table attempts add constraint attempts_end_is_known
  check ((ended_at is not null) = (result is not null and result <> 'interrupted'));
