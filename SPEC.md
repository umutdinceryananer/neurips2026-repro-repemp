# SPEC

This file holds what the paper states and what we assume. It is written from the paper by the human side of the project. Code must point to an entry of this file (CLAUDE.md rule 1).

- A paper fact has a number P1, P2, ... and a page. Paper facts are given in our own words. The paper itself decides when the two differ.
- An assumption has a number A1, A2, ... and a status. Status "fixed" means code may rely on it. Status "open" means it is not decided, so no code is written for it yet.
- Every change to this file is its own commit.

Sources. arXiv 2609.02322 version 1 and the NeurIPS 2026 final version. The two versions are identical in every section used here (compared on 4 December 2026). Page numbers are PDF pages.

Words used here. A variable is one of the 10 flasks. A property is one of the three roles of a variable. A pair is one variable with one property, for example V3.strong. A level is a granularity (coarse, medium or fine). A regime is a set of three noise values. A split is either the training tasks or the held-out tasks.

## 1. Paper facts

### 1.1 World

- P1. The world is a linear structural equation model (SEM) over latent variables. Experiment 2 draws one SEM per seed, with 10 variables and edge probability .25. There are 30 seeds. (pages 5, 6, 17, 18, 19)
- P2. A variable has a fundamental value x, a scalar from the set {1, 2, ..., 16}. It also has three property roles, named strong, weak and noise. Causal mechanisms exist only for strong and weak. The noise role only distracts. In Experiment 2 the roles are the same for every seed. (page 17)
- P3. Edges connect pairs. In the hand-made graph of Experiment 1 every edge starts at a strong property and ends at a strong or weak property of another variable. Six of the nine edges end at strong and three end at weak. The weights are .50 to .85 in size and one of the nine is negative. The paper has no such table for Experiment 2. (page 18, Table 4)
- P4. Mechanism. x_child = e_child + w * x_parent + eps. Every edge is linear, and the paper calls eps additive effect noise. eps is normal with mean 0 and standard deviation sigma. The exogenous term e_child is not drawn. It is computed backwards from the initial state of the task, which makes what is observed before any intervention agree with the SEM. For Experiment 2 the paper names the same mechanism again, with Gaussian noise. (pages 18, 19)

### 1.2 Observation

- P5. There are three levels. fine(x) = ceil(x / 2), with values 1..8. medium(x) = ceil(x / 4), with values 1..4. coarse(x) = Low if x <= 8, otherwise High. (page 17)
- P6. The chosen level affects the report of an effect and nothing else. Inside the SEM, effects always spread in fundamental values. (page 18)
- P7. Observation noise has one standard deviation per level, written in the order (coarse, medium, fine). flat is (0.5, 0.5, 0.5). R-coarse is (0.5, 2.0, 3.0). R-medium is (2.0, 0.5, 3.0). R-fine is (2.0, 2.0, 0.5). R-medium is the default regime of the main comparison. (page 21)

### 1.3 Step, task and budget

- P8. A step has two choices. The learner first picks a level. Given that level, it picks one visible pair to intervene on. The pair gets a new fundamental value. From there the change travels through the mechanisms to all pairs downstream. What the learner then sees is each affected variable, reported at the chosen level. (page 18)
- P9. The way the new value is picked is different in Experiment 1 and Experiment 2. In Experiment 1 a participant can only step to the neighbouring bin, above or below, at the chosen level. The fundamental value then becomes the middle of the new bin. The paper does not say what Experiment 2 does. (page 18)
- P10. Each seed has 5 training tasks followed by 5 held-out tasks. Each task shows a window of 4 to 7 variables. The visible edges are the edges among the visible variables. Each task keeps about half of the variables of the task before it. (pages 6, 7, 19)
- P11. Each task allows 1,000 interventions, as 10 episodes of 100 steps. Beliefs are carried from one task to the next. (pages 7, 21)
- P12. Page 19 says that the full per-task generation parameters are in Appendix E. Appendix E does not list them and points back to Appendix C.3. (pages 19, 21)

### 1.4 Learner

