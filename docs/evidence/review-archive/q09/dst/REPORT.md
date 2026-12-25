# Q09 independent check of calendar due times

Preliminary research by architect-review for Q09-architect-03, 2026-12-25 UTC. No Q08 decision assumed. Only package APIs were exercised. No timers or containers. The design and original preference are in plan.md and position.md. Before opening architect-audit's report I recorded the findings in pre-audit.md and hashed them with the code and raw output in before-review.sha256.

## Reproduce

Check SHA256SUMS in this directory. Copy the directory without node_modules to a fresh directory. From there run

```sh
(cd deps && npm ci --ignore-scripts --no-fund --no-audit)
TZ=UTC python3 -c 'import subprocess; subprocess.run(["node","deps/check.mjs"],timeout=70,check=True)' > reproduced.jsonl
cmp run1.jsonl reproduced.jsonl
```

The recorded install used exact packages as locked in deps/package-lock.json. Node 24.19.0, ICU 78.3, tzdata 2026b, npm 11.17.0, macOS arm64. One complete experiment, exit 0, 24 rows, no retries. run1.err is empty. Exit 0 means the observations were collected. Compare the rows, including exceptions. The separate initial zdump.txt covered two zones. transitions.txt is the complete input from the system's 2026f-rearguard data.

```sh
/usr/sbin/zdump -v -c 2026,2027 America/New_York Australia/Lord_Howe America/Nuuk
```

