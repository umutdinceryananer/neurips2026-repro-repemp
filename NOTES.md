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

### 7 December 2026. The rules (A6, A7, A13, A14). Tries made outside the repository.

What was looked at. Only the group 1 numbers for the rules, which are the flat, R-coarse and R-fine columns of Table 7. No score and no run was computed in code for R-medium. The prototype refuses that regime.

| Rule of Table 7 | flat | R-coarse | R-fine |
|---|---|---|---|
| RepEmp | .02 / .02 / .97 | .02 / .08 / .91 | .02 / .02 / .97 |
| EnvEmp | .02 / .02 / .97 | .02 / .02 / .97 | .02 / .02 / .97 |
| InfoGain | .34 / .33 / .33 | .34 / .33 / .33 | .33 / .33 / .33 |

What else was known. These points are written down because they cannot be undone.

- The planning assistant knows the claim, as everyone who reads CLAUDE.md does.
- It read page 22 of the paper. One sentence there says how EnvEmp and InfoGain spread their choices over the levels in all regimes, R-medium included. A14 does not need that sentence. The three group 1 columns of Table 7 already show equal shares.
- While the form of the RepEmp score was chosen, the assistant worked out by hand that the two readings of A6.5 prefer different levels in R-medium for a "noise-aware" learner. Reading "width" prefers fine there and reading "half" prefers medium. For this reason no reading was chosen. Both are run as conditions of their own (A16), and the verdict rule will say how they are read.

Choices and their reasons.

1. eps = .05 (A7.3). The lowest share in the three columns is .02 and the highest is .97. With eps = .05 a level that never has the highest score gets .017, and a level that always has it gets .967.
2. InfoGain (A14). Its shares are one third per level in all three columns. A rule that takes the highest score has such shares only when its scores tie. So the chance of detection is taken as the same at the three levels.
3. RepEmp (A6). The table gives s(l) of A6.8 for coarse / medium / fine. A "noise-blind" learner has the values of the last column in every regime.

| Reading | flat | R-coarse | R-fine | noise 0.5 at every level |
|---|---|---|---|---|
| width | 2.000 / 6.000 / 13.996 | 2.000 / 5.467 / 7.043 | 1.999 / 5.467 / 13.996 | 2.000 / 6.000 / 13.996 |
| half | 2.000 / 5.998 / 12.933 | 2.000 / 3.677 / 3.767 | 1.734 / 3.677 / 12.933 | 2.000 / 5.998 / 12.933 |

   In all three regimes and with both readings, fine has the highest score. This agrees with the RepEmp row of Table 7, where fine has .97, .91 and .97.
4. Exploration for the pair (A7.3). The paper has no number for it. Exploration 11 below was run with and without it.

Forms of the RepEmp score that were looked at and dropped. They were worked out by hand with rough numbers, not in code.

- One channel from the bin that the learner asks for to the bin that it sees at level l. In R-coarse this form prefers coarse, where Table 7 has fine at .91. Dropped with group 1.
- One channel over all goals, with a score of mean reliability times log2 of the number of goals. In R-coarse this form prefers medium. Dropped with group 1.
- The expected number of goals that are reached, which is the sum of r in place of the sum of C(r). It also has fine on top in the three regimes. It was not taken, because the paper defines the score as a mutual information.

Exploration 11. Seeds 0 to 4, the regimes flat, R-coarse and R-fine, all six tracker variants, the pair chosen by EnvEmp (A13). Two level rules stand in for the rules of A6 and A14. One gives fine the highest score at every step, as A6 does in these regimes while n is 1 or more. The other is the uniform random rule. The table gives the share of the visible pairs of a task that were set at least once, as the range over the six variants.

| Regime | Level rule | Without exploration for the pair | With exploration for the pair |
|---|---|---|---|
| flat | fine at .967 | .32 to .63 | .96 to .98 |
| flat | uniform | .29 to .62 | .96 to .98 |
| R-coarse | fine at .967 | .06 to .48 | .94 to .98 |
| R-coarse | uniform | .06 to .70 | .95 to .99 |
| R-fine | fine at .967 | .31 to .65 | .94 to .97 |
| R-fine | uniform | .07 to .66 | .95 to .98 |

Without exploration for the pair the learner stays on a few pairs. This is why A7.3 uses eps for the pair too.

Exploration 12. The same seeds and regimes, with the level rules of A6 and A14 as they are written in SPEC.md and with exploration for both choices. The table gives the shares of coarse, medium and fine as the range over the six variants.

| Level rule | Regime | Table 7 | coarse | medium | fine |
|---|---|---|---|---|---|
| RepEmp "width" | flat | .02 / .02 / .97 | .028 to .036 | .028 to .037 | .927 to .944 |
| RepEmp "width" | R-coarse | .02 / .08 / .91 | .017 to .020 | .016 to .020 | .959 to .967 |
| RepEmp "width" | R-fine | .02 / .02 / .97 | .024 to .038 | .024 to .039 | .923 to .952 |
| RepEmp "half" | flat | .02 / .02 / .97 | .029 to .035 | .029 to .035 | .931 to .942 |
| RepEmp "half" | R-coarse | .02 / .08 / .91 | .016 to .020 | .015 to .021 | .959 to .968 |
| RepEmp "half" | R-fine | .02 / .02 / .97 | .025 to .042 | .024 to .042 | .916 to .951 |
| InfoGain | flat | .34 / .33 / .33 | .333 to .333 | .335 to .336 | .331 to .332 |
| InfoGain | R-coarse | .34 / .33 / .33 | .332 to .333 | .331 to .331 | .336 to .336 |
| InfoGain | R-fine | .33 / .33 / .33 | .334 to .336 | .332 to .333 | .332 to .334 |

What the two explorations show.

- InfoGain has one third per level, as in Table 7.
- RepEmp has fine on top in all three regimes, as in Table 7. In flat and R-fine its share of fine is .92 to .95 where Table 7 has .97. The cause is A6.9. In a task without a learned edge among the visible pairs, n is 0, the three scores tie, and the level is drawn uniformly.
- In R-coarse Table 7 has .08 for medium. Ours has about .02. Our score does not depend on the beliefs while n is 1 or more. The score of the paper seems to depend on them.
- The F1 values of these runs are in the log. They were not compared with any number of the paper.

A note on rule 4. A run that produces a group 3 number is a run in R-medium of a condition of A16 whose F1 or level shares are computed. Tests that only step through R-medium with stand-in rules, and compute neither, are not such runs. The coding agent asked for this to be said.

Limits of this record. The prototype is not in the repository. It computes a belief with the exp of numpy, where A13.6 names the exp of the math module, so its runs need not agree with the repository in every digit. The full output of explorations 11 and 12 is in logs/2026-12-07_rule_tries_outside_repo.md.

Status. This entry records the tries (rule 1). The choices are written into SPEC.md (A6, A7, A13, A14, A16) in their own commit. The rules are frozen by a later commit, after the check runs in flat, R-coarse and R-fine.

## Reductions and deviations

Where this work does less than the paper, or does it in another way. Each point names the entry of SPEC.md that holds the detail.

- Scope. The main comparison is made in the R-medium regime only, for the three level rules of Table 2 with EnvEmp interventions (CLAUDE.md, "Our scope").
- Tracker. The paper gives no update rule (P14). Our tracker is one family with six variants (A5.8). No variant is claimed to be the tracker of the paper.
- Noise model. The main comparison runs with the "observation" model only (A9.8). The "mechanism" model stays in the code and the tests.
- Table 6, right half. The paper gives one F1 per cell and names no tasks (P25). We give the training tasks, the held-out tasks and all ten tasks (A8.8).
- Table 6, left half. The identifiable edges are postponed (A15). They are taken up after the main run if time is left, and otherwise reported as not reproduced.
- Normalized SHD is not reported (A8.10). Only F1 is.