- P13. The task model is a belief graph. Its nodes are the visible pairs. Its edges are directed and carry a confidence. In Experiment 2 it is kept as a Bayesian posterior. (page 18)
- P14. One Bayesian belief tracker serves all conditions. The learned edges are those whose posterior is above .5. The paper gives no update rule for the tracker. (page 21)
- P15. A condition pairs one level rule with one intervention rule. The rules are RepEmp, EnvEmp, InfoGain and uniform random. Factored means RepEmp for the level and EnvEmp for the intervention. All conditions use the same task order. The paper names these rules for Experiment 2 but does not define them there. (pages 7, 21)
- P16. Level rules. The paper defines them in Appendix D.3. That appendix belongs to Experiment 1, where the rules score the choices of human participants. Appendix C.1 points to D.3 for both decisions. (pages 18, 20, 21)
  - RepEmp(l) = I(U; Gamma_G(l) | M_t). This is the mutual information between a candidate intervention U and the goal outcomes at level l, given the current belief graph M_t. The goals are a fixed set of probe goals. In the words of the paper, a candidate intervention achieves a goal "when its predicted outcome under Mt lands within the goal's bin width". The paper does not say how far from the target such an outcome may be. A6.5 gives two readings. Goals that level l cannot express are left out.
  - EnvEmp(l) = log2 of the sum, over interventions u, of B(l) to the power |reach(u; M_t)|. The paper says only that B(l) is one of 2, 4 and 8. We read it as the number of bins of the level, so 2 for coarse, 4 for medium and 8 for fine.
  - InfoGain(l) is a product of two things. One is the chance that unresolved structure is detected at level l. The other is the posterior entropy that this structure still has.
- P17. Intervention rules, also from Appendix D.3. (page 21)
  - EnvEmp. The score of a pair is how far its effects are expected to reach downstream. Reach along edges that have not been tested yet is included, weighted by the prior of those edges.
  - RepEmp. The score is how many more goals are expected to become plannable once the intervention has been tested.
  - InfoGain. The score is the summed entropy of the outgoing edges that are still unknown.
- P18. A goal asks for one property to be brought to a target value. The paper does not list the probe goals of Experiment 2. (pages 5, 20)
- P19. For the belief graphs of the human experiment the paper states an update with three settings. The detection threshold is 0. An edge needs one confirmation. Every visible effect is put down to the variable that was intervened on. This is stated for Experiment 1 only. (page 20)
- P20. Goal signature. Gamma_e(M) is a vector with one entry per goal. The entry of a goal is 1 if a plan made with model M reaches the goal when it is run in environment e, and 0 if not. Coverage F_e(M) is the number of goals reached. (pages 3, 15)
- P21. Experiments 1 and 2 have a finite list of candidates and of goal outcomes. The paper says the score is exact there, not approximated. The cost term of the open-vocabulary score is switched off in these experiments. (pages 4, 7)

### 1.5 Measurement

- P22. At each logged step the belief graph is compared with the true graph by F1 and by normalized SHD. Before the comparison, the true edges are passed through the discretization of the condition. The learned graph is not lifted to a finer detail than it supports. The paper does not say whether a table reports the last logged step or a mean over the logged steps. (page 21)
- P23. Every condition runs on every seed and every task. This gives 150 paired seed-task instances per split (30 seeds times 5 tasks). Differences are tested with paired t-tests at a Bonferroni-corrected alpha of .05 / 9. The uniform random condition serves as the floor. (page 21)
- P24. Regime check. An edge is identifiable when an intervention on it gives the learner a distribution of observations that differs from the one it would get without the edge. The paper adds the words "at the available per-intervention budget" and does not define that budget. The fixed-level agents of this check choose interventions uniformly at random. (page 21)
- P25. Table 6 gives one F1 number for each level in each regime. The paper does not say which tasks this number uses, the training tasks, the held-out tasks or all of them. (pages 21, 22)

## 2. Paper numbers

Table 2 and the R-medium column of Table 7 are the claim itself. They are never used to choose a setting (CLAUDE.md rule 2). No other number of this section may be used for tuning until NOTES.md says so.

Table 2, page 7. Held-out F1, mean (SEM). The caption of Table 2 names no regime. We read it as R-medium, because page 21 calls R-medium the default regime of the main comparison and because the first row of Table 2 is also in Table 1, whose caption says that medium is optimal.

| Level rule | Intervention rule | Held-out F1 |
|---|---|---|
| RepEmp | EnvEmp | .703 (.021) |
| InfoGain | EnvEmp | .425 (.014) |
| Random | EnvEmp | .376 (.015) |
| RepEmp | InfoGain | .596 (.020) |
| RepEmp | Random | .507 (.021) |