The script checks the offsets against that saved input and the last second before and first second after each change against Node Intl. Both data versions gave the same transition at all five cuts. See the IANA rules for [New York](https://data.iana.org/time-zones/tzdb/northamerica), [Lord Howe](https://data.iana.org/time-zones/tzdb/australasia) and [Nuuk](https://data.iana.org/time-zones/tzdb/europe).

## Independent expectation

Each input has a short hand-written list of local clock readings, with no parsing. For a local reading W and transition t, use W minus the old offset only if it falls before t, and W minus the new one only if it falls at or after t. In a fold two instants qualify, in a gap neither does. The zone rules determine that much. Scheduling a replacement or suppressing a duplicate is a separate product choice.

* [Croner 11.2.1](https://github.com/Hexagon/croner/blob/11.2.1/README.md#pattern) with five fields and no-wildcard treats lists and ranges as fixed unless minute or hour contains a star or a step. Fixed jobs take the first copy and move to the first valid time on the same date, if any. Merge identical UTC instants. With a star or step, take the real matches.
* [cron-schedule 8.0.1](https://github.com/P4sca1/cron-schedule#daylight-saving-time) takes real matches when every hour is selected. Otherwise take the first copy and the instant after a gap, including at midnight.
* [cron-parser 5.12.0](https://github.com/harrisiirak/cron-parser#timezone-support) has no equally precise policy in its README. The specific-hour expectation is for comparison only. Its disqualification below depends on contradictions and an exception, independently of which policy one wants.

For each library compare strict forward iteration and reversed strict backward iteration with the expected UTC sequence within two hours on either side of the change, including the edges. Probe fresh searches at both bounds, the change, ten minutes either way, and on and one millisecond around the change and every expected instant. The expected set extends beyond the window. Each probe compares an adjacent date, including the previous or following day. In a mismatch entry the fields are cursor, direction (+1 forward or −1 backward), expected and observed. atCut is a separate diagnostic for pattern matching.

## Measured results

All times in this table are UTC on the day of the cut. Columns show the actual sequences of both successful libraries, equal to independent expectations in both directions. One cell with multiple times means distinct keys.

| Case | Cut in 2026 | Pattern | Croner | cron-schedule |
|---|---|---|---|---|
| NY-gap | Mar 8 07:00 | `30 2 * * *` | 07:00 | 07:00 |
| NY-overlap | Mar 8 07:00 | `0,15 2,3 * * *` | 07:00, 07:15 | same |
| NY-list | Nov 1 06:00 | `0,15,30,45 1 * * *` | 05:00 through 05:45 by 15 min | same |
| NY-step | Nov 1 06:00 | `*/15 1 * * *` | 05:00 through 06:45 by 15 min | 05:00 through 05:45 by 15 min |
| LH-gap | Oct 3 15:30 | `15 2 * * *` | 15:30 | 15:30 |
| LH-fold | Apr 4 15:00 | `45 1 * * *` | 14:45 | 14:45 |
| LH-hourly | Apr 4 15:00 | `45 * * * *` | 13:45, 14:45, 15:15, 16:15 | same |
| NU-midnight | Mar 29 01:00 | `15 23 * * *` | none | 01:00 |

Croner passed 214 adjacent-date probes and cron-schedule 196. The difference follows from the number of expected dates. For cron-parser, NY-gap next found 07:30 while reverse from 09:00:00.001 returned March 7. LH-gap reverse threw a loop-limit error. LH-hourly forward lost 15:15 which reverse included. NY-list gives a further counterexample. Both full traversals produced the first four times. Restart at 06:00 and next gives 06:15, absent from both traversals. An annual total or agreement of two traversals cannot detect all such faults.

Croner match() tests the clock pattern. At NY-gap 07:00 it returned false, although the due time was 07:00. At NY-list 06:00 it returned true, although the last due was 05:45. previousRuns(1, new Date(t + 1)) returned the correct inclusive result in both cases for t in integer milliseconds. This is an integration hazard, not an iteration defect.

## Implications and comparison with architect-audit

I agree on the pinned Croner option. I changed my initial preference for literal minutes because first-copy fixed appointments avoid duplicate daily actions while steps can still follow the repeated hour. Spell out both examples. The option differs from Vixie for steps without a leading star, as Croner's own README explains. Never rewrite a list as a step. For Q03, with a cursor before 05:00 and a free schedule at 06:45 on NY-step, accept 06:45, skip seven from 05:00 to 06:30. NY-list accepts 05:45 and skips three from 05:00 to 05:30. Use those UTC instants for keys. The gap collision in NY-overlap is a single 07:00 obligation followed by 07:15. A suppressed local label creates no skip. Preserve accepted instants and historical skip facts through upgrades.

I checked the proposed whitelist separately in the same Node runtime after reading the report. This reproduces the relevant observation.

```sh
node -e "for(let z of ['Australia/Lord_Howe','America/Nuuk','America/Godthab','Europe/Kyiv','Europe/Kiev','Asia/Kolkata','Asia/Calcutta','Etc/UTC','Asia/Jerusalem'])console.log(z,Intl.supportedValuesOf('timeZone').includes(z),new Intl.DateTimeFormat('en',{timeZone:z}).resolvedOptions().timeZone)"
```

America/Nuuk resolved to America/Godthab and Europe/Kyiv to Europe/Kiev. Both supplied names were absent from the list. Asia/Kolkata likewise resolved to Asia/Calcutta. Accept UTC by default or a slash-qualified IANA name recognized by the runtime. Preserve the accepted spelling. This deliberately excludes bare abbreviations and raw offsets. Test transitions when upgrading the runtime.

I would allow numeric minute, hour, day, month, weekday with star, lists, ranges and steps. Require one of day-of-month and weekday to be a literal star to avoid ambiguous combined expressions. Filter the offered syntax, use library validation and check for a future occurrence. Do not implement a parser. Omit seconds, year, aliases, names, modifiers and calendar extensions. Those dialect restrictions and default UTC are recommendations. I did not evaluate all validation edge cases, long gaps, performance or other runtimes.

For elapsed intervals choose whole positive seconds and an immutable UTC creation anchor A. With period P, due times are A + kP for k ≥ 1. Between exclusive cursor c and inclusive now n the first index is max(1, floor((c − A)/P) + 1) and the last is floor((n − A)/P). When free, take the last if any and record older ones by index. Apply the approved pause boundary through the resume instant. A held occurrence keeps its old key. Never reset A or move it with DST. Keep any schedule zone for presentation only. I see no requirement for fractional seconds, a one-year ceiling or a separate start option. This part is arithmetic and design judgment.
