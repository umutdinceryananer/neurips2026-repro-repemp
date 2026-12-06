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

## Tuning tries

### 5 December 2026. Tracker, F1 and noise model. Tries made outside the repository.

Who and where. These tries were made on the human side of the project, outside this repository, with an independent prototype, before the repository had a tracker. The prototype is a second copy of the environment (SPEC.md A1 to A4, A9, A10) that is used to cross-check the repository code. The full output of every try is in logs/2026-12-05_tracker_tries_outside_repo.md.

What was looked at. Only group 1 numbers, the three low-noise F1 cells of Table 6 (coarse .520, medium .708, fine .753). No tracker and no F1 was run in a high-noise cell or outside the flat regime. The rate measurements of explorations 3 and 8 did use the high-noise cells. They are runs of the environment only, on worlds of seeds 1000 to 1039, and exploration 8 made them as fixed-level runs in the flat, R-medium and R-fine regimes. They count how often a bin changes and give no number that the paper reports. No group 2 or group 3 number was compared with anything.

Setup of every try. Seeds 0 to 29, flat regime, fixed level, uniform random pairs, the run streams of A10.4. The tracker is a detection tracker. It keeps one number, the log-odds, for every ordered pair (p, q) of pairs of different variables, for the whole run. The log-odds starts at the logit of a start belief. At a step that sets p, every visible q of another variable adds log(d / f) if its bin differs between the two readings of the step, and log((1 - d) / (1 - f)) if not. An edge is learned when its log-odds is above 0. d is the change rate of a direct child of the set pair. f is the change rate of a pair that the set pair does not affect. Both rates are measured on worlds of seeds 1000 to 1039, which are not seeds of the study. F1 compares the learned edges among the visible pairs with the true edges among the visible variables.

Explorations without any paper number.

- Explorations 1 and 2, structure of the 30 worlds. There are 300 tasks. 19 of them (6.3%) have no true edge among the visible variables. A task has 3.44 true edges and 4.70 effects on average. 26.9% of the effects among visible pairs are not true edges. Among ordered pairs of visible pairs of different variables, the base rate is .0139 for a direct edge and .0190 for an effect. A perfect learner that takes every effect as an edge has a mean F1 of .856, or .810 if F1 counts as 0 when both sets are empty. If effects that a chain of two other effects explains are removed, the ceiling is .888 and 5.7% of the true edges are lost.
- Explorations 3 and 8, change rates. Exploration 3 used its own random stream and four classes of pairs. Exploration 8 uses plain fixed-level runs of A10.4 and two classes, and is the protocol proposed for SPEC.md. The rates of exploration 8 are in the table below.

| Noise model | Level | Noise | d | f |
|---|---|---|---|---|
| observation | coarse | 0.5 | .2183 | .0332 |
| observation | medium | 0.5 | .4863 | .0993 |
| observation | fine | 0.5 | .6854 | .2318 |
| observation | coarse | 2.0 | .2470 | .1383 |
| observation | medium | 2.0 | .5325 | .3885 |
| observation | fine | 3.0 | .7597 | .7188 |
| mechanism | coarse | 0.5 | .2165 | .0097 |
| mechanism | medium | 0.5 | .4889 | .0286 |
| mechanism | fine | 0.5 | .6856 | .0656 |
| mechanism | coarse | 2.0 | .2488 | .0382 |
| mechanism | medium | 2.0 | .5278 | .1025 |
| mechanism | fine | 3.0 | .7260 | .1816 |

Tuning tries, explorations 4, 5, 6, 7 and 9. These settings were varied.

- Noise model. mechanism or observation.
- Start belief. .0139, .019, .125, .25 or .5.
- Pairs that f is measured on. Pairs that have parents and are not downstream of the set pair, or all pairs that are not downstream of it.
- Edges. Every effect, or effects without those that a chain explains (exploration 4 only).
- Task value. F1 after the last step, the mean of F1 after every 10th step, the mean over the ends of the 10 episodes, or the mean of F1 after every step.
- F1 when both sets are empty. 1 or 0.
- Tasks. Training, held-out, or all ten.

Results. Mean F1 over all ten tasks. F1 is 1 when both sets are empty, unless the row says otherwise. f is measured on pairs with parents in explorations 4 and 5, and on all pairs in explorations 6, 7 and 9.

| Exploration and setting | coarse | medium | fine |
|---|---|---|---|
| Paper, Table 6, noise 0.5 | .520 | .708 | .753 |
| 2. Perfect learner of every effect, no noise | .856 | .856 | .856 |
| 4. mechanism, start .019, last step | .871 | .896 | .883 |
| 4. mechanism, start .5, last step | .829 | .880 | .870 |
| 4. observation, start .019, last step | .789 | .875 | .884 |
| 4. observation, start .5, last step | .662 | .835 | .872 |
| 4. observation, start .5, last step, chains removed | .668 | .854 | .895 |
| 5. mechanism, start .5, mean over every 10th step | .741 | .815 | .809 |
| 5. observation, start .5, mean over every 10th step | .536 | .710 | .751 |
| 5. observation, start .5, mean over the episode ends | .547 | .726 | .770 |
| 6. mechanism, start .5, mean over every 10th step | .509 | .616 | .480 |
| 6. observation, start .5, mean over every 10th step | .539 | .716 | .757 |
| 7. observation, start .019, mean over every step | .715 | .828 | .842 |
| 7. observation, start .25, mean over every step | .599 | .755 | .794 |
| 7. observation, start .5, mean over every step | .538 | .715 | .755 |
| 9. observation, start .5, rates of exploration 8, mean over every step | .532 | .715 | .754 |
| 9. the same, with F1 = 0 when both sets are empty | .516 | .681 | .715 |
| 9. mechanism, start .5, rates of exploration 8, mean over every step | .504 | .618 | .483 |

