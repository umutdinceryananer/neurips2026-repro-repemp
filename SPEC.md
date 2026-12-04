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
  - RepEmp(l) = I(U; Gamma_G(l) | M_t). This is the mutual information between a candidate intervention U and the goal outcomes at level l, given the current belief graph M_t. The goals are a fixed set of probe goals. A goal counts as achieved by a candidate intervention if M_t predicts an outcome no further from the target than the bin width of the goal. Goals that level l cannot express are left out.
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

- P22. At each logged step the belief graph is compared with the true graph by F1 and by normalized SHD. Before the comparison, the true edges are passed through the discretization of the condition. The learned graph is not lifted to a finer detail than it supports. (page 21)
- P23. Every condition runs on every seed and every task. This gives 150 paired seed-task instances per split (30 seeds times 5 tasks). Differences are tested with paired t-tests at a Bonferroni-corrected alpha of .05 / 9. The uniform random condition serves as the floor. (page 21)
- P24. Regime check. An edge is identifiable when an intervention on it gives the learner a distribution of observations that differs from the one it would get without the edge. The paper adds the words "at the available per-intervention budget" and does not define that budget. The fixed-level agents of this check choose interventions uniformly at random. (page 21)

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
4. An intervention sets the chosen pair to the new value. If the pair has parents, its e is solved again so that the equation of P4 holds with the new value.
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

### A5. Belief tracker. Status open.

Outline only. One posterior for every directed candidate edge between visible pairs of different variables. Two versions are planned. In one, the likelihood uses the noise of the chosen level. In the other, it does not.

To decide before any code.

- The prior of an edge. The EnvEmp intervention score needs it too.
- The likelihood of a pair of readings when the weight and sign of the edge are unknown, when a pair has several parents, and when an effect passes through visible or hidden variables.
- What the second version uses in place of the noise of the level, and which version is the main one.
- Whether effects are put down to the variable that was set (the words of P19) or to the pair that was set.
- What happens to beliefs about pairs that leave the visible window.
- Whether edge weights are estimated. The RepEmp score needs predicted outcomes.
- P19 turns every indirect path into a learned edge, while the true edge set of P10 has direct edges only.

### A6. Probe goals and the RepEmp level score. Status open.

Outline only. Goals of the form (pair, target bin) at each of the three levels. A goal can be expressed at its own level or at a finer level.

To decide before any code.

- The goal set. Which pairs (noise properties too or not), which bins, how many goals, and whether the set is fixed per task or per seed.
- The distribution of U.
- How the distribution of the goal outcomes comes from the posterior.
- How the noise of the level enters the score. Without it the score cannot react to the regimes. By CLAUDE.md rule 2 it must not favour medium by design.

### A7. From score to choice. Status open.

Outline only. The highest score wins, with a small share of uniform exploration. The share is not set. No table may be used to set it until NOTES.md says so.

To decide before any code.

- Whether exploration also applies to the choice of the intervention.
- How ties are broken. This decides the level shares of a rule whose three scores are equal.

### A8. F1 details. Status open.

Outline only. The graph at the end of each task. The true edges are the edges among the variables that the task shows. Where P22 can be read in more than one way, each reading is computed and reported.

To decide before any code.

- Whether edges are counted between pairs or between variables.
- What the projection of P22 means when the level changes from step to step.
- The value of F1 when a task has no true edge or no learned edge.
- Whether learned edges are limited to the pairs of the current task.
- The formula of the SEM of the means.
- Whether normalized SHD is reported.

### A9. Observation and noise. Status fixed.