## Gates

Written on 7 December 2026, before any tracked run in a regime other than flat. This entry is the freeze of rule 2 for the environment, the tracker and F1 (A1 to A5, A8, A9). From here on these settings do not change, apart from the one round of corrections that rule 3 allows.

The six tracker variants of A5.8 go through every gate one by one. A gate never takes a variant out of the runs. It only says how much weight the write-up gives to it.

Readings of Table 6. The paper does not say which tasks Table 6 uses (P25), and F1 can count as 1 or as 0 when both sets are empty (A8.5). So a reading of Table 6 is a group of tasks together with a score. The group is the training tasks or all ten tasks. The score is F1 or F1z. The task value is always the mean over the steps (A8.7). The held-out tasks alone are not a reading, because no tried setting came near the low-noise cells with them.

A reading is for Table 6 only. Tables 1 and 2 are compared per split with F1, and F1z is given next to it (A8.7, A8.8).

Gate G1, low-noise cells (group 1). For a variant and a reading, G1 passes when the three flat cells are all within .05 of .520, .708 and .753. The reading of a variant is its passing reading with the smallest worst gap. A variant without a passing reading fails G1.

Gate G2, high-noise cells (group 2). It uses the fixed-level runs in the regimes R-coarse, R-medium and R-fine, and for each variant the reading that G1 gave to it. Each high-noise cell is in two of these regimes. Its value is the mean of its two table values. G2 passes for a variant when all three points hold.

- Each of the three high-noise cells is within .10 of the paper. The paper has .343 for coarse at 2.0, .370 for medium at 2.0 and .185 for fine at 3.0.
- fine at 3.0 is the lowest of the three.
- Each high-noise cell is below the flat cell of the same level.

A variant that failed G1 has no reading and fails G2.

What follows from G2.

- The main comparison is run for all six variants in every case.
- The write-up gives the results of all six variants and names those that passed G1 and G2. The verdict is read from those.
- If no variant passes G2, the write-up says so, and the verdict says that the fixed-level check failed in the high-noise cells.
- The one round of corrections of rule 3 may be used once, for all variants together, and only before the first run that produces a group 3 number.

Low-noise cells in the other regimes. Each low-noise cell is also in one of the regimes R-coarse, R-medium and R-fine. These values are reported next to the flat values. They are not part of a gate.

An overlap in the tuning rules. The last row of Table 7 names the fixed level with the best graph recovery in each regime. It follows from Table 6. Its R-medium entry is in the R-medium column of Table 7, so the tuning rules put it into group 3. The Table 6 cells of the R-medium regime are in group 1 and group 2. The fixed-level runs in R-medium show which fixed level is best there. They have to be made, because the comparison with Table 6 is the first item of our scope (CLAUDE.md). The overlap is handled like this.

- For rule 4, a fixed-level run does not count as a run that produces a group 3 number. The first such run is the first run in R-medium in which a level rule chooses the level.
- No gate tests which fixed level is best in R-medium. The comparison is printed and reported, and nothing is chosen with it.
- If the round of corrections of rule 3 is used, the write-up says that the best fixed level in R-medium was known at that time.

Verdict rule. It is in the section "Verdict rule" below. It was written on 10 December 2026, before the first run that produces a group 3 number.

## Verdict rule

Written on 10 December 2026, before any run of a condition of A16 in R-medium. The commit that adds this section is the freeze of rule 2 for the rules (A6, A7, A13, A14, A16), with A7 as changed on 10 December 2026 (A7.4, A7.6). From here on no setting changes. The round of corrections of rule 3 ends with the first run in R-medium of a condition of A16. No round of corrections was used.

The claim numbers (.703, .425, .376, the gap .278 and the medium share .63) are used in this section only to judge the result, as CLAUDE.md does. No setting is chosen with them.

### What was known when this was written

- Everything in this file and in SPEC.md, the claim in CLAUDE.md, and Tables 6 and 7 of the paper.
- Which level each RepEmp rule prefers in R-medium. It follows from A6.8 and the noise of R-medium (P7), and needs no run. The table gives s(l) for coarse / medium / fine. While n is 1 or more, a rule takes the level with the highest score in 95 of 100 choices (A7). While n is 0, the three scores tie.

| Reading | noise-aware, R-medium | Preferred | noise-blind, every regime | Preferred |
|---|---|---|---|---|
| width | 1.999 / 6.000 / 7.043 | fine | 2.000 / 6.000 / 13.996 | fine |
| half | 1.734 / 5.998 / 3.767 | medium | 2.000 / 5.998 / 12.933 | fine |

  So only the three noise-aware variants with reading "half" are expected to choose medium mostly. The planning assistant worked out the preferred levels by hand before the reading was fixed (entry of the rule tries, 7 December). The numbers of this table were computed after A6 was fixed.
- The fixed-level runs in R-medium (Check results, gate G2). Under the reading of each variant, medium at 0.5 has .71 to .72 there, coarse at 2.0 has .03 to .20 and fine at 3.0 has .00 to .09.
- Gate G2 failed for every variant. Our learner loses more from steps at a noisy level than the learner of the paper (entry "After gate G2").
- The level shares of the runs of 7 December in flat, R-coarse and R-fine, and that 31 of those runs depend on the platform (Check results, 10 December 2026).

### Main analysis

1. Runs. scripts/level_rules.py R-medium, from a clean commit whose selection has the margin of A7.4. The four conditions of A16, the six tracker variants, seeds 0 to 29, the noise model "observation" (A9.8).
2. Values. For each condition and variant, the table value of F1 on the held-out tasks (A8.8), with the mean over the steps as task value (A8.7). Its SEM over the 150 seed-task instances, with n - 1 (A8.9). For each RepEmp condition and variant, the share of medium among all level choices of the 30 seeds and the ten tasks.
3. Combinations. A combination is one of the two RepEmp conditions (reading "width" or "half") together with one of the six variants. There are 12. Each is compared with InfoGain of the same variant.

### Criteria for a combination

- (a) Gap. d = F1(RepEmp) - F1(InfoGain). (a) holds when d >= 2 * sqrt(SEM(RepEmp)^2 + SEM(InfoGain)^2) and d >= .139. The number .139 is half of the gap of the claim.
- (b) Medium. (b) holds when the share of medium is above .5.
- (c) Gate. (c) holds when the variant passed gate G2. No variant passed it.

The claim holds in our runs for a combination when (a) and (b) hold.

### Verdict

- verified. It needs (a), (b) and (c) for every combination whose variant passed G2, and at least one such combination. No variant passed G2, so the verdict cannot be verified.
- falsified. It needs (a) or (b) to fail in all 12 combinations, and an answer of the authors that confirms A5 and A6 as their method. Without such an answer it is not given.
- inconclusive. Every other case.

The justification of the verdict says the following.

- For which combinations the claim holds in our runs, grouped by the reading of A6.5 and the noise knowledge of A5.6. If it holds for some combinations and not for others, it names the assumption that decides it.
- That G2 failed for every variant, and the direction of the bias. A rule that keeps away from noisy levels gains more in our runs than in the paper.

### Side views

They are reported and do not change the verdict.

