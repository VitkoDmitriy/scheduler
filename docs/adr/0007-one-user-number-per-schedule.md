# Every schedule runs its commands as its own user number

Before another attempt starts, every process of the last one must be gone, also those that hid in a new session. So each schedule gets its own operating system user number, saved with it and never used again. One call then reaches every process of that user and nothing else. The service checks whether any is left and repeats it if so. The service runs as root with only the rights to change users, and commands get none.

## Considered options

- **Process group or a marker in the environment:** hidden processes survive, and a command can kill the service.
- **Native helper that adopts orphaned processes:** a command can kill it, so it needs an own user as well.
- **cgroup for each run:** cleans up as well and needs no saved number. It needs Docker 28, and with one common user, commands can still kill each other.
- **Pool of numbers:** nothing to save, but a job loses access to its own files when its number changes.

## Consequences

- Numbers go from 30000 to 59998. When they are used up, no schedule can be created.
- Linux counts processes of a number over all containers of a machine. A second installation shares the process limit, and a user of the host with the same number can end these commands.
- If the clean-up cannot be confirmed, the schedule keeps its place and starts nothing. If all places are blocked, someone has to restart the container.
- Folders that several schedules share must belong to group 20000.
- Remapped users and rootless Docker are not supported, and native Linux was tested only on the machines of GitHub ([Q13](../decisions/q13-failure-checks.md)).