What the tries show.

- With F1 after the last step, no setting is within .05 of all three cells. The observation model with start belief .5 is .12 to .14 too high, and higher still with a smaller start belief.
- With the mean over the steps of a task, the observation model with start belief .5 is within .02 of all three cells. In exploration 9 the standard errors of the three means are .016, .013 and .011.
- Close variants of that setting stay within .05 of the three cells. These are the mean over the episode ends, F1 = 0 when both sets are empty, and either way of measuring f. The mean over every step was taken because it needs no choice of a logging interval.
- The mechanism model did not come near the three cells in any setting. With f measured on pairs with parents, coarse is at least .18 too high. With f measured on all pairs, fine comes out lowest.
- In the row of exploration 9, held-out tasks are much higher than training tasks (.700 / .829 / .839 against .364 / .600 / .669). The reason is that beliefs are carried from task to task.
- In total about 500 triples of cells were looked at (settings times the three groups of tasks). A fit of three numbers can be chance. The check for that is the comparison with group 2 numbers after the freeze.
- The search stopped when that setting passed. No other setting was tried after it.

Status. This entry is a record and chooses nothing. The choices are written into SPEC.md (A5, A8, A9) in their own commit. Before the freeze, the repository code has to give the row of exploration 9 again, .532 / .715 / .754.

Correction, 5 December 2026. The first version of this entry and the header of the log file said that no run was made in a high-noise cell or in the R-medium regime. That was wrong, and the coding agent noticed it while it stored the record. The rate measurements of explorations 3 and 8 used the high-noise cells, and exploration 8 ran in the R-medium and R-fine regimes. The sentence is corrected in both files. The header of the log file also said that the repository code has to give the numbers of all runs again. That holds for explorations 8 and 9 only, and the header now says so. Nothing else in the log file was changed. No tracker run, no F1 and no comparison with a group 2 or group 3 number was involved.

### 5 December 2026, second look. A second setting fits, on the training tasks alone.

Why. While the record was stored, the coding agent pointed out that the paper counts its results per split (P23) and that the fit above holds for the mean over all ten tasks. Until then only the column for all ten tasks had been scanned for fits. The columns for the training tasks alone and for the held-out tasks alone were now scanned too, and one more exploration was made. Only group 1 numbers were looked at, again in the flat regime only.

What the scan of explorations 4 to 9 shows.

- On the training tasks alone, one setting is within .02 of the three cells: observation model, start belief .125, mean of F1 over the steps of a task. Exploration 7 gives .504 / .709 / .770 for it.
- On the held-out tasks alone, no setting is near the three cells. The closest one is .14 away in its worst cell.
- On all ten tasks, the setting of the first entry (observation model, start belief .5) and its close variants stay the only ones.

Exploration 10. It repeats both settings with the rates of exploration 8 and adds a diagnostic. Its full output is at the end of logs/2026-12-05_tracker_tries_outside_repo.md. The table gives the mean of F1 over the steps of a task, with F1 = 1 when both sets are empty.

| Start belief | Tasks | coarse | medium | fine |
|---|---|---|---|---|
| Paper, Table 6, noise 0.5 | not stated | .520 | .708 | .753 |
| .5 | training | .364 | .600 | .669 |
| .5 | held-out | .700 | .829 | .839 |
| .5 | all ten | .532 | .715 | .754 |
| .125 | training | .500 | .710 | .769 |
| .125 | held-out | .780 | .855 | .865 |
| .125 | all ten | .640 | .783 | .817 |

The standard errors over the 150 task values of a split are between .013 and .018.

What follows.

- Two readings fit the group 1 numbers, and these numbers cannot tell them apart. Reading A is start belief .5 with Table 6 read as the mean over all ten tasks. Reading B is start belief .125 with Table 6 read as the mean over the training tasks. The paper does not say which tasks Table 6 uses (page 22).
- No tried setting fits if Table 6 is read as held-out F1.
- The sentence of the first entry "No other setting was tried after it." was true when it was written. Exploration 10 came after it.

Diagnostic of exploration 10. The first entry says that held-out tasks score higher because beliefs are carried from task to task. That had not been tested. With all beliefs set back to the start belief at the start of every task, training and held-out tasks come out almost equal (start belief .5: .256 / .479 / .581 against .275 / .512 / .597). So carried beliefs are the cause. The small rest fits the ceilings of exploration 2, which are .847 for training tasks and .866 for held-out tasks. Setting beliefs back is not a candidate setting, because P11 says that beliefs are carried.

Three details that the first entry left open.

- Edges are counted between pairs in both sets. The true edges are the edges between pairs whose two variables are shown by the task.
- The true edges were the same at every level. No projection through the level (P22) was applied.
- The prototype uses the condition ids of the repository: fixed-coarse 0, fixed-medium 1, fixed-fine 2.

## Check results

### 6 December 2026. Rates of A5.5 and the check count of A5.8.

The script scripts/measure_rates.py measured the twelve cells of A5.5 on the measurement worlds, seeds 1000 to 1039 (A10.9). The first run, logs/20261206T004040Z_measure_rates.log, found COUNTS empty. Its counts were copied from that log into COUNTS in src/repro_wu/rates.py. The second run, logs/20261206T004926Z_measure_rates.log, gave the same counts in all twelve cells.

All twelve cells equal exploration 8 (logs/2026-12-05_tracker_tries_outside_repo.md). The cases are the same, and changes / cases gives the printed d and f in every digit.

Check count of A5.8 on the same worlds: 1833 effects among 90036 candidates, a share of .0204 (0.02035852325736372 in both logs). The start belief stays at the fixed .019, and the count changes no setting (A5.8).
