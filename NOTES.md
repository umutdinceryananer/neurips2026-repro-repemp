# NOTES

Decisions, deviations from the paper, check results and timings. New entries go at the end of their section.

## Tuning rules. Approved on 4 December 2026.

These rules were written before any code for the tracker or the rules, and before any result.

SPEC.md section 2 lists the paper numbers. They fall into three groups.

Group 1, tuning numbers. Settings may be chosen by looking at these.

- For the environment, the belief tracker and the F1 details (A1 to A5, A8, A9), the three low-noise F1 cells of Table 6. coarse at noise 0.5 is .520. medium at noise 0.5 is .708. fine at noise 0.5 is .753.
- For the level rules and the choice rule (A6, A7, A14), the flat, R-coarse and R-fine columns of Table 7, all rows.

Group 2, check numbers. These are never used to choose a setting. They are compared with our results after the settings are frozen.

- The three high-noise F1 cells of Table 6. coarse at noise 2.0 is .343. medium at noise 2.0 is .370. fine at noise 3.0 is .185.
- Every other number of SPEC.md section 2 that is not in group 1 or group 3. This includes the identifiable-edge percentages of Table 6, Table 1 without its Factored row, and the entries under "Other numbers".

Group 3, claim numbers. These are never looked at for any choice. Our own numbers for them are produced at the end, after the verdict rule is written down.

- Table 2, all rows.
- The R-medium column of Table 7.
- The Factored row of Table 1.

Rules.

1. A setting is chosen only with group 1 numbers. The values tried and the result of each try are logged in this file.
2. When the settings are frozen, the freeze is a commit. Group 2 numbers are compared only after that commit.
3. If a group 2 check fails, one round of corrections is allowed. After that round the group 2 numbers count as used, and the write-up says so.
4. After the first run that produces a group 3 number, no setting is tuned any more. Runs with other declared readings of SPEC.md are reported as sensitivity checks, next to the main result.
