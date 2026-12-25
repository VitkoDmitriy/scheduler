-- Only for the tests. A second application would fail, because the table exists.
create table migration_probe (note text not null);
insert into migration_probe values ('applied');