- (a) with the last step as task value, and (a) with F1z.
- RepEmp against random: the gap, and the gap in combined SEMs.
- InfoGain against random. They choose levels with the same distribution (A14.4), so their gap is chance. It is given in combined SEMs.
- A paired test per seed of RepEmp against InfoGain. For each seed, the mean of the five held-out task values of each condition, and their difference. The mean of the 30 differences, its SEM with n - 1, and t = mean / SEM.
- The SEM over the 30 per-seed means (A8.9), next to the SEM over the 150 instances.
- The same table values for the training tasks.

### Numbers of the paper

The F1 values .703 (RepEmp), .425 (InfoGain) and .376 (random), the gap .278 and the medium share .63 are put next to ours, with the relative deviation (ours minus the paper, divided by the paper). A deviation above 15% is named in the write-up. It does not change the verdict.

### Failures

If a run fails or a result file is missing, there is no verdict. The failure is logged and reported.

## Check results

### 6 December 2026. Rates of A5.5 and the check count of A5.8.

The script scripts/measure_rates.py measured the twelve cells of A5.5 on the measurement worlds, seeds 1000 to 1039 (A10.9). The first run, logs/20261206T004040Z_measure_rates.log, found COUNTS empty. Its counts were copied from that log into COUNTS in src/repro_wu/rates.py. The second run, logs/20261206T004926Z_measure_rates.log, gave the same counts in all twelve cells.

All twelve cells equal exploration 8 (logs/2026-12-05_tracker_tries_outside_repo.md). The cases are the same, and changes / cases gives the printed d and f in every digit.

Check count of A5.8 on the same worlds: 1833 effects among 90036 candidates, a share of .0204 (0.02035852325736372 in both logs). The start belief stays at the fixed .019, and the count changes no setting (A5.8).

### 7 December 2026. Gate G1, flat regime.

Source: results/fixed_levels_flat.csv, made by scripts/fixed_levels.py at commit ffb7d7e (log logs/20261207T150406Z_fixed_levels_flat.log). In the flat regime the "noise-aware" and the "noise-blind" variant of a start belief give the same numbers, so the table has one block per start belief. The numbers are table values of the mean over the steps. The gap is the largest distance of the three cells from .520, .708 and .753.

| Start belief | Tasks | Score | coarse | medium | fine | Worst gap | G1 |
|---|---|---|---|---|---|---|---|
| .5 | training | F1 | .3640 | .6003 | .6690 | .1560 | fails |
| .5 | all ten | F1 | .5319 | .7147 | .7541 | .0119 | passes |
| .5 | training | F1z | .3555 | .5657 | .6301 | .1645 | fails |
| .5 | all ten | F1z | .5162 | .6807 | .7151 | .0379 | passes |
| .125 | training | F1 | .5003 | .7097 | .7693 | .0197 | passes |
| .125 | all ten | F1 | .6399 | .7826 | .8173 | .1199 | fails |
| .125 | training | F1z | .4798 | .6639 | .7196 | .0441 | passes |
| .125 | all ten | F1z | .6162 | .7430 | .7724 | .0962 | fails |
| .019 | training | F1 | .5980 | .7853 | .8079 | .0780 | fails |
| .019 | all ten | F1 | .7130 | .8279 | .8412 | .1930 | fails |
| .019 | training | F1z | .5647 | .7258 | .7486 | .0447 | passes |
| .019 | all ten | F1z | .6811 | .7807 | .7914 | .1611 | fails |

Result. Every start belief has a passing reading, so all six variants pass G1.

- Start belief .5: all ten tasks with F1.
- Start belief .125: the training tasks with F1.
- Start belief .019: the training tasks with F1z.

These are numbers of the repository code. The row for start belief .5 on all ten tasks is the row of exploration 9 (.532 / .715 / .754), which the first entry of the tries asked for before the freeze. The rows for .5 and .125 equal exploration 10.

Three remarks of the coding agent on the second look of 5 December, kept here for the record.

- With the rates of exploration 8, start belief .125 on the training tasks has a worst gap of .0197. That is right at the limit of .02 that the second look used.
- The second look said that two readings fit. That holds for a limit of .02. With the limit of .05 of this gate, start belief .019 passes too, with F1z on the training tasks.
- The first entry says that about 500 triples were looked at, and the second look says that only the column for all ten tasks had been scanned for fits. Both are true. All columns were printed, and only that one was searched for fits at first.

### 7 December 2026. Gate G2, high-noise cells.

Source: results/fixed_levels_R-coarse.csv, results/fixed_levels_R-medium.csv and results/fixed_levels_R-fine.csv, made by scripts/fixed_levels.py, and results/fixed_levels_flat.csv of gate G1. The gate was computed by scripts/table6.py (log logs/20261207T172228Z_table6.log), and all its tables are in results/table6.md. The three regimes were run at the same time.

| Regime | Log | Seconds |
|---|---|---|
| R-coarse | logs/20261207T171404Z_fixed_levels_r-coarse.log | 488.0 |
| R-medium | logs/20261207T171405Z_fixed_levels_r-medium.log | 488.4 |
| R-fine | logs/20261207T171405Z_fixed_levels_r-fine.log | 485.7 |

High-noise cells. Each variant is under the reading that G1 gave to it. Point 1 is the distance of at most .10 from the paper, point 2 is fine at 3.0 as the lowest of the three, and point 3 is each cell below the flat cell of the same level.

| Variant | Reading | coarse at 2.0 | medium at 2.0 | fine at 3.0 | Point 1 | Point 2 | Point 3 | G2 |
|---|---|---|---|---|---|---|---|---|
| Paper | | .343 | .370 | .185 | | | | |
| 0.5-aware | all ten, F1 | .1403 | .1786 | .0529 | fails | holds | holds | fails |
| 0.5-blind | all ten, F1 | .0349 | .0287 | .0275 | fails | holds | holds | fails |
| 0.125-aware | training, F1 | .1745 | .2445 | .0820 | fails | holds | holds | fails |
| 0.125-blind | training, F1 | .0418 | .0304 | .0270 | fails | holds | holds | fails |
| 0.019-aware | training, F1z | .2151 | .2842 | .0021 | fails | holds | holds | fails |
| 0.019-blind | training, F1z | .0486 | .0323 | .0271 | fails | holds | holds | fails |

Low-noise cells in the other regimes, next to the flat cells. The "noise-aware" and the "noise-blind" variant of a start belief give the same numbers here.

| Start belief | Reading | coarse, flat | coarse, R-coarse | medium, flat | medium, R-medium | fine, flat | fine, R-fine |
|---|---|---|---|---|---|---|---|
| .5 | all ten, F1 | .5319 | .5280 | .7147 | .7220 | .7541 | .7566 |
| .125 | training, F1 | .5003 | .5044 | .7097 | .7135 | .7693 | .7632 |
| .019 | training, F1z | .5647 | .5654 | .7258 | .7188 | .7486 | .7475 |

Best fixed level per regime, the same for all six variants: fine in flat, coarse in R-coarse, medium in R-medium, fine in R-fine.

Result. No variant passes G2.

### 7 December 2026. After gate G2. What the result shows and what is done.

Checked outside the repository. A second program, written without the code of the repository (environment, tracker and F1), was run for the same three regimes after the freeze commit 4c8d85f. All 64,800 task values of the three new csv files equal its values in every digit. The G2 table was computed again from the csv files and is the same.

What the result shows.

