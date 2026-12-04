# SPEC

This file holds what the paper states and what we assume. It is written from the paper by the human side of the project. Code must point to an entry of this file (CLAUDE.md rule 1).

- A paper fact has a number P1, P2, ... and a page.
- An assumption has a number A1, A2, ... and a status. Status "fixed" means code may rely on it. Status "open" means it is not decided, so no code is written for it yet.
- Every change to this file is its own commit.

Sources. arXiv 2609.02322 version 1 and the NeurIPS 2026 final version. The two versions are identical in every section used here (compared on 4 December 2026). Page numbers are PDF pages.

Words used here. A variable is one of the 10 flasks. A property is one of the three roles of a variable. A pair is one variable with one property, for example V3.strong. A level is a granularity (coarse, medium or fine). A regime is a set of three noise values. A split is either the training tasks or the held-out tasks.

## 1. Paper facts

### 1.1 World

- P1. The world is a linear structural equation model (SEM) over latent variables. Experiment 2 draws one SEM per seed, with 10 variables and edge probability .25. There are 30 seeds. (pages 6, 18, 19)
- P2. Each variable has a fundamental value x in 1..16 and three property roles, called strong, weak and noise. Only strong and weak take part in causal mechanisms. The noise role is a distractor. In Experiment 2 the roles are the same for every seed. (page 17)
- P3. Edges connect pairs. In the hand-made graph of Experiment 1 every edge starts at a strong property and ends at a strong or weak property of another variable. Six of the nine edges end at strong and three end at weak. The weights are .50 to .85 in size and one of the nine is negative. The paper has no such table for Experiment 2. (page 18, Table 4)
- P4. Mechanism. x_child = e_child + w * x_parent + eps. The term eps is normal noise with mean 0 and standard deviation sigma. The term e_child is solved from the initial state of the task, so that the state before any intervention agrees with the SEM. (page 18)

### 1.2 Observation

- P5. There are three levels. fine(x) = ceil(x / 2), with values 1..8. medium(x) = ceil(x / 4), with values 1..4. coarse(x) = Low if x <= 8, otherwise High. (page 17)
- P6. The level changes only how effects are reported. Propagation always uses fundamental values. (page 18)
- P7. Observation noise has one standard deviation per level, written in the order (coarse, medium, fine). flat is (0.5, 0.5, 0.5). R-coarse is (0.5, 2.0, 3.0). R-medium is (2.0, 0.5, 3.0). R-fine is (2.0, 2.0, 0.5). R-medium is the regime of the main comparison. (page 21)

### 1.3 Step, task and budget

- P8. On every step the learner first chooses a level and then intervenes on one visible pair. The intervention sets that pair to a new fundamental value. The effect spreads to everything downstream of the pair. The learner observes each affected variable at the chosen level. (page 18)
- P9. The way the new value is picked is different in Experiment 1 and Experiment 2. In Experiment 1 the property moves one bin up or down at the chosen level, and the environment sets the fundamental value to the middle of that bin. The paper does not say what Experiment 2 does. (page 18)
- P10. Each seed has 5 training tasks followed by 5 held-out tasks. Each task shows a window of 4 to 7 variables. The visible edges are the edges among the visible variables. Each task keeps about half of the variables of the task before it. (pages 6, 7, 19)
- P11. Each task allows 1,000 interventions, as 10 episodes of 100 steps. Beliefs are carried from one task to the next. (pages 7, 21)
- P12. Page 19 says that the full per-task generation parameters are in Appendix E. Appendix E does not list them and points back to Appendix C.3. (pages 19, 21)

### 1.4 Learner

