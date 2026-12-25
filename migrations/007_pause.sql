-- Since when the schedule is paused. Null if it is not.
alter table schedules add column paused_at timestamptz(3);
alter table schedules add constraint schedules_pause_is_known
  check ((state = 'paused') = (paused_at is not null));

-- The rule that skipped these due times, and when that was decided.
alter table skipped_ranges add column reason text not null default 'newer_due_time_accepted'
  check (reason in ('newer_due_time_accepted', 'paused'));
alter table skipped_ranges alter column reason drop default;
alter table skipped_ranges add column decided_at timestamptz(3);
update skipped_ranges set decided_at = accepted_at from occurrences
  where occurrences.schedule_id = skipped_ranges.schedule_id and due_at = accepted_due_at;
alter table skipped_ranges alter column decided_at set not null;

-- What belongs to the rule. Without a resume, the due times had already passed before the pause.
alter table skipped_ranges alter column accepted_due_at drop not null;
alter table skipped_ranges add column paused_at timestamptz(3);
alter table skipped_ranges add column resumed_at timestamptz(3);
alter table skipped_ranges add constraint skipped_ranges_rule_is_known check (
  (reason = 'newer_due_time_accepted') = (accepted_due_at is not null)
  and (reason = 'paused') = (paused_at is not null)
);
