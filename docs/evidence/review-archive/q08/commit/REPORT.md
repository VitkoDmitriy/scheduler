# Q08-architect-47 independent verification

I tested whether dating changes at PostgreSQL's commit timestamp fixes the two ordering examples and proves the service knew the outcome before starting. I also checked interpolation of the earlier C sensitivity figures.

## Reproduction

Input q8log2 excluding run-log. source.sha256 and copied.txt cover input and fresh copy including pinned dependencies. Only the prefix in copy/go.sh changed (prefix.diff). I kept supplied outputs outside copy.

For another live run use a fresh working directory. Copy the sources without outputs, set a new prefix in go.sh and the same string in prefix. Run python3 -B run.py /private/tmp/claude-501/s/846267384818/scratchpad/arch/measuring.lock there. This calls bash go.sh log once. The script acquires and releases the shared lock. The four limited services run in the supplied suite. See live.txt, copy/log.out, copy/log.events and copy/run-log. No protection candidates. Containers and network gone. Exit 0, 73.01 s including lock. All 149 selected inputs still match in rechecked.txt.

## Findings

Run python3 -B examples.py in a fresh copy without the five case directories and python3 -B corroborate.py. Outputs checked.txt and corroboration.txt. All raw start counts matched. Normal 0, early acceptance 61 of 61, launch before commit 76 of 76, slow result 0. Six counts of seven each. All 76 premature starts preceded their stamps by at least 79 ms and preceded the separate acknowledgement lines. Early acceptance count differs from 58 in the original run. Both detected every instance. Older checker missed premature launches.

Offline, one duplicate produced two complaints. Delayed insert passed. Setting attempt stamp equal to S or 0.5 ms later passed, 3 ms later failed. The ledger has millisecond precision. The original first long1 stamp precedes S by 2.427 ms. Hypothetical replies 0.1 and 100 ms after that stamp have identical inputs and both pass. These are possible explanations only. The test did not delay the network. Slow mode sleeps before commit. PostgreSQL 17 src/backend/access/transam/xact.c records the timestamp before WAL flush. Neither launch nor the moment the driver learns the outcome can be recovered from these two clocks.

## Workload C calculation

From architect-review-q08-verify45 run PYTHONPATH=. python3 -B ../architect-review-q08-verify47/speed.py. Both shift.txt and speed.txt use the same model. The second includes its dependency envelope. On 101 integer offsets 0 to 100 ms faster, conditional peak 0.41623 percent and envelope 1.29032 percent, both at 90 ms. The 25 ms grid peaks at 0.33299 and 1.01382 percent. Sensitivity estimates only.