Table 1, page 7. F1, mean (SEM). We read each named row other than Factored as one rule used for both decisions. The paper does not say this in so many words.

| Condition | Training | Held-out |
|---|---|---|
| Factored | .720 (.021) | .703 (.021) |
| RepEmp | .607 (.022) | .592 (.020) |
| InfoGain | .304 (.013) | .383 (.016) |
| Random | .307 (.014) | .365 (.013) |
| EnvEmp | .195 (.015) | .120 (.014) |

Table 6, page 22. Fixed level, uniform random interventions.

| Regime | Identifiable edges in percent, coarse / medium / fine | F1, coarse / medium / fine |
|---|---|---|
| flat | 96.0 / 99.7 / 100.0 | .520 / .708 / .753 |
| R-coarse | 96.0 / 67.2 / 19.5 | .520 / .370 / .185 |
| R-medium | 49.4 / 99.7 / 19.5 | .343 / .708 / .185 |
| R-fine | 49.4 / 67.2 / 100.0 | .343 / .370 / .753 |

Every cell of Table 6 depends only on the level and the noise of that level. There are six different cells. coarse at 0.5 gives 96.0 and .520. coarse at 2.0 gives 49.4 and .343. medium at 0.5 gives 99.7 and .708. medium at 2.0 gives 67.2 and .370. fine at 0.5 gives 100.0 and .753. fine at 3.0 gives 19.5 and .185.

Table 7, page 22. Share of decisions at coarse / medium / fine. The last row is the level with the best graph recovery in the regime check.

| Rule | flat | R-coarse | R-medium | R-fine |
|---|---|---|---|---|
| RepEmp | .02 / .02 / .97 | .02 / .08 / .91 | .02 / .63 / .35 | .02 / .02 / .97 |
| EnvEmp | .02 / .02 / .97 | .02 / .02 / .97 | .02 / .02 / .97 | .02 / .02 / .97 |
| InfoGain | .34 / .33 / .33 | .34 / .33 / .33 | .34 / .33 / .33 | .33 / .33 / .33 |
| Graph-recovery optimum | fine | coarse | medium | fine |

Other numbers, pages 7, 21 and 22.

- In R-coarse, RepEmp reaches a held-out F1 of .139.
- The paper says that the analytic preference of RepEmp for coarse needs a medium noise above 3.52 when the coarse noise is 0.5. This is a statement about a formula, not about measured shares.
- Measured shares do not follow that boundary. With the medium noise at 4.02, RepEmp chooses coarse on 23% of decisions at the full budget (F1 .326), and on 59% at a budget of 20 interventions (F1 .176).
- The main text on page 7 reports the 59% for the regime where coarse is optimal and does not name the 4.02 setting. We follow page 22.

## 3. Assumptions

The paper leaves these parts open. Each entry gives our choice and, where there is one, the reason. The authors were asked about A1, A3, A4, A5 and A6 on 4 December 2026. If they answer, the entry is changed and both results are reported.

Some entries end with "To test later". These are other readings of the paper. They are not written until a step asks for them.

### A1. Graph generator. Status fixed.

1. The variables are V1 to V10. Draw a random order of the 10 variables. For every two variables, the earlier one in this order can be a parent of the later one. Add this edge with probability .25, independently of the other edges.
2. Each edge runs from the strong property of the parent to one property of the child. The child property is strong with probability 2/3 and weak with probability 1/3. Reason, P3.
3. The size of the weight is uniform between 0.50 and 0.85. The weight is negative with probability 1/9. Reason, P3.
4. The noise property has no edges.
5. Graph order. The order of item 1 is the graph order of the variables. The graph order of the 30 pairs follows it. Pairs are sorted first by the place of their variable in that order, then by property in the order strong, weak, noise. Every parent comes before its child. Wherever this file says graph order, it means this order.
6. For each of the 45 possible edges, the child property (item 2), the size of the weight and the sign (item 3) are drawn also when the edge does not exist. A later change of item 2 then keeps the same edges and the same weights.

To test later. All edges from strong to strong.

### A2. State and propagation. Status fixed.