- Point 1 fails for every variant. Under its reading, every high-noise cell of every variant is below the paper. The record table of results/table6.md gives all four readings. There, 0.019-aware is above the paper at medium 2.0 on all ten tasks, with F1 and with F1z. Every other entry of that table is below the paper.
- With "noise-aware" the cells are between .09 and .20 below the paper. One cell of the nine is inside the limit of .10 (medium at 2.0 with start belief .019). The order of the three cells is as in the paper, with fine at 3.0 lowest and medium at 2.0 highest.
- With "noise-blind" every high-noise cell is between .03 and .05. medium at 2.0 is below coarse at 2.0, and in the paper it is above.
- Points 2 and 3 hold for every variant.
- The low-noise cells of the other three regimes are within .01 of the flat cells. A fixed-level cell does not depend on the regime of its run, as it should be.
- With "noise-aware", at coarse 2.0 and medium 2.0 the value of task 10 is more than twice the value of task 1. For 0.125-aware at medium 2.0, the mean over the steps goes from .16 in task 1 to .48 in task 10. So learning is slow there and not finished after ten tasks, and a mean over the steps shows that. At fine 3.0 the values stay low in all ten tasks. No task has a mean above .17 there.
- With "noise-blind", task 10 is below task 1 in every high-noise cell.

Where this comes from. The table gives the mean change of the log-odds of a candidate in one step in which its first pair is set and its second pair is visible. It follows from the counts in rates.py for the model "observation". With f and d the rates of the cell and u and v the two increments of the variant (A5.3), the mean change is f u + (1 - f) v for a candidate without an effect and d u + (1 - d) v for a direct effect. "noise-aware" takes u and v from the rates of the cell, "noise-blind" from the rates of noise 0.5 at the same level (A5.6).

| Cell | noise-aware, no effect | noise-aware, direct effect | noise-blind, no effect | noise-blind, direct effect |
|---|---|---|---|---|
| coarse at 2.0 | -.036 | +.042 | +.077 | +.305 |
| medium at 2.0 | -.042 | +.042 | +.274 | +.583 |
| fine at 3.0 | -.004 | +.004 | +.528 | +.609 |

- With "noise-aware" a step moves the log-odds the right way, but by little. At fine 3.0 it moves them by .004 on average.
- With "noise-blind" the log-odds of a candidate without an effect rises at every noisy level. The tracker comes to believe edges that are not there.

What it means.

- Our tracker loses more from noise than the tracker of the paper. The first entry of the tries said that a fit of three numbers can be chance and that the group 2 numbers are the check. The check holds for the order of the cells with "noise-aware" only. It fails for their size with every variant.
- This has a direction for the main comparison. In R-medium two of the three levels are noisy. With "noise-aware", a step at a noisy level helps our learner less than it helps the learner of the paper. With "noise-blind", such a step does harm. So a level rule that spends steps at coarse or fine loses more in our runs than in the paper, most of all with "noise-blind". The difference between two level rules can come out larger than it would with the tracker of the paper. The write-up says this next to the verdict.

Decision.

- No setting is changed.
- The round of corrections of rule 3 is not used now. No cause was found that can be corrected. A new tracker that is built after the group 2 numbers were seen would be a new tuning and not a correction.
- The round stays open until the first run that produces a group 3 number, as the "Gates" section says. It is used only for a concrete cause. That is an error in the code, or an answer of the authors on A1, A3, A4 or A5. For such an answer SPEC.md section 3 says that the entry is changed and both results are reported.
- All six variants go into the main comparison. No variant is named as having passed the gates.
- The "Gates" section reads the verdict from the variants that passed, and there are none. So the verdict rule, which is still to be written, has to say how the verdict is read from the six variants. It will also say that the fixed-level check failed in the high-noise cells.

Two notes on the records.

- The G1 entry names commit ffb7d7e as the source of results/fixed_levels_flat.csv. The log of that run names 261dbbe with uncommitted changes, because the code and its results went into one commit. In the same way the logs of the three runs of gate G2 name b451a6a with uncommitted changes, and their code and results are in 6b9f287. From the main comparison on, the code is committed first and a run is made from a clean commit.
- "No gate tests which fixed level is best in R-medium" holds for each gate alone. A variant that passed both gates would have medium as its best level there, because of the limits of the two gates. The coding agent pointed this out. No variant passed both.

### 7 December 2026. Level shares against Table 7, group 1 columns.

Source: results/level_rules_flat.csv, results/level_rules_R-coarse.csv and results/level_rules_R-fine.csv, made by scripts/level_rules.py from the clean commit 064b627. The three regimes were run at the same time.

| Regime | Log | Seconds |
|---|---|---|
| flat | logs/20261207T191722Z_level_rules_flat.log | 2129.7 |
| R-coarse | logs/20261207T191722Z_level_rules_r-coarse.log | 1979.7 |
| R-fine | logs/20261207T191722Z_level_rules_r-fine.log | 2100.4 |

The table gives the shares of coarse, medium and fine over all choices, as the range over the six tracker variants. Each variant has 300,000 choices in a regime (30 seeds, 10 tasks, 1,000 steps). The column for Table 7 gives its row RepEmp for the two RepEmp conditions and its row InfoGain for infogain+envemp. Table 7 has no row for random+envemp.

| Condition | Regime | Table 7 | coarse | medium | fine |
|---|---|---|---|---|---|
| repemp-width+envemp | flat | .02 / .02 / .97 | .030 to .037 | .030 to .038 | .924 to .939 |
| repemp-width+envemp | R-coarse | .02 / .08 / .91 | .017 to .021 | .017 to .020 | .959 to .966 |
| repemp-width+envemp | R-fine | .02 / .02 / .97 | .024 to .041 | .024 to .041 | .917 to .952 |
| repemp-half+envemp | flat | .02 / .02 / .97 | .031 to .038 | .030 to .037 | .925 to .940 |
| repemp-half+envemp | R-coarse | .02 / .08 / .91 | .017 to .020 | .016 to .019 | .961 to .967 |
| repemp-half+envemp | R-fine | .02 / .02 / .97 | .024 to .042 | .024 to .042 | .916 to .952 |
| infogain+envemp | flat | .34 / .33 / .33 | .334 to .334 | .333 to .334 | .333 to .333 |
| infogain+envemp | R-coarse | .34 / .33 / .33 | .333 to .333 | .333 to .333 | .334 to .334 |
| infogain+envemp | R-fine | .33 / .33 / .33 | .335 to .335 | .332 to .332 | .333 to .333 |
| random+envemp | flat | no row | .333 to .333 | .333 to .333 | .334 to .334 |
| random+envemp | R-coarse | no row | .332 to .333 | .333 to .334 | .334 to .334 |
| random+envemp | R-fine | no row | .332 to .333 | .333 to .333 | .334 to .334 |

### 10 December 2026. Results that depend on the platform.

Checked outside the repository. A second program, written without the code of the repository, made all 2,160 runs of the level rules in flat, R-coarse and R-fine on Linux. 2,129 runs equal the result files in every digit. 31 runs differ. All 31 are RepEmp conditions with start belief .5, in flat and R-fine. For these runs the code of the repository, run on Linux, gives the numbers of the second program and not those of the result files, which were made on Windows.

Cause. The EnvEmp scores of two pairs are often equal in exact arithmetic while their floats differ in the last bit, because the log-odds behind them were summed in another order. The old A7.4 chose the pair with the larger float. Which float is larger can depend on the last bit of exp, and that bit can differ between platforms. In some runs of the second program such near ties came up several hundred times in the 10,000 steps.

Test. In the 31 runs, a change of the last bit of exp at random changed every run. With the margin of the new A7.4 it changed none.

What is done.

