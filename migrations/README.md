# Migrations

Plain SQL files, applied in the order of their names when the service starts, each exactly once and in its own transaction. Never change a file that has been applied somewhere. Add a new one instead.
