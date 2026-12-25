# Size of the corrected checking program

**Question.** The corrected program has 976 counted lines, the limit is 850. What can go, and what does it cost?

**Setup.** 2026-12-25, run by `architect`, not reproduced by anyone yet. The scripts here cut the program of `architect-audit` (`q08-check-2/check.py`, `harness.py`) step by step. Both versions then judged the same 207 stored runs: 110 live runs and 29 built cases of the first version, 3 live runs of the corrected harness, and the cases of `architect-review`. This is a size experiment, not the program itself.

Counted are all non-empty lines of `check.py`, the three SQL files (97), and the parts of `harness.py` that influence a verdict (170 before, 134 after).

| Version | Lines | Same verdict as with 976 |
|---|---:|---:|
| Everything is checked, duplicates removed | 883, and 892 with the rule for unknown orders restored | 206 of 207 |
| Also without the duration of a command | 854 | 207 of 207 |
| Also without waiting information and status texts | 788 | 191 of 207 |

**What was removed as a duplicate.**

- The search through all possible orders of transactions, first replaced by "inconclusive as soon as two transactions could not see each other" (38 lines less). That never happened in 113 live runs, but it changed the agreed meaning: an unknown order that does not matter is harmless. [reduce_order.py](reduce_order.py) restores this with 9 lines. Each such pair is also tried the other way round. A first attempt at it sorted S13 wrongly and was corrected before anything was built on it.
- API rules that already follow from "the API result equals the attempt in the database" (11), support for the old recording format (7), a branch that no recorded value could reach (1).
- The calculation of when a run ends (36). The harness now waits until nothing is owed, or until a fixed time after every limit. If something is still owed then, the program already says inconclusive.

**The one different verdict (H05).** The service reports the end of one command 799 ms too early. That is the deliberate defect.

- The longer version calls the run failed, because of an API rule that compares the two times without considering a clock change. Such a rule would also fail a correct service whose clock is set back by 1 ms.
- Both versions have a second rule for the same defect. It allows for measured clock changes. The old recording has no such measurements, so this rule says unclear.
- **Inconclusive is the justified verdict for the old recording.** The nine other reported ends of the schedule are 1 to 3 ms after the real end, so a defect is very likely, but a clock change was not measured and cannot be ruled out. A new recording contains the measurements and has to fail.

**Live check.** PA, PB and PF were recorded once with the shorter harness. All three gave no failed and no unclear rule with each of the three versions checked on them.

**The smallest version** no longer finds these defects by itself: G02, G03, M02, M03, M04, M07, M08, M09, M11. In all of them the service shows wrong or missing waiting information.

**Limitations.** The stored runs were recorded with the old harness, so correct runs come out as inconclusive, not as passed. The comparison shows that both versions judge alike, not that either is right. The full set of 116 live runs has not been recorded again. New corrections would add lines.

[comparison.txt](comparison.txt) lists every difference.

**Decision of the lead engineer (`llm-log/architect.md`, entry 460):** the version that checks everything, with a final limit of 900 lines.

**Recordings.** `run.tar.gz` holds the three live runs. The stored runs are in [the preserved research](../../../research/README.md).