- A7.4 treats every score within 1e-9 * max(1, |m|) of the highest score m as equal to it (SPEC.md A7.4, A7.6).
- The runs of the level rules in flat, R-coarse and R-fine are made again with it. Their entry replaces the entry "Level shares against Table 7, group 1 columns" of 7 December, which stays in this file.
- The fixed-level runs do not use the selection (A7.5). They stay as they are.

### 10 December 2026. Level shares against Table 7, group 1 columns, with the margin of A7.4.

Source: results/level_rules_flat.csv, results/level_rules_R-coarse.csv and results/level_rules_R-fine.csv, made by scripts/level_rules.py from the clean commit 8ed87f7. The four regimes were run at the same time. They started at 22:39 UTC on 9 December, which was 10 December in local time.

| Regime | Log | Seconds |
|---|---|---|
| flat | logs/20261209T223929Z_level_rules_flat.log | 2465.0 |
| R-coarse | logs/20261209T223929Z_level_rules_r-coarse.log | 2329.5 |
| R-fine | logs/20261209T223930Z_level_rules_r-fine.log | 2433.7 |

The table gives the shares of coarse, medium and fine over all choices, as the range over the six tracker variants. Each variant has 300,000 choices in a regime (30 seeds, 10 tasks, 1,000 steps). The column for Table 7 gives its row RepEmp for the two RepEmp conditions and its row InfoGain for infogain+envemp. Table 7 has no row for random+envemp.

| Condition | Regime | Table 7 | coarse | medium | fine |
|---|---|---|---|---|---|
| repemp-width+envemp | flat | .02 / .02 / .97 | .030 to .037 | .031 to .038 | .924 to .939 |
| repemp-width+envemp | R-coarse | .02 / .08 / .91 | .017 to .021 | .017 to .020 | .959 to .966 |
| repemp-width+envemp | R-fine | .02 / .02 / .97 | .025 to .041 | .024 to .041 | .918 to .951 |
| repemp-half+envemp | flat | .02 / .02 / .97 | .030 to .038 | .030 to .038 | .925 to .939 |
| repemp-half+envemp | R-coarse | .02 / .08 / .91 | .017 to .020 | .016 to .020 | .961 to .967 |
| repemp-half+envemp | R-fine | .02 / .02 / .97 | .024 to .042 | .024 to .043 | .916 to .951 |
| infogain+envemp | flat | .34 / .33 / .33 | .333 to .334 | .333 to .333 | .333 to .333 |
| infogain+envemp | R-coarse | .34 / .33 / .33 | .333 to .334 | .333 to .333 | .334 to .334 |
| infogain+envemp | R-fine | .33 / .33 / .33 | .335 to .335 | .332 to .332 | .333 to .333 |
| random+envemp | flat | no row | .333 to .333 | .333 to .333 | .334 to .334 |
| random+envemp | R-coarse | no row | .332 to .333 | .333 to .334 | .334 to .334 |
| random+envemp | R-fine | no row | .332 to .333 | .333 to .333 | .334 to .334 |

### 10 December 2026. Main comparison in R-medium.

Source: results/level_rules_R-medium.csv, made by scripts/level_rules.py from the clean commit 8ed87f7 (log logs/20261209T223929Z_level_rules_r-medium.log, 2360.0 seconds, run at the same time as the other three regimes, from 22:39 UTC on 9 December). results/verdict.md, made from it and from results/fixed_levels_<regime>.csv of the four regimes by scripts/verdict.py (log logs/20261209T232140Z_verdict.log). The tables below are those of results/verdict.md.

Verdict: inconclusive.

Main analysis.

| condition           | variant     | F1, held-out | SEM    | share of medium |
|---|---|---|---|---|
| repemp-width+envemp | 0.5-aware   | 0.0548       | 0.0030 | 0.0164          |
| repemp-width+envemp | 0.5-blind   | 0.0292       | 0.0012 | 0.0166          |
| repemp-width+envemp | 0.125-aware | 0.1168       | 0.0129 | 0.0179          |
| repemp-width+envemp | 0.125-blind | 0.0317       | 0.0015 | 0.0164          |
| repemp-width+envemp | 0.019-aware | 0.1374       | 0.0126 | 0.0201          |
| repemp-width+envemp | 0.019-blind | 0.0360       | 0.0020 | 0.0168          |
| repemp-half+envemp  | 0.5-aware   | 0.3786       | 0.0130 | 0.9586          |
| repemp-half+envemp  | 0.5-blind   | 0.0295       | 0.0013 | 0.0166          |
| repemp-half+envemp  | 0.125-aware | 0.4259       | 0.0152 | 0.9539          |
| repemp-half+envemp  | 0.125-blind | 0.0316       | 0.0014 | 0.0167          |
| repemp-half+envemp  | 0.019-aware | 0.5047       | 0.0195 | 0.9410          |
| repemp-half+envemp  | 0.019-blind | 0.0368       | 0.0020 | 0.0169          |
| infogain+envemp     | 0.5-aware   | 0.2724       | 0.0109 | 0.3322          |
| infogain+envemp     | 0.5-blind   | 0.0464       | 0.0022 | 0.3324          |
| infogain+envemp     | 0.125-aware | 0.3531       | 0.0154 | 0.3323          |
| infogain+envemp     | 0.125-blind | 0.0632       | 0.0033 | 0.3323          |
| infogain+envemp     | 0.019-aware | 0.3965       | 0.0211 | 0.3325          |
| infogain+envemp     | 0.019-blind | 0.0867       | 0.0053 | 0.3323          |
| random+envemp       | 0.5-aware   | 0.2802       | 0.0114 | 0.3340          |
| random+envemp       | 0.5-blind   | 0.0451       | 0.0020 | 0.3343          |
| random+envemp       | 0.125-aware | 0.3451       | 0.0146 | 0.3341          |
| random+envemp       | 0.125-blind | 0.0604       | 0.0032 | 0.3342          |
| random+envemp       | 0.019-aware | 0.3771       | 0.0210 | 0.3341          |
| random+envemp       | 0.019-blind | 0.0882       | 0.0055 | 0.3342          |

Criteria.

| reading | variant     | F1 RepEmp | F1 InfoGain | d       | 2 x combined SEM | (a) | share of medium | (b) | (c) | claim holds |
|---|---|---|---|---|---|---|---|---|---|---|
| width   | 0.5-aware   | 0.0548    | 0.2724      | -0.2176 | 0.0225           | no  | 0.0164          | no  | no  | no          |
| width   | 0.5-blind   | 0.0292    | 0.0464      | -0.0172 | 0.0050           | no  | 0.0166          | no  | no  | no          |
| width   | 0.125-aware | 0.1168    | 0.3531      | -0.2363 | 0.0402           | no  | 0.0179          | no  | no  | no          |
| width   | 0.125-blind | 0.0317    | 0.0632      | -0.0315 | 0.0071           | no  | 0.0164          | no  | no  | no          |
| width   | 0.019-aware | 0.1374    | 0.3965      | -0.2590 | 0.0492           | no  | 0.0201          | no  | no  | no          |
| width   | 0.019-blind | 0.0360    | 0.0867      | -0.0508 | 0.0114           | no  | 0.0168          | no  | no  | no          |
| half    | 0.5-aware   | 0.3786    | 0.2724      | 0.1062  | 0.0339           | no  | 0.9586          | yes | no  | no          |
| half    | 0.5-blind   | 0.0295    | 0.0464      | -0.0169 | 0.0051           | no  | 0.0166          | no  | no  | no          |
| half    | 0.125-aware | 0.4259    | 0.3531      | 0.0728  | 0.0432           | no  | 0.9539          | yes | no  | no          |
| half    | 0.125-blind | 0.0316    | 0.0632      | -0.0316 | 0.0071           | no  | 0.0167          | no  | no  | no          |
| half    | 0.019-aware | 0.5047    | 0.3965      | 0.1082  | 0.0575           | no  | 0.9410          | yes | no  | no          |
| half    | 0.019-blind | 0.0368    | 0.0867      | -0.0499 | 0.0114           | no  | 0.0169          | no  | no  | no          |

