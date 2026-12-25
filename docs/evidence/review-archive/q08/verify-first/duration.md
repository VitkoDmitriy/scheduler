# Time evidence

Hypotheses fixed before measurement in PLAN.md. The two single runs used 1 CPU, 144 MiB, 200 tasks, the isolated image, no network, and the same numeric identities, detached shell, millisecond date lines and post-spawn stopwatch as the fixture. The parent bracketed Date.now() with performance.now() around each endpoint and on a nominal 5 ms sampling interval. I deliberately took a pre-spawn reading too. No clock settings changed. Normal ran three commands concurrently. Loaded ran eight and two competing CPU loops in their own capped container. See duration/clock.mjs, measured/{normal,loaded}, dur.txt, duration_analysis.py and enclosing.txt. These conditions test the clock and scheduling explanation, not timing distributions for candidate services.

| Reading in ms | Normal | Loaded |
|---|---:|---:|
| Samples / completed attempts | 4547 / 143 | 4394 / 774 |
| CPU periods throttled / total | 0 / 283 | 282 / 282 |
| E minus S minus reported duration, median / p99 / maximum | −2 / −1 / 0 | −2 / 10 / 60 |
| Difference between parent wall and stopwatch intervals, range | −1 to 1 | −1 to 4 |
| Largest late start of parent stopwatch relative to S | 0 | 60 |
| Largest delay from E to exit callback | 3 | 66 |
| Largest excess of E−S over intended sleep | 15 | 66 |
| Largest E−S minus enclosing elapsed interval from before spawn | −1.157 | 1.402 |
| Largest offset shift proved by disjoint sample brackets | 0 | 3.288 |
| Longest gap between samples | 12.27 | 67.67 |

In the loaded extreme, S at 1798196459105, stopwatch at 9165, E and parent callback at 9367 in the same second. Physical E−S was 262 and parent measured 202. The parent took about 61 ms to get from before spawn to starting its timer. Parent wall and elapsed times agreed here. The command taking longer than sleep, a parent that runs late, and clock uncertainty are three different things.

The 403 archived positive results include two medium shortfalls of 16 in PD and PE3 and one of 15 in PE1, all about epoch 1798189975.04 to 1798189977.06. PD long overlaps and is short by 14. The PD offset changed from −17.933 ±0.325 to −1.281 ±0.828. PE1 and PE3 show the same direction. A common adjustment fits. Sparse two-machine samples cannot pin the change to one clock or to those command endpoints. I did not reproduce that precise step and did not force one.

**Recommendation.** The absolute allowance for quantization alone should be at most 2 ms. The difference of two truncated millisecond readings loses less than 1 ms, nearest millisecond duration adds at most 0.5 ms, and rounding outwards gives 0.5 ms headroom. This assumes a stable relation and an enclosing timer. It is not a drop-in 2 ms rule on the existing non-enclosing timer. Collect the spawn bracket and independent wall versus monotonic bounds for each interval. Use the actual possible late start and offset change for that command separately. Without a bound, a discrepancy that can change the decision is inconclusive. Neither a fixed 16 nor 60 nor 100 ms distinguishes a wrong duration from a scheduling stall. ShortTimer deducts 85 ms and still passes.

[Linux clock_gettime](https://man7.org/linux/man-pages/man3/clock_gettime.3.html) distinguishes adjustable realtime from monotonic time. A forward step can exaggerate a delay, a backward one can even reverse wall timestamps. In one verified continuous epoch use strict order on the raw time intervals, taking their resolution into account. Use causal evidence across steps, such as transaction visibility, ledger order or monotonic stamps. Otherwise report the decisive ordering as unresolved. A poll before and after a forward and reverse step might miss both. Near boundaries the same caution applies to same-VM comparisons.

## Independent check in a fresh B defect run

R07 has an intended service fault on culprit2. Its long command due 30 uses the ordinary timer. The checker separately fails it for a duration of 10003 ms. See measured/R02-R07-F06/R07/long and change.jsonl entries 181 and 221. The committed attempt was at 33.0543352 s, command S at 33.056 and E at 43.055, and reported end at 43.055. End minus commit plus 2 ms is 10002.6648, short by 0.3352 ms. VM minus host moved from −0.370 ±0.578 at 23.327 to −3.297 ±1.633 at 38.381 then −4.125 ±0.321 at 53.506. The shift fits a backward correction but the samples cannot prove within which command it occurred. This is an additional reason in an already failing run, a note in that run. The same timer in a correct service can be falsely rejected (serious 2). Both duration bounds require the measured clock relation.
