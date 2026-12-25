Q08-architect-57, level 1, first verification. Before any executions.
1. Verify frozen input hashes and run sealed predictions blind. A realistic wrong answer prevents freezing. Preserve raw verdicts before inspection.
2. Rejudge the full set. An unintended detector, unsupported justification, or incorrect count needs review even when verdicts match.
3. Assess the implementation against the binding rules and size budget. Test concrete counterexamples on copies only.
4. Compare duration by wall and elapsed clocks with and without CPU pressure. A clock effect would change timing evidence and acceptable uncertainty, not the duration requirement.
5. Alternate paired live cases sequentially to see whether recording changes behavior. Check each workload again using targeted live controls to find gaps before the single correction.
All live measurements use the shared lock and fresh capped containers. No protection candidates. Originals immutable.
Duration probe. One CPU. Three ordinary and eight contending commands using the same shell, user switch, file and stopwatch points. Loaded run includes two workers using CPU inside the same cgroup. The real elapsed interval between enclosing spawn and exit, the narrower post-spawn interval and closely bracketed wall-clock samples distinguish timer error from late parent scheduling.
Pairs ordered PA record first, PB without first, and alternating thereafter. Extra live cases target in-flight repair in A, a second crash in B, C combined threshold, changed history in D, replayed deletion in E and distinguishing multiple interruptions in F.