Combinations for which the claim holds, by reading and noise knowledge.

| reading | noise-aware | noise-blind |
|---|---|---|
| width   | 0 of 3      | 0 of 3      |
| half    | 0 of 3      | 0 of 3      |

(a) with the last step as task value, and with F1z.

| reading | variant     | d, last step | 2 x combined SEM | (a) | d, F1z  | 2 x combined SEM | (a) |
|---|---|---|---|---|---|---|---|
| width   | 0.5-aware   | -0.2220      | 0.0242           | no  | -0.2103 | 0.0233           | no  |
| width   | 0.5-blind   | -0.0169      | 0.0049           | no  | -0.0172 | 0.0050           | no  |
| width   | 0.125-aware | -0.2467      | 0.0430           | no  | -0.2330 | 0.0408           | no  |
| width   | 0.125-blind | -0.0302      | 0.0067           | no  | -0.0315 | 0.0071           | no  |
| width   | 0.019-aware | -0.2834      | 0.0534           | no  | -0.2435 | 0.0503           | no  |
| width   | 0.019-blind | -0.0550      | 0.0112           | no  | -0.0508 | 0.0114           | no  |
| half    | 0.5-aware   | 0.1340       | 0.0398           | no  | 0.1008  | 0.0358           | no  |
| half    | 0.5-blind   | -0.0170      | 0.0049           | no  | -0.0169 | 0.0051           | no  |
| half    | 0.125-aware | 0.0912       | 0.0484           | no  | 0.0633  | 0.0446           | no  |
| half    | 0.125-blind | -0.0298      | 0.0067           | no  | -0.0316 | 0.0071           | no  |
| half    | 0.019-aware | 0.1103       | 0.0630           | no  | 0.1060  | 0.0597           | no  |
| half    | 0.019-blind | -0.0544      | 0.0112           | no  | -0.0499 | 0.0114           | no  |

RepEmp against random.

| reading | variant     | F1 RepEmp | F1 random | gap     | gap in combined SEMs |
|---|---|---|---|---|---|
| width   | 0.5-aware   | 0.0548    | 0.2802    | -0.2254 | -19.17               |
| width   | 0.5-blind   | 0.0292    | 0.0451    | -0.0159 | -6.69                |
| width   | 0.125-aware | 0.1168    | 0.3451    | -0.2284 | -11.73               |
| width   | 0.125-blind | 0.0317    | 0.0604    | -0.0287 | -8.17                |
| width   | 0.019-aware | 0.1374    | 0.3771    | -0.2396 | -9.79                |
| width   | 0.019-blind | 0.0360    | 0.0882    | -0.0522 | -8.95                |
| half    | 0.5-aware   | 0.3786    | 0.2802    | 0.0984  | 5.69                 |
| half    | 0.5-blind   | 0.0295    | 0.0451    | -0.0156 | -6.50                |
| half    | 0.125-aware | 0.4259    | 0.3451    | 0.0808  | 3.84                 |
| half    | 0.125-blind | 0.0316    | 0.0604    | -0.0288 | -8.30                |
| half    | 0.019-aware | 0.5047    | 0.3771    | 0.1276  | 4.45                 |
| half    | 0.019-blind | 0.0368    | 0.0882    | -0.0514 | -8.81                |

InfoGain against random.

| variant     | F1 InfoGain | F1 random | gap     | gap in combined SEMs |
|---|---|---|---|---|
| 0.5-aware   | 0.2724      | 0.2802    | -0.0078 | -0.50                |
| 0.5-blind   | 0.0464      | 0.0451    | 0.0013  | 0.45                 |
| 0.125-aware | 0.3531      | 0.3451    | 0.0080  | 0.38                 |
| 0.125-blind | 0.0632      | 0.0604    | 0.0028  | 0.61                 |
| 0.019-aware | 0.3965      | 0.3771    | 0.0194  | 0.65                 |
| 0.019-blind | 0.0867      | 0.0882    | -0.0015 | -0.19                |

Paired test per seed, RepEmp against InfoGain.

| reading | variant     | mean of the differences | SEM    | t      |
|---|---|---|---|---|
| width   | 0.5-aware   | -0.2176                 | 0.0107 | -20.29 |
| width   | 0.5-blind   | -0.0172                 | 0.0016 | -10.87 |
| width   | 0.125-aware | -0.2363                 | 0.0244 | -9.69  |
| width   | 0.125-blind | -0.0315                 | 0.0036 | -8.65  |
| width   | 0.019-aware | -0.2590                 | 0.0331 | -7.82  |
| width   | 0.019-blind | -0.0508                 | 0.0070 | -7.20  |
| half    | 0.5-aware   | 0.1062                  | 0.0119 | 8.91   |
| half    | 0.5-blind   | -0.0169                 | 0.0015 | -11.18 |
| half    | 0.125-aware | 0.0728                  | 0.0196 | 3.71   |
| half    | 0.125-blind | -0.0316                 | 0.0036 | -8.88  |
| half    | 0.019-aware | 0.1082                  | 0.0303 | 3.57   |
| half    | 0.019-blind | -0.0499                 | 0.0063 | -7.88  |

Held-out tasks, with the SEM over the 30 per-seed means.

| condition           | variant     | F1, held-out | SEM over 150 | SEM over 30 seed means |
|---|---|---|---|---|
| repemp-width+envemp | 0.5-aware   | 0.0548       | 0.0030       | 0.0045                 |
| repemp-width+envemp | 0.5-blind   | 0.0292       | 0.0012       | 0.0015                 |
| repemp-width+envemp | 0.125-aware | 0.1168       | 0.0129       | 0.0181                 |
| repemp-width+envemp | 0.125-blind | 0.0317       | 0.0015       | 0.0018                 |
| repemp-width+envemp | 0.019-aware | 0.1374       | 0.0126       | 0.0176                 |
| repemp-width+envemp | 0.019-blind | 0.0360       | 0.0020       | 0.0021                 |
| repemp-half+envemp  | 0.5-aware   | 0.3786       | 0.0130       | 0.0140                 |
| repemp-half+envemp  | 0.5-blind   | 0.0295       | 0.0013       | 0.0016                 |
| repemp-half+envemp  | 0.125-aware | 0.4259       | 0.0152       | 0.0167                 |
| repemp-half+envemp  | 0.125-blind | 0.0316       | 0.0014       | 0.0018                 |
| repemp-half+envemp  | 0.019-aware | 0.5047       | 0.0195       | 0.0214                 |
| repemp-half+envemp  | 0.019-blind | 0.0368       | 0.0020       | 0.0026                 |
| infogain+envemp     | 0.5-aware   | 0.2724       | 0.0109       | 0.0124                 |
| infogain+envemp     | 0.5-blind   | 0.0464       | 0.0022       | 0.0029                 |
| infogain+envemp     | 0.125-aware | 0.3531       | 0.0154       | 0.0182                 |
| infogain+envemp     | 0.125-blind | 0.0632       | 0.0033       | 0.0046                 |
| infogain+envemp     | 0.019-aware | 0.3965       | 0.0211       | 0.0277                 |
| infogain+envemp     | 0.019-blind | 0.0867       | 0.0053       | 0.0078                 |
| random+envemp       | 0.5-aware   | 0.2802       | 0.0114       | 0.0133                 |
| random+envemp       | 0.5-blind   | 0.0451       | 0.0020       | 0.0024                 |
| random+envemp       | 0.125-aware | 0.3451       | 0.0146       | 0.0190                 |
| random+envemp       | 0.125-blind | 0.0604       | 0.0032       | 0.0044                 |
| random+envemp       | 0.019-aware | 0.3771       | 0.0210       | 0.0279                 |
| random+envemp       | 0.019-blind | 0.0882       | 0.0055       | 0.0073                 |