1. The state holds one whole number from 1 to 16 for each of the 30 pairs. This is our reading of P2. The paper can also be read as one value per variable.
2. The initial state of a task draws every value uniformly from the whole numbers 1 to 16. It is drawn once per task. All episodes of the task and all conditions use the same initial state.
3. For every pair that has parents, e = x0 minus the sum of w * x0_parent, taken from the initial state. e is a real number. Reason, P4.
4. An intervention sets the chosen pair to the new value. If the pair has parents, its e is solved again so that the equation of P4 holds with the new value. This is done at every intervention, also when the new value is the same as the old one. Stored values are rounded, so e can change in that case too.
5. After that, every pair downstream is computed again in graph order. x = clip(round(e + sum of w * x_parent), 1, 16), where round(v) = floor(v + 0.5). Propagation uses the whole graph of 10 variables, also through variables that the task does not show.
6. The stored state has no noise. Noise enters in the readings (A9).
7. At the start of each episode the state and all e terms go back to the initial state of the task.

Reason for rounding. P2 gives a set of whole numbers and P4 gives real numbers. The paper does not say how the two are brought together.

To test later. Real values without rounding. The bin middle of P9 is not a whole number, which suggests that the values of the authors may not be whole.

### A3. Intervention value. Status fixed.

The new value is drawn uniformly from the whole numbers 1 to 16. The rule that picks the pair does not pick the value. The learner is told the value. Reason, P9 leaves this open.

To test later. The Experiment 1 rule of P9.

### A4. Tasks. Status fixed.

1. A seed has ten tasks, numbered 1 to 10. Tasks 1 to 5 are the training split. Tasks 6 to 10 are the held-out split. They always run in this order.
2. The size of each task is drawn uniformly from 4, 5, 6 and 7.
3. Task 1 shows a random set of variables of its size.
4. For each later task, let keep = floor(previous size / 2) and new = min(size - keep, 10 - previous size). If size - keep is larger than new, set keep = size - new. The task shows keep variables drawn at random from the previous task, and new variables drawn at random from the variables outside the previous task.
5. All three properties of a visible variable are visible.
6. An episode has 100 steps. A task has 10 episodes.
7. A held-out task runs exactly like a training task. It has 1,000 interventions and the learner keeps updating its beliefs. Reason, P11 makes no difference between the splits.

To test later. A window that slides along the graph order, as in the human experiment. F1 measured at the start of a held-out task.

### A5. Belief tracker. Status fixed.

1. Candidates. A candidate is an ordered pair (p, q) of two pairs that belong to different variables. There are 30 times 27 = 810 candidates. The tracker keeps one number for each candidate, its log-odds. It stands for the belief that setting p changes q. Belief = 1 / (1 + exp(-log-odds)). All logarithms are natural.
2. Start. Every log-odds starts at log(b / (1 - b)), where b is the start belief. The start belief is a setting with three values, .5, .125 and .019 (item 8).
3. Update. It is done after every step. Let p be the pair that was set and l the level of the step. For every visible pair q of another variable than p, the two readings of the step (A9) give two bins. If the two bins differ, log(d / f) is added to the log-odds of (p, q). If they are the same, log((1 - d) / (1 - f)) is added. d and f are the rates of item 5 for the noise model of the run, the level l and the noise value of item 6. No other candidate changes in that step.
4. Learned edges. A candidate is a learned edge while its log-odds is above 0. This is a belief above .5 (P14). Every change that is seen is put down to the pair that was set (the words of P19, read for pairs). Effects that reach q through other variables, shown or hidden, are not taken out. Edge weights are not estimated.
5. Rates. d is how often the bin of q differs between the two readings of a step when q is a direct child of the pair that was set. f is the same when q is not downstream of that pair. The rates are measured on the generator and are not tuned.
   - Worlds. Seeds 1000 to 1039 (A10.9).
   - Cells. A cell is a noise model, a level and a noise value. The noise values are 0.5 for every level, 2.0 for coarse and for medium, and 3.0 for fine. This gives 6 cells for each noise model.
   - Runs. For each cell and each world there is one plain run (A10.4) of the fixed-level condition of that level, with uniform random pairs (A12) and all ten tasks. The regime of the run is flat for noise 0.5, R-medium for coarse at 2.0 and for fine at 3.0, and R-fine for medium at 2.0.
   - Counting. At every step, every visible pair q of another variable than the set pair p is looked at. It counts for d if the graph has an edge from p to q. It counts for f if q is not downstream of p, which means that no chain of edges leads from p to q. Any other q is not counted. A case is a change if the bin of q differs between the reading before and the reading after.
   - d is the number of changes divided by the number of cases of the first kind, over all steps of the 40 runs of the cell. f is the same for the second kind.
   - The script that measures the rates is in scripts/. For every cell it counts four whole numbers, the changes and the cases for d and the changes and the cases for f. The code keeps these four numbers as constants in src/repro_wu/ and computes d and f from them, so the rates are exact and can be checked against the counts. The log of the measuring run is kept under logs/.
