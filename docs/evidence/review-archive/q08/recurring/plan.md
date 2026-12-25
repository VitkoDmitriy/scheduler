# Plan fixed before measurements

The hypothesis is that a single successful recovery cannot clear the evidence of a recurrent disturbance. With two places and X due every 3 s, kill once per accepted X, 0.35 s after the first command start. X runs 1 s on recovery. Y needs 6 s in one piece and is due every 12 s. Release the due times in [0,24), then drain until second 37. Read back via HTTP after one additional restart. Only the outside observer knows which starts trigger a kill, and the two scripted variants know their timetable and identities. No candidates.

1. Immediate. Expect eight X results, Y due 0 interrupted eight times and unsaved at second 24. With the input stopped, the first Y should finally complete.
2. Wrong. X first launches at 0, 3, 12, 21, 30. After the second crash keep Y held to second 60. Expect five X completions, no Y completion despite quiet windows.
3. Witness. Same X times, Y eligible immediately. Expect five X completions, both Y results saved before 24. In both scripts expect X due 9, 15 and 18 skipped with a reason. Each launch retains the original accepted due time and key. Any unexpected setup, timing or identity failure must be reported separately.