Training tasks, with the SEM over the 30 per-seed means.

| condition           | variant     | F1, training | SEM over 150 | SEM over 30 seed means |
|---|---|---|---|---|
| repemp-width+envemp | 0.5-aware   | 0.0477       | 0.0028       | 0.0036                 |
| repemp-width+envemp | 0.5-blind   | 0.0283       | 0.0016       | 0.0021                 |
| repemp-width+envemp | 0.125-aware | 0.0937       | 0.0116       | 0.0159                 |
| repemp-width+envemp | 0.125-blind | 0.0316       | 0.0023       | 0.0031                 |
| repemp-width+envemp | 0.019-aware | 0.1059       | 0.0132       | 0.0186                 |
| repemp-width+envemp | 0.019-blind | 0.0339       | 0.0038       | 0.0046                 |
| repemp-half+envemp  | 0.5-aware   | 0.2625       | 0.0101       | 0.0105                 |
| repemp-half+envemp  | 0.5-blind   | 0.0273       | 0.0015       | 0.0020                 |
| repemp-half+envemp  | 0.125-aware | 0.3255       | 0.0146       | 0.0147                 |
| repemp-half+envemp  | 0.125-blind | 0.0277       | 0.0018       | 0.0026                 |
| repemp-half+envemp  | 0.019-aware | 0.3274       | 0.0204       | 0.0229                 |
| repemp-half+envemp  | 0.019-blind | 0.0282       | 0.0030       | 0.0040                 |
| infogain+envemp     | 0.5-aware   | 0.1864       | 0.0083       | 0.0096                 |
| infogain+envemp     | 0.5-blind   | 0.0441       | 0.0023       | 0.0033                 |
| infogain+envemp     | 0.125-aware | 0.2748       | 0.0145       | 0.0158                 |
| infogain+envemp     | 0.125-blind | 0.0601       | 0.0038       | 0.0054                 |
| infogain+envemp     | 0.019-aware | 0.2410       | 0.0192       | 0.0263                 |
| infogain+envemp     | 0.019-blind | 0.0647       | 0.0062       | 0.0078                 |
| random+envemp       | 0.5-aware   | 0.1858       | 0.0095       | 0.0109                 |
| random+envemp       | 0.5-blind   | 0.0434       | 0.0025       | 0.0033                 |
| random+envemp       | 0.125-aware | 0.2499       | 0.0151       | 0.0182                 |
| random+envemp       | 0.125-blind | 0.0618       | 0.0046       | 0.0058                 |
| random+envemp       | 0.019-aware | 0.2295       | 0.0185       | 0.0214                 |
| random+envemp       | 0.019-blind | 0.0767       | 0.0073       | 0.0103                 |

Numbers of the paper.

| reading | variant     | F1 RepEmp (0.703)      | F1 InfoGain (0.425)    | F1 random (0.376)      | gap (0.278)              | share of medium (0.63) |
|---|---|---|---|---|---|---|
| width   | 0.5-aware   | 0.0548 (-92.2%, named) | 0.2724 (-35.9%, named) | 0.2802 (-25.5%, named) | -0.2176 (-178.3%, named) | 0.0164 (-97.4%, named) |
| width   | 0.5-blind   | 0.0292 (-95.8%, named) | 0.0464 (-89.1%, named) | 0.0451 (-88.0%, named) | -0.0172 (-106.2%, named) | 0.0166 (-97.4%, named) |
| width   | 0.125-aware | 0.1168 (-83.4%, named) | 0.3531 (-16.9%, named) | 0.3451 (-8.2%)         | -0.2363 (-185.0%, named) | 0.0179 (-97.2%, named) |
| width   | 0.125-blind | 0.0317 (-95.5%, named) | 0.0632 (-85.1%, named) | 0.0604 (-83.9%, named) | -0.0315 (-111.3%, named) | 0.0164 (-97.4%, named) |
| width   | 0.019-aware | 0.1374 (-80.5%, named) | 0.3965 (-6.7%)         | 0.3771 (+0.3%)         | -0.2590 (-193.2%, named) | 0.0201 (-96.8%, named) |
| width   | 0.019-blind | 0.0360 (-94.9%, named) | 0.0867 (-79.6%, named) | 0.0882 (-76.5%, named) | -0.0508 (-118.3%, named) | 0.0168 (-97.3%, named) |
| half    | 0.5-aware   | 0.3786 (-46.2%, named) | 0.2724 (-35.9%, named) | 0.2802 (-25.5%, named) | 0.1062 (-61.8%, named)   | 0.9586 (+52.2%, named) |
| half    | 0.5-blind   | 0.0295 (-95.8%, named) | 0.0464 (-89.1%, named) | 0.0451 (-88.0%, named) | -0.0169 (-106.1%, named) | 0.0166 (-97.4%, named) |
| half    | 0.125-aware | 0.4259 (-39.4%, named) | 0.3531 (-16.9%, named) | 0.3451 (-8.2%)         | 0.0728 (-73.8%, named)   | 0.9539 (+51.4%, named) |
| half    | 0.125-blind | 0.0316 (-95.5%, named) | 0.0632 (-85.1%, named) | 0.0604 (-83.9%, named) | -0.0316 (-111.4%, named) | 0.0167 (-97.4%, named) |
| half    | 0.019-aware | 0.5047 (-28.2%, named) | 0.3965 (-6.7%)         | 0.3771 (+0.3%)         | 0.1082 (-61.1%, named)   | 0.9410 (+49.4%, named) |
| half    | 0.019-blind | 0.0368 (-94.8%, named) | 0.0867 (-79.6%, named) | 0.0882 (-76.5%, named) | -0.0499 (-118.0%, named) | 0.0169 (-97.3%, named) |

### 12 December 2026. Justification of the verdict.

Checked outside the repository. A second program, written without the code of the repository, made all 2,880 runs of the level rules in the four regimes on Linux, with the margin of A7.4. It was started for R-medium after the freeze commit 21fca62 existed. All 201,600 values of the four result files (four task values and three level counts per run and task) equal its values in every digit. The result files were made on Windows. So the runs no longer depend on the platform. The criteria table of results/verdict.md was computed again from results/level_rules_R-medium.csv and is the same.

Verdict: inconclusive, by the rule of 10 December.

- verified is not open. No variant passed gate G2.
- falsified is not given. (a) or (b) fails in all 12 combinations, but there is no answer of the authors that confirms A5 and A6 as their method.

What the runs show. The 12 combinations fall into three groups.

| Reading (A6.5) | Noise knowledge (A5.6) | Level that RepEmp chooses mostly | F1 of RepEmp minus F1 of InfoGain, held-out | (a) | (b) |
|---|---|---|---|---|---|
| half | noise-aware | medium, .941 to .959 of its choices | +.073 to +.108 | no | yes |
| width | noise-aware | fine, .960 to .967 | -.259 to -.218 | no | no |
| half and width | noise-blind | fine, .966 to .967 | -.051 to -.017 | no | no |