6. Noise knowledge. There are two versions. In version "noise-aware" the noise value of item 3 is the noise of level l in the regime of the run (P7). In version "noise-blind" it is always 0.5. In the flat regime the two versions are the same.
7. Memory. There is one table of log-odds for the whole run. It is not set back at the start of an episode or of a task (P11). A candidate with a pair that the task does not show keeps its log-odds and is not updated.
8. Variants. The three start beliefs and the two versions of item 6 give six tracker variants. Every condition is run with all six. None of them is the main one. NOTES.md says how the gates and the verdict use them. The three start beliefs come from here.
   - .5. One change that is seen makes a fresh candidate a learned edge. This is the Bayesian form of "one confirmation per edge" in P19.
   - .125. The chance that a given variable is a direct cause of another given variable. P1 gives .25 for an edge between two variables, and an edge has one of two directions.
   - .019. About the share of candidates between visible pairs that are effects. It is a fixed number and is not computed again. It was first counted on the 30 worlds of the study and came out as .0190 (NOTES.md, exploration 2). The measuring script of item 5 counts the same share on the measurement worlds as a check. For that count, a candidate (p, q) is taken once for every task that shows both of its pairs, and it is an effect if q is downstream of p. The count is written into the log of the script and into NOTES.md next to .019. It changes no setting.
9. Shared runs. The choices of a fixed-level condition do not depend on beliefs, so one run of such a condition feeds all six variants. A condition whose rules read the beliefs needs one run for each variant. These runs keep the condition id of their condition, so they all start from the same streams (A10.4, A10.6).
10. The task model of a step (P13) is the part of the table whose two pairs the task shows.
11. Not modelled. Several parents of a pair, hidden variables, and the size and the direction of a change. What the rules need beyond this table is decided with the rules (A6, A13, A14).

Reason. The paper gives no update rule for Experiment 2 (P14). This tracker is the Bayesian form of the rule that P19 gives for Experiment 1. A detection is any change of bin, and every detection is put down to what was set. The paper does not say whether its tracker knows the noise of the level, and the low-noise cells of Table 6 do not fix the start belief (NOTES.md, tries of 5 December 2026). So these two are kept as settings, and every result is given for all six variants.

To test later. Taking out an effect that a chain of two learned edges explains. A tracker that uses the size of a change.

### A6. Probe goals and the RepEmp level score. Status fixed.

1. Goals. For every visible pair, every level and every bin of that level there is one goal, to bring the pair into that bin. A pair has 2 + 4 + 8 = 14 goals. Pairs with the noise role are included, because the learner is not told the roles (P2). The goals of a task are fixed (P16). The paper does not list the goals of Experiment 2 (P18).
2. Bin width. The bin width of a goal is the width of a bin of its level in fundamental values (P5). It is 8 for coarse, 4 for medium and 2 for fine.
3. Expressible goals. Level l can express the goals whose bin width is at least the bin width of l (P16). These are the goals of l and of every coarser level. For one pair, coarse expresses 2 goals, medium 6 and fine 14.
4. Plannable goals. The goals of a visible pair q are plannable when q has a learned edge (A5.4) that comes from a visible pair. n is the number of visible pairs with such an edge. It is read from the beliefs as they are when the level is chosen.
5. Reliability. A plan aims at the target of its goal. Its outcome is the target plus a normal error. The standard deviation sigma of the error is the noise of the level l that is scored (item 7). r is the chance that the outcome "lands within the goal's bin width" (P16). The paper gives no formula. There are two readings, with w for the bin width of the goal.
   - Reading "width". The outcome is no further from the target than the bin width. r = erf(w / (sigma * sqrt(2))).
   - Reading "half". The target is the middle of the bin and the outcome is inside the bin. r = erf((w / 2) / (sigma * sqrt(2))).
