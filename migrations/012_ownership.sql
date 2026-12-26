-- Raised by every service that takes over this database. So a service that has lost its lock for a
-- while notices that another one was the owner in the meantime.
create table ownership (
  is_only_row boolean primary key default true check (is_only_row),
  number bigint not null
);
insert into ownership (number) values (0);