- "half" with a noise-aware learner. The direction of the claim is there. RepEmp chooses medium mostly and is above InfoGain in all three variants, by 3.4 to 6.3 combined SEMs. The t of the paired test per seed is 3.6 to 8.9. The size of the claim is not there. The gap is .073 to .108. The paper has .278, and the floor of criterion (a) is .139.
- "width" with a noise-aware learner. The RepEmp score has fine on top (7.043 against 6.000 for medium, section "Verdict rule"). Fine has the noise 3.0 in R-medium. RepEmp ends far below InfoGain.
- A noise-blind learner. It takes the noise as 0.5 at every level, so the RepEmp score has fine on top with both readings. Its tracker also takes noise for effects (entry "After gate G2"). No level rule comes above .09.

So the result is decided by two things that the paper does not state.

- How far from its target an outcome may be to count as "within the goal's bin width" (P16, A6.5).
- Whether the learner knows the noise of the level that it uses (A5.6, A6.7).

The preferred levels were written down before the run (section "Verdict rule", first table). The runs agree with them in all 12 combinations.

The criterion of the claim card. In CLAUDE.md the claim counts as falsified if RepEmp does not beat InfoGain by clearly more than the combined SEM (a gap well below the reported .278), or if RepEmp does not mostly choose medium. In the three combinations of "half" with a noise-aware learner, RepEmp beats InfoGain by more than three combined SEMs and mostly chooses medium, and the gap is well below .278. Our rule fixed "well below" as the floor of .139 before the run. In the other nine combinations RepEmp does not beat InfoGain and does not choose medium.

Why our numbers are not those of the paper.

- The tracker. Gate G2 failed for every variant. Our learner gains less from a step at a noisy level than the learner of the paper (entry "After gate G2"). A rule that keeps away from the noisy levels gains more from this in our runs than in the paper. Our gap is still smaller than the gap of the paper.
- EnvEmp. In our runs the pair rule of A13 lowers F1. The table gives held-out F1 for the noise-aware variants. The runs with uniform random pairs are the fixed-level runs (results/fixed_levels_R-medium.csv and results/fixed_levels_flat.csv).

| Variant | R-medium, fixed medium, uniform random pairs | R-medium, RepEmp "half" with EnvEmp | flat, fixed fine, uniform random pairs | flat, RepEmp "width" with EnvEmp |
|---|---|---|---|---|
| 0.5-aware | .833 | .379 | .839 | .516 |
| 0.125-aware | .863 | .426 | .865 | .641 |
| 0.019-aware | .880 | .505 | .874 | .725 |

  RepEmp "half" chooses medium in .941 to .959 of its steps in R-medium, and RepEmp "width" chooses fine in .924 to .939 of its steps in flat. So most of the difference in each pair of columns comes from the pair rule. In Table 2 of the paper it is the other way round. RepEmp with EnvEmp has .703 there and RepEmp with random interventions has .507. So A13 does not do what the EnvEmp of the paper does. All level rules of the main comparison use A13, so it lowers every row.
- The share of medium. Ours is .941 to .959 for "half" with a noise-aware learner, and the paper has .63. Our RepEmp score does not depend on the beliefs while n is 1 or more (A6.9). The score of the paper seems to depend on them.
- InfoGain against random. They choose levels with the same distribution (A14.4). Their gap is between -.008 and +.019, at most 0.65 combined SEMs. In the paper InfoGain is .049 above random.

Deviations above 15% (section "Verdict rule", numbers of the paper). They are in the last table of results/verdict.md. For "half" with a noise-aware learner: F1 of RepEmp is 28% to 46% below the paper, the gap is 61% to 74% below, and the share of medium is 49% to 52% above. For the noise-aware variants with the start beliefs .5, .125 and .019, F1 of InfoGain is 36%, 17% and 7% below the paper, and F1 of random is 26% below, 8% below and 0.3% above. For the noise-blind variants both are 77% to 89% below.

What an answer of the authors could settle.

1. How the noise of a level enters the reliability of a goal, and how "within the goal's bin width" is meant (A6.5).
2. Whether the learner knows the noise of each level (A5.6).
3. The update rule of the tracker (A5).
4. The EnvEmp score and how a score becomes a choice (A13, A7).

The round of corrections of rule 3 was not used. It ended with the first run in R-medium.

### 12 December 2026. Outside checks and a source that were not recorded before.

The write-up (README.md) states the points below. This entry records them. No setting and no result changes.

Checks made outside the repository, with the second program that is written without the code of the repository, on Linux.

- Fixed-level runs in flat. All 21,600 values of results/fixed_levels_flat.csv equal the values of the second program in every digit. This was checked on 7 December, before the entry of gate G1 was written, and again on 12 December against the committed file. With the 64,800 values of the other three regimes (entry "After gate G2"), all 86,400 values of the four fixed-level files are checked between Windows and Linux.
- Level rules. All 201,600 values of the four files (entry "Justification of the verdict"). Together with the fixed-level files that is 288,000 values.
- World files. On 12 December the second program built the worlds of the seeds 0 to 29. They equal worlds/seed_00.json to worlds/seed_29.json as parsed JSON.
- Tests. The test suite of commit d7022fb was run on Linux with Python 3.13.18 and numpy 2.5.3. 1,597 tests passed and 2 failed, both in tests/test_reproduce.py. test_at_most_n_at_a_time compared the order in which stand-in children that start together write their records. test_run_info asked for a wall time above 0, and the stand-in children were so fast that it rounded to 0.0. Both are tests of timing and not of results. They were made robust in the commit before this entry.

A source. The public reviews of the paper on OpenReview (forum id m9oKQZGDlw) were read on the planning side before 4 December 2026, since the first mail to the authors asks about them, and again on 12 December 2026 after the main run. In their reply to reviewer 3FLh the authors write that the RepEmp rule of the submitted paper is a closed-form specialization that uses an estimate of the signal bandwidth of the task, which corresponds to medium resolution, and that a data-driven estimator was added for the reply. The paper gives neither rule. No entry of SPEC.md points to the reviews. Our RepEmp score (A6) has no term for the bandwidth of the task, since CLAUDE.md rule 2 allows no built-in preference for medium. This can be one more reason why our gap and our medium share differ from the paper. The reviews are not a reproduction by other people (CLAUDE.md rule 12).

The authors. One of the first authors was asked by e-mail on 4 December 2026 about the open parts of Experiment 2, and was sent our results on 12 December 2026. There is no answer so far.

### 12 December 2026. Two fixes after the submission.

No result, no code of the study and no number changes.

- Trace file. The viewer of the Hub could not read the published trace (dataset umutyananer/repro-wu-2609-02322-trace), because 7 raw line-separator characters (U+2028) stood inside JSON strings, on 6 of the 7,625 lines. The file was replaced. The published trace file is the output of scripts/scrub_trace.py with these characters written as JSON escapes. Every line parses to the same JSON value as before. The sha256 was c28b5a0e654949d85054d28da48d1eb07d39cda8fe24caf91c2b2e0a00eff481 and is now 2952d16ea014de4895065c37b7ccfe94c87d2e7b74e3e96ba24a56d7b46ea632.
- Page of the Space (index.html). The arXiv link now opens in a new tab, because the Hub shows the page in a frame and arXiv does not allow that. A new section "Datasets" links the trace dataset and the results dataset.

These fixes are not in the published trace, which ends before them.
