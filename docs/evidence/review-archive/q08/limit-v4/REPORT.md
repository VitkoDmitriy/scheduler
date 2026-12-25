# Q08-38 workload C v4

Independent recalculation by architect-review. Python 3.9.6. No live measurements. Source and expected output copied unchanged from docs/evidence/q08-crash-loop/c-limit. Only use this directory outside the repository.

    python3 -B verify.py > results.txt
    python3 -B single.py > single.txt

verify.py calls the supplied deterministic run function for each seed in one range per row and prints cumulative frequencies with elapsed time in seconds. Compare each final row, not the sum of intermediate checkpoints. A 240 second alarm bounds the calculation. single.py checks my v3 counterexample under the corrected calculation and stops after at most five seconds. It reads the acceptance step without changing the model. The kill branch retains only saves by the kill time, otherwise leaving the interrupted occurrence for recovery.

The two old 0.15 to 2 rows are prefixes of the same sequence, both generated from zero. Their raw counts match the two checkpoints. Combining them doubles the weight of seeds 0 to 14999. My full range 0 to 34999 gives 24744, 7319, 2928 and 9 for minima 7, 6, 5 and 4. That is 70.7%, 20.9%, 8.4% and 9 cases. The same correction can be made with one invocation of python3 -B c-floor.py 0.15 2 35000 with enough time. The 95,000 evaluations are scenarios across four parameter sets, not a measurement of frequency in operation.