6. Information of one goal. Each goal is a channel of its own. Its input says whether the learner goes for the goal, its output whether the goal is reached. A goal that the learner goes for is reached with chance r. A goal that it does not go for is not reached. This is a Z-channel. Its capacity in bits is C(r) = log2(1 + r * (1 - r)^((1 - r) / r)) for r below 1, and C(1) = 1.
7. Noise knowledge. For a "noise-aware" tracker variant, sigma is the noise of level l in the regime of the run (P7). For a "noise-blind" variant it is 0.5 at every level (A5.6). A learner has one state of knowledge, in its tracker and in its rules.
8. Score. RepEmp(l) = n * s(l). s(l) is the sum of B(g) * C(r) over the levels g that l can express, where B(g) is the number of bins of g, and r is the reliability of item 5 for the bin width of g and the noise of l. This is the capacity of all plannable and expressible goal channels together. It is our form of I(U; Gamma_G(l) | M_t) with the sup of Eq. (2) (P16, P21).
9. What follows from items 4 and 8. While n is 1 or more, the order of the three scores does not depend on the beliefs. It depends on the regime, the reading and the noise knowledge. While n is 0, the three scores are 0 and tie.
10. Two readings, two rules. Neither reading is the main one. Each is a level rule of its own with its own condition (A16).
11. Arithmetic. sqrt, erf and log2 are those of the math module of Python, on plain floats. The sum of item 8 is taken in the order coarse, medium, fine. C(r) is 1.0 when r is 1.0 as a float.

Reason. The paper gives the score as a mutual information between a candidate intervention and the goal outcomes, on a fixed set of probe goals. It does not give the goals of Experiment 2, the distribution of U, or the place of the noise (P16, P18). Items 1, 3 and 8 make the score grow with the number of goals that a level can express, and item 5 makes it fall with the noise of the level. No item names a level. The choices that were made with group 1 numbers are in NOTES.md (tries of 7 December 2026, the rules).

To test later. A reliability that also uses the belief of the edge. Goals that are plannable only at the level at which their edge was learned.

### A7. From score to choice. Status fixed.

1. A rule with scores chooses by the selection of this entry. In a step the level is chosen first and then the pair (P8).
2. Selection. With chance eps the choice is uniform over all options. Otherwise it is uniform over the options with the highest score.
3. eps is .05, for the level and for the pair.
4. Draws. They are made on the choices stream of the run (A10.4), in this order.
   - x = rng.random().
   - If x < eps, the candidates are all options. Otherwise, with m the highest score, they are the options whose score is at least m - 1e-9 * max(1, |m|) (item 6).
   - k = rng.integers(0, number of candidates). This draw is always made, also when there is one candidate.
   - The choice is candidate k. Levels are listed in the order coarse, medium, fine. Pairs are listed in the order of the visible pairs of the task.
5. The uniform random rules of A12 do not use the selection. They make their one draw as before.
6. Near ties. Two scores that are equal in exact arithmetic can differ in the last bit of a float, because the log-odds behind them were summed in another order. Which of the two floats is larger can then depend on the platform, through the last bit of exp. The margin of item 4 makes such scores a tie, as item 2 asks. It is far below any real difference between two scores. NOTES.md has the finding (Check results, 10 December 2026).

Reason. The paper does not say how a score becomes a choice in Experiment 2. In its flat, R-coarse and R-fine columns (group 1), Table 7 has a lowest share of .02 and a highest share of .97. With eps = .05 a level that never has the highest score gets a share of .05 / 3 = .017, and a level that always has it gets .967. For the pair the paper gives no number. One selection is used for both choices. In tries without exploration for the pair, the learner stayed on a few pairs (NOTES.md, tries of 7 December 2026, the rules).

To test later. No exploration for the pair.

### A8. F1. Status fixed.

