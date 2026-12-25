# Q09 v2: cron, intervals, time zones, daylight saving

1. **Library:** Croner 11.2.1, exact version pinned, `mode: '5-part'`, `fixedTimeRule: 'no-wildcard'`.
2. **Accepted cron:** exactly five fields with numbers (Sunday is 0 or 7), `*`, lists, ranges and steps. Everything else is rejected at creation with a message that says what is allowed: names such as `MON`, macros such as `@daily`, seconds, `L`, `W`, `#`, `?`. Day of month and day of week cannot both be restricted, because cron implementations disagree on what that means. An expression that never fires, such as 31 February, is rejected.
3. **Time zone:** `UTC`, which is the default, or an IANA name of the form Area/Place that Node accepts. Checked before Node sees it, because Node also accepts `+02:00`, `EST` and `Etc/GMT+2`, which are refused. Stored as given.
4. **Daylight saving.** Due times are always instants in UTC, so the two copies of a repeated hour have different keys.
   - `*` or a step in minutes or hours: follows the real clock. Missing times are skipped, repeated times run twice.
   - Otherwise: runs once a day per listed time. A missing time moves to the first valid moment after the gap, and times that fall together run once. Of a repeated time, only the first copy runs.
5. **Same sequence in both directions:** the latest due time is searched backwards from one millisecond after the cut-off. The count of a gap walks the same sequence in pieces that do not block the service. `match()` is never used.
6. **Intervals:** whole seconds, at least 1. The rhythm starts at the creation, the first run comes one interval later. Pause, restart and daylight saving do not move it. An interval has no time zone.
7. **Updates:** saved due times and gaps are never recalculated. New time zone data applies only to due times that are not decided yet.

**Main weakness:** Croner 11 is recent, and counting a year of a schedule that runs every minute takes about 15 s. **Simplest alternative:** `cron-schedule` 8.0.1 with our own strict check of the text. Faster, but it silently accepts nonsense such as `1foo`.
