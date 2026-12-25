-- Only for the tests. Without a check, it would be recorded as applied without its table.
create table never_there (id int);
rollback;