1. Edges are counted between pairs (P13).
2. True edges of a task. Every edge of the graph whose parent variable and child variable are both shown by the task (P10). As a candidate it is (strong pair of the parent variable, child pair). An effect that reaches a pair only through other variables is not a true edge.
3. Learned edges of a task. The learned edges of A5.4 whose two pairs the task shows.
4. The level does not change the true edges. Our edges say nothing about values, so the projection of P22 leaves the set as it is. This also settles the case in which the level changes from step to step.
5. F1 of the two sets. Let tp be the number of edges that are in both sets. If both sets are empty, F1 = 1. In every other case F1 = 2 tp / (number of true edges + number of learned edges). So F1 is 0 when exactly one set is empty. A second number, F1z, is the same except that it is 0 when both sets are empty. Both are stored.
6. Step values. F1 and F1z are computed after every step, after the update of that step (A5.3).
7. Task values. Two are stored for each task. One is the mean over all steps of the task. The other is the value after the last step. The main task value is the mean over the steps, with F1. P22 compares "at each logged step" and does not say what a table reports. The choice was made with group 1 numbers. With the value after the last step, no tried setting was within .05 of the three low-noise cells of Table 6 (NOTES.md, tries of 5 December 2026).
8. Table values. A table value is the mean of the task values over a group of tasks and all 30 seeds. The groups are the training tasks (tasks 1 to 5, 150 values), the held-out tasks (tasks 6 to 10, 150 values) and all ten tasks (300 values). Tables 1 and 2 are compared per split, as the paper gives them (P23). The paper does not say which tasks Table 6 uses (P25), so our fixed-level numbers are given for all three groups. NOTES.md says which group each gate compares.
9. SEM. The standard deviation of the task values of the group, with n - 1 in the denominator, divided by the square root of n. Next to it the same is given over the 30 per-seed means, because the tasks of one seed are not independent.
10. Normalized SHD is not reported. NOTES.md lists this as a reduction.

To test later. True edges limited to those that the level can show. F1 between variables in place of pairs.

### A9. Observation and noise. Status fixed.

1. A step gives the learner two readings of every visible pair at the chosen level. One reading is taken just before the intervention and one after propagation. This differs from the wording of P8, which names only the affected variables. Reason, the no-edge case of P24 needs readings of pairs that the intervention did not change.
2. Noise model "mechanism". For each reading, a noisy copy of the state is computed in graph order over the whole graph. A pair without parents keeps its stored value. A pair with parents gets clip(round(e + sum of w * noisy parent value + eps), 1, 16). The term eps is normal noise with mean 0 and the standard deviation of the chosen level in the regime (P7). In the reading after the intervention, the pair that was set keeps its set value.
3. Fresh noise is drawn for every reading. The stored state is never changed by a reading.
4. The learner sees the level bin (P5) of each noisy value of a visible pair.
5. Noise model "observation". This is the default. The mechanisms add no noise. Every visible pair gets its own independent eps in every reading, also a pair without parents and the pair that was set. The noisy value is clip(round(x + eps), 1, 16), with the same eps distribution as in item 2.
6. Both noise models are written with the first code of the environment and are chosen by one setting.
7. A consequence of the "mechanism" model. A pair without parents is read without noise at every level. Under A1 that is most pairs, and it includes every noise property. This is intended. It follows from P4.
8. The default was "mechanism" until 5 December 2026. It was changed with group 1 numbers. With the tracker of A5, the "observation" model came near the low-noise cells of Table 6 and the "mechanism" model did not, in any setting that was tried (NOTES.md, tries of 5 December 2026). The main comparison runs with "observation". The "mechanism" model stays in the code and in the tests.

Reason. P4 puts the noise inside the mechanism. P7 gives one standard deviation per level and calls it observation noise. The "mechanism" model uses the noise of P7 as the eps of P4. The "observation" model follows the name that P7 gives to the noise. The paper does not say which one is meant, so both are kept and compared.

To test later. Noise in bin units after binning. One reading per step.

### A10. Seeds and random streams. Status fixed.

