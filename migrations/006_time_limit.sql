-- Whether the command was still running at its time limit, and whether the service could kill it then.
-- Null as long as the end is not known. Earlier attempts had no limit.
alter table attempts add column limit_reached boolean;
alter table attempts add column kill_worked boolean;
update attempts set limit_reached = false, kill_worked = false where ended_at is not null;
alter table attempts add constraint attempts_limit_is_known
  check ((ended_at is null) = (limit_reached is null) and (ended_at is null) = (kill_worked is null));
