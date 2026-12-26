# Migrations

Plain SQL files, applied in the order of their names when the service starts, each exactly once and in its own transaction. The database remembers the names.

- **Only add new files.** Never change, rename, merge or remove one after the delivery.
- `001_initial.sql` was made from the files of the development. A database from that time contains names that no version since the delivery knows.
- The service refuses a database with a name that it doesn't know, and changes nothing in it. So an older version never runs on the database of a newer one.