- P13. The task model is a belief graph. Its nodes are the visible pairs. Its edges are directed and carry a confidence. In Experiment 2 it is kept as a Bayesian posterior. (page 18)
- P14. Every condition uses the same Bayesian belief tracker. An edge counts as learned when its posterior is above .5. The paper gives no update rule for the tracker. (page 21)
- P15. A condition pairs one level rule with one intervention rule. The rules are RepEmp, EnvEmp, InfoGain and uniform random. Factored means RepEmp for the level and EnvEmp for the intervention. All conditions use the same task order. (pages 7, 21)
- P16. Level rules. (pages 20, 21)
  - RepEmp(l) = I(U; Gamma_G(l) | M_t). This is the mutual information between a candidate intervention U and the goal outcomes at level l, given the current belief graph M_t, on a fixed set of probe goals. An intervention achieves a goal when its predicted outcome under M_t falls inside the bin width of the goal. Only goals that can be expressed at level l count.
  - EnvEmp(l) = log2 of the sum, over interventions u, of B(l) to the power |reach(u; M_t)|. B is 2 for coarse, 4 for medium and 8 for fine.
  - InfoGain(l) = the probability of detecting unresolved structure, times its remaining posterior entropy.
- P17. Intervention rules. EnvEmp scores the expected downstream reach of a pair, and counts untested edges with their prior weight. RepEmp scores the expected increase in plannable goals. InfoGain sums the entropy of the unknown outgoing edges. (page 21)
- P18. A goal asks for one property to be brought to a target value. The paper does not list the probe goals of Experiment 2. (pages 5, 20)
- P19. For the belief graphs of the human experiment the paper uses this rule. Detection threshold 0, one confirmation per edge, and all visible effects are credited to the pair that was set. This rule is stated for Experiment 1 only. (page 20)

### 1.5 Measurement

- P20. At each logged step the belief graph is compared with the true graph by F1 and by normalized SHD. The true edge set is projected through the discretization of the condition. A learned graph is never projected up to detail that it does not support. (page 21)
- P21. Conditions, seeds and tasks are fully crossed. Each split has 150 seed-task instances (30 seeds times 5 tasks). Contrasts use paired t-tests with Bonferroni correction, alpha = .05 / 9. Uniform random is the reference. (page 21)
- P22. Regime check. An edge is identifiable when an intervention gives an observation distribution that can be told apart from the no-edge distribution at the available per-intervention budget. The fixed-level agents of this check choose interventions uniformly at random. (page 21)

## 2. Paper numbers

Table 2 and the R-medium column of Table 7 are the claim itself. They are never used to choose a setting (CLAUDE.md rule 2).

Table 2, page 7. Held-out F1, mean (SEM), R-medium.

| Level rule | Intervention rule | Held-out F1 |
|---|---|---|
| RepEmp | EnvEmp | .703 (.021) |
| InfoGain | EnvEmp | .425 (.014) |
| Random | EnvEmp | .376 (.015) |
| RepEmp | InfoGain | .596 (.020) |
| RepEmp | Random | .507 (.021) |

Table 1, page 7. F1, mean (SEM), R-medium. We read each named row other than Factored as one rule used for both decisions. The paper does not say this in so many words.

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

Table 7, page 22. Share of decisions at coarse / medium / fine.

| Rule | flat | R-coarse | R-medium | R-fine |
|---|---|---|---|---|
| RepEmp | .02 / .02 / .97 | .02 / .08 / .91 | .02 / .63 / .35 | .02 / .02 / .97 |
| EnvEmp | .02 / .02 / .97 | .02 / .02 / .97 | .02 / .02 / .97 | .02 / .02 / .97 |
| InfoGain | .34 / .33 / .33 | .34 / .33 / .33 | .34 / .33 / .33 | .33 / .33 / .33 |

Other numbers, pages 21 and 22.

- In R-coarse, RepEmp reaches a held-out F1 of .139.
- The paper says that RepEmp prefers coarse only when the medium noise is above 3.52, with the coarse noise at 0.5.
- With the medium noise at 4.02, RepEmp chooses coarse on 23% of decisions at the full budget (F1 .326), and on 59% at a budget of 20 interventions (F1 .176).

## 3. Assumptions

The paper leaves these parts open. Each entry gives our choice and, where there is one, the reason. The authors were asked about A1, A3, A4, A5 and A6 on 4 December 2026. If they answer, the entry is changed and both results are reported.

### A1. Graph generator. Status fixed.