1. The seeds are 0 to 29. The paper does not name its seeds.
2. The world of a seed is its graph, its ten tasks and their initial states. It depends only on the seed. Every condition and every regime reads the same world.
3. World streams. A numpy SeedSequence with entropy = seed and spawn_key = (0,) is spawned into three child sequences, in this order. Graph, tasks, initial states. Each child seeds its own numpy.random.Generator on the PCG64 bit generator. Each part of the world is drawn from its own stream only, so a change in how one part is drawn leaves the other two parts as they are. The order of the draws inside each stream is fixed in the code and written down there. A change of that order changes the worlds, so it needs its own commit and new world files.
4. Run stream. A run has one seed, one regime and one condition, with all ten tasks in order. Its SeedSequence has entropy = seed and spawn_key = (1, regime id, condition id). The noise model and the tracker variant are not part of the key. It is spawned into three child sequences, in this order. Observation noise, intervention values, choices of the learner. Each child seeds its own numpy.random.Generator on PCG64.
5. Regime ids. flat 0, R-coarse 1, R-medium 2, R-fine 3. Condition ids are kept in one table in the code. A new condition gets the next free number and old numbers never change.
6. Two runs with a different seed, regime or condition share no random draws. Runs that differ only in the noise model or in the tracker variant start from the same streams. This is wanted. Runs that differ only in the tracker variant get the same intervention values and the same random draws behind the noise at every step, which makes them easier to compare. The order in which runs are started does not change any result.
7. The order of the draws inside each run stream is fixed in the code and written down there. In the "mechanism" noise model, every reading draws one eps for every pair that has parents, in graph order, hidden pairs included. The pair that was set also uses up its draw, even though its value is kept. In the "observation" noise model, every reading draws one eps for every visible pair, in a fixed order.
8. The numpy version is pinned in the lock file, because the numbers of a Generator can change between numpy versions.
9. Measurement worlds. These are the worlds of seeds 1000 to 1039. They come from the same generator as the worlds of the study. Only the measuring script of A5.5 uses them, for the rates and for the check count of A5.8. No result of the study is computed on them.

### A11. Rules of Experiment 2. Status fixed.

The level rules and intervention rules of Experiment 2 are taken to be the rules of Appendix D.3 (P16, P17). Reason, Appendix C.1 points to D.3 for both decisions, and Appendix E names the same four rules without defining them.

### A12. Uniform random rules. Status fixed.

The uniform random level rule draws one of the three levels with equal probability. The uniform random intervention rule draws one of the visible pairs with equal probability. Noise properties are included. Reason, P8 lets the learner set any visible pair.

### A13. EnvEmp intervention score. Status fixed.

1. The score of a visible pair p is the expected number of visible pairs that change when p is set. It is the sum of the beliefs (A5.1) of the candidates (p, q) over the visible pairs q of the other variables.
2. A candidate that was never tested has its start belief (A5.2). This is the "prior-weighted reach through untested edges" of P17.
3. Chains of edges are not followed. A belief is about an effect, and every change that is seen is put down to the pair that was set (A5.4). So the belief of (p, q) already covers an effect that reaches q through other pairs.
4. The score does not depend on the level that was chosen.
5. The pair is chosen by the selection of A7.
6. Arithmetic. A belief is 1 / (1 + exp(-log-odds)), with exp of the math module of Python on plain floats. The sum is math.fsum, so the order of the pairs q does not matter.

Reason. P17 gives the score in one sentence, as expected downstream reach with prior-weighted reach through untested edges.

To test later. Reach along chains of learned edges.

### A14. InfoGain level score. Status fixed.

1. P16 gives the score as the chance that unresolved structure is detected at level l, times the entropy that this structure still has.
2. We take the chance of detection as the same at the three levels. The entropy belongs to the beliefs and does not depend on the level. So the three scores are equal at every step.
3. In code the three scores are the number 1.0. The selection of A7 then draws the level uniformly from the three.
4. What follows. The InfoGain level rule and the uniform random level rule (A12) choose the levels with the same distribution. Their runs differ in their random draws only.

Reason. The InfoGain row of Table 7 is .34 / .33 / .33 in flat and in R-coarse and .33 / .33 / .33 in R-fine (group 1). A rule that takes the highest score has such shares only when its three scores tie. With a chance of detection taken from the rates of our tracker (A5.5) the scores would not tie, and fine would win in flat.

To test later. A chance of detection that is taken from the rates of A5.5.

### A15. Identifiable edges. Status open. Postponed.

Postponed on 5 December 2026. No gate depends on it. The left half of Table 6 is taken up after the main run if time is left. If not, it is reported as not reproduced. The percentages of that half are group 2 numbers, so no definition may be chosen by looking at them. The paper names no test, no threshold and no budget per intervention for P24.

### A16. Conditions with rules. Status fixed.

Conditions 0 to 2 are the fixed-level conditions (A12). The conditions of the main comparison follow. All four choose the pair by EnvEmp (A13).

| id | name | level rule |
|---|---|---|
| 3 | repemp-width+envemp | RepEmp with reading "width" (A6) |
| 4 | repemp-half+envemp | RepEmp with reading "half" (A6) |
| 5 | infogain+envemp | InfoGain (A14) |
| 6 | random+envemp | uniform random (A12) |

Each of them reads the beliefs, so it has one run for each tracker variant (A5.9).