1. A step gives the learner two readings of every visible pair at the chosen level. One reading is taken just before the intervention and one after propagation. This differs from the wording of P8, which names only the affected variables. Reason, the no-edge case of P24 needs readings of pairs that the intervention did not change.
2. Noise model "mechanism". This is the default. For each reading, a noisy copy of the state is computed in graph order over the whole graph. A pair without parents keeps its stored value. A pair with parents gets clip(round(e + sum of w * noisy parent value + eps), 1, 16). The term eps is normal noise with mean 0 and the standard deviation of the chosen level in the regime (P7). In the reading after the intervention, the pair that was set keeps its set value.
3. Fresh noise is drawn for every reading. The stored state is never changed by a reading.
4. The learner sees the level bin (P5) of each noisy value of a visible pair.
5. Noise model "observation". The mechanisms add no noise. Every visible pair gets its own independent eps in every reading, also a pair without parents and the pair that was set. The noisy value is clip(round(x + eps), 1, 16), with the same eps distribution as in item 2.
6. Both noise models are written with the first code of the environment and are chosen by one setting.
7. A consequence of the "mechanism" model. A pair without parents is read without noise at every level. Under A1 that is most pairs, and it includes every noise property. This is intended. It follows from P4.

Reason. P4 puts the noise inside the mechanism. P7 gives one standard deviation per level and calls it observation noise. The "mechanism" model uses the noise of P7 as the eps of P4. The "observation" model follows the name that P7 gives to the noise. The paper does not say which one is meant, so both are kept and compared.

To test later. Noise in bin units after binning. One reading per step.

### A10. Seeds and random streams. Status fixed.

1. The seeds are 0 to 29. The paper does not name its seeds.
2. The world of a seed is its graph, its ten tasks and their initial states. It depends only on the seed. Every condition and every regime reads the same world.
3. World streams. A numpy SeedSequence with entropy = seed and spawn_key = (0,) is spawned into three child sequences, in this order. Graph, tasks, initial states. Each child seeds its own numpy.random.Generator on the PCG64 bit generator. Each part of the world is drawn from its own stream only, so a change in how one part is drawn leaves the other two parts as they are. The order of the draws inside each stream is fixed in the code and written down there. A change of that order changes the worlds, so it needs its own commit and new world files.
4. Run stream. A run is one seed, one regime and one condition, with all ten tasks in order. Its SeedSequence has entropy = seed and spawn_key = (1, regime id, condition id). It is spawned into three child sequences, in this order. Observation noise, intervention values, choices of the learner. Each child seeds its own numpy.random.Generator on PCG64.
5. Regime ids. flat 0, R-coarse 1, R-medium 2, R-fine 3. Condition ids are kept in one table in the code. A new condition gets the next free number and old numbers never change.
6. Runs share no random draws. The order in which runs are started does not change any result.
7. The order of the draws inside each run stream is fixed in the code and written down there. In the "mechanism" noise model, every reading draws one eps for every pair that has parents, in graph order, hidden pairs included. The pair that was set also uses up its draw, even though its value is kept. In the "observation" noise model, every reading draws one eps for every visible pair, in a fixed order.
8. The numpy version is pinned in the lock file, because the numbers of a Generator can change between numpy versions.

### A11. Rules of Experiment 2. Status fixed.

The level rules and intervention rules of Experiment 2 are taken to be the rules of Appendix D.3 (P16, P17). Reason, Appendix C.1 points to D.3 for both decisions, and Appendix E names the same four rules without defining them.

### A12. Uniform random rules. Status fixed.

The uniform random level rule draws one of the three levels with equal probability. The uniform random intervention rule draws one of the visible pairs with equal probability. Noise properties are included. Reason, P8 lets the learner set any visible pair.

### A13. EnvEmp intervention score. Status open.

To decide before any code. How expected reach is computed, what counts as an untested edge, and whether the score depends on the chosen level. P8 says the intervention is chosen given the level.

### A14. InfoGain level score. Status open.

To decide before any code. How the chance of detection depends on the noise and the bin width of the level, what counts as unresolved structure, and which edges the entropy covers.

### A15. Identifiable edges. Status open.

To decide before any code. How the left half of Table 6 is computed from P24. This needs a test, a threshold and a budget per intervention, and the paper names none of them.