1. The variables are V1 to V10. Draw a random order of the 10 variables. For every two variables, the earlier one in this order can be a parent of the later one. Add this edge with probability .25, independently of the other edges.
2. Each edge runs from the strong property of the parent to one property of the child. The child property is strong with probability 2/3 and weak with probability 1/3. Reason, P3.
3. The size of the weight is uniform between 0.50 and 0.85. The weight is negative with probability 1/9. Reason, P3.
4. The noise property has no edges.

To test later. All edges from strong to strong.

### A2. State and propagation. Status fixed.

1. The state holds one real value between 1 and 16 for each of the 30 pairs. This is our reading of P2. The paper can also be read as one value per variable.
2. The initial state of a task draws every value uniformly from the integers 1 to 16. It is drawn once per task. All episodes of the task and all conditions use the same initial state.
3. For every pair that has parents, e = x0 minus the sum of w * x0_parent, taken from the initial state. Reason, P4.
4. An intervention sets the chosen pair to the new value. If the pair has parents, its e is solved again so that the equation of P4 holds with the new value.
5. After that, every pair downstream is computed again in graph order. x = clip(e + sum of w * x_parent, 1, 16). Values are not rounded. Propagation uses the whole graph of 10 variables, also through variables that the task does not show.
6. No noise is added to the state.
7. At the start of each episode the state and all e terms go back to the initial state of the task.

### A3. Intervention value. Status fixed.

The new value is drawn uniformly from the integers 1 to 16. The rule that picks the pair does not pick the value. The learner is told the value. Reason, P9 leaves this open.

To test later. The Experiment 1 rule of P9.

### A4. Tasks. Status fixed.

1. A seed has ten tasks, numbered 1 to 10. Tasks 1 to 5 are the training split. Tasks 6 to 10 are the held-out split. They always run in this order.
2. The size of each task is drawn uniformly from 4, 5, 6 and 7.
3. Task 1 shows a random set of variables of its size.
4. For each later task, let keep = floor(previous size / 2) and new = min(size - keep, 10 - previous size). If size - keep is larger than new, set keep = size - new. The task shows keep variables drawn at random from the previous task, and new variables drawn at random from the variables outside the previous task.
5. All three properties of a visible variable are visible.
6. An episode has 100 steps. A task has 10 episodes.

To test later. A window that slides along the graph order, as in the human experiment.

### A5. Belief tracker. Status open.

Outline only. One posterior for every directed candidate edge between visible pairs of different variables. Two versions are planned. In one, the likelihood uses the noise of the chosen level. In the other, it does not. Effects are credited to the pair that was set, as in P19. The details are fixed before the tracker is written.

### A6. Probe goals and the RepEmp level score. Status open.

Outline only. Goals of the form (pair, target bin) at each of the three levels. A goal can be expressed at its own level or at a finer level.

### A7. From score to choice. Status open.

Outline only. The highest score wins, with a small share of uniform exploration. Table 7 shows a floor of .02 per level, which fits about 6% uniform exploration.

### A8. F1 details. Status open.

Outline only. The graph at the end of each task. The true edges are the edges among the variables that the task shows. Where P20 can be read in more than one way, each reading is computed and reported.

### A9. Observation and noise. Status fixed.

1. A step gives the learner two readings of every visible pair at the chosen level. One reading is taken just before the intervention and one after propagation. This differs from the wording of P8, which names only the affected variables. Reason, the no-edge case of P22 needs readings of pairs that did not change.
2. A reading of a value x is the level of clip(x + eps, 1, 16). The term eps is normal noise with mean 0 and the standard deviation of that level in the regime (P7). Noise is drawn independently for every pair and every reading.
3. The noise is in fundamental value units and is added before binning. It is not stored in the state.
4. The noise term of P4 is taken to be this observation noise. There is no other noise.

To test later. Noise in bin units after binning. Noise on affected pairs only. One reading per step.

### A10. Seeds and random streams. Status fixed.

1. The seeds are 0 to 29. The paper does not name its seeds.
2. The world of a seed is its graph, its ten tasks and their initial states. It depends only on the seed. Every condition reads the same world.
3. Observation noise, intervention values and the choices of the learner use a random stream that is separate from the world stream.
