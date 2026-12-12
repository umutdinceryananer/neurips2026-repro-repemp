---
title: Repro of RepEmp granularity selection, arXiv 2609.02322
colorFrom: gray
colorTo: blue
sdk: static
app_file: index.html
pinned: false
license: mit
---

# Reproduction of RepEmp granularity selection (arXiv 2609.02322)

[Paper](https://arxiv.org/abs/2609.02322) | [Write-up as a page](https://huggingface.co/spaces/umutyananer/repro-wu-2609-02322) | [Results dataset](https://huggingface.co/datasets/umutyananer/repro-wu-2609-02322-results) | [Agent trace](https://huggingface.co/datasets/umutyananer/repro-wu-2609-02322-trace)

Reproduction of one claim from "What Is Worth Representing? Representational Empowerment for Continual Model Construction" (arXiv 2609.02322, NeurIPS 2026), made for the NeurIPS 2026 x ML Intern Repro Hackathon.

## Verdict

inconclusive.

There is no public code for this experiment, and the paper does not state several parts that the result depends on. The simulation here is written from the paper. Where the paper is silent, the assumption is written down in SPEC.md and, where it mattered, run in more than one form. That gives 12 combinations of assumptions.

- In 3 of the 12, the direction of the claim is there. RepEmp chooses the medium granularity in .94 to .96 of its decisions and has a higher held-out F1 than InfoGain, by .07 to .11 (3.4 to 6.3 combined SEMs). The paper reports a gap of .278 and a medium share of .63.
- In the other 9, RepEmp chooses the fine granularity and is below InfoGain.
- Two things that the paper does not state decide which case holds. The first is how far from its target an outcome may be to count as "within the goal's bin width" (Appendix D.3). The second is whether the learner knows the observation noise of each granularity.
- The simulation failed one of its two checks against Table 6 of the paper (the high-noise cells). For this reason no result here can count as verified.
- A verdict of falsified would need the authors to confirm our assumptions. There is no such answer.

The rule for the verdict was written and committed before the first run of the main comparison (NOTES.md, section "Verdict rule", commit 21fca62).

## The claim

Experiment 2 of the paper is a simulation. An agent learns a hidden causal graph by intervening on variables. On every step it first chooses how fine its observations are (coarse, medium or fine) and then chooses an intervention. In the R-medium regime the observation noise is 2.0 for coarse, 0.5 for medium and 3.0 for fine. EnvEmp chooses every intervention, and only the rule that chooses the granularity changes.

The paper reports a held-out edge F1 of .703 (SEM .021) for RepEmp, .425 (.014) for InfoGain and .376 (.015) for uniform random choice, and a medium share of 63% for RepEmp (Table 2 on page 7, Table 7 on page 22). It uses 30 seeds with 5 held-out tasks each, so each number is a mean over 150 seed-task instances.

## Results

Held-out edge F1 in R-medium, 30 seeds, 150 seed-task instances per number. A combination is a reading of the bin width ("width" or "half", SPEC.md A6.5) together with a tracker variant (start belief .5, .125 or .019, noise-aware or noise-blind, SPEC.md A5). The three values in the middle column are for the start beliefs .5, .125 and .019.

| Quantity | Paper | Ours, "half" and noise-aware | Ours, the other 9 combinations |
|---|---|---|---|
| F1 with RepEmp | .703 | .379, .426, .505 | .029 to .137 |
| F1 with InfoGain | .425 | .272, .353, .396 | .046 to .396 |
| F1 with uniform random choice | .376 | .280, .345, .377 | .045 to .377 |
| RepEmp minus InfoGain | .278 | +.106, +.073, +.108 | -.259 to -.017 |
| Share of medium in the choices of RepEmp | .63 | .959, .954, .941 | .016 to .020 |

All tables, with SEMs, a paired test per seed and the training tasks, are in results/verdict.md. results.json holds the same numbers for programs.

## What the paper leaves open

SPEC.md lists what the paper states, with page numbers (P1 to P25), and what we assume (A1 to A16). The assumptions that matter most for the result are these.

- A5. How the learner updates its belief about an edge. The paper gives no rule. Ours is a log-odds tracker with six variants, three start beliefs times two kinds of noise knowledge.
- A6. The RepEmp score. The paper defines it as a mutual information over probe goals and does not list the goals or say how noise enters. Ours has two readings.
- A7. How a score becomes a choice. Ours takes the best option and explores in 5% of the choices.
- A13. The EnvEmp score for interventions. The paper gives one sentence.
- A14. The InfoGain score for the granularity. In ours the three scores tie, so InfoGain chooses like uniform random choice.

One more point comes from the public reviews of the paper on OpenReview. In their reply to a reviewer the authors write that the RepEmp rule of the submitted paper is a closed-form specialization, and that it uses an estimate of the signal bandwidth of the task, which corresponds to medium resolution. The paper does not give this rule. Our RepEmp score has no such term, because the rules of this reproduction allow no built-in preference for medium (CLAUDE.md, rule 2).

No setting was chosen with the numbers of the claim. NOTES.md says which numbers of the paper were used for tuning and records every try.

## Checks of the simulation

- Table 6, low-noise cells (gate G1). Passed. With fixed granularity and uniform random interventions, our F1 is within .05 of .520, .708 and .753.
- Table 6, high-noise cells (gate G2). Failed for all six tracker variants. The paper has .343, .370 and .185. The noise-aware variants have .14 to .22, .18 to .28 and .00 to .08, with the cells in the same order as in the paper. The noise-blind variants have .03 to .05 in every cell. Our learner loses more from noise than the learner of the paper.
- Table 7, the regimes flat, R-coarse and R-fine. RepEmp chooses fine in .92 to .97 of its decisions (paper .91 to .97). InfoGain chooses each granularity in one third of its decisions, as in the paper.
- EnvEmp. In our runs the intervention rule lowers F1. With medium granularity and uniform random interventions, the held-out F1 in R-medium is .83 to .88. With RepEmp "half" and a noise-aware learner, which chooses medium in about 95% of its steps, and EnvEmp it is .38 to .50. In the paper EnvEmp is better than random interventions. So our EnvEmp is not the one of the paper in its effect.
- A second implementation, written without the code of this repository, built the 30 worlds and made all fixed-granularity runs and all runs of the granularity rules again on Linux. The worlds and all 288,000 values equal the files here, which were made on Windows.

results/table6.md has the Table 6 comparison. NOTES.md has the gates, the verdict rule and the justification of the verdict.

## Scope and reductions

- Only the R-medium comparison of Table 2 with EnvEmp interventions is reproduced, with three granularity rules. The other regimes are run only as checks.
- Table 6 is compared for edge F1 only. The identifiable edges (left half of Table 6) and the normalized SHD are not reproduced.
- The noise is added to the observations (noise model "observation", SPEC.md A9).
- The paired t-tests of the paper with Bonferroni correction are not repeated. results/verdict.md gives means, SEMs and an uncorrected paired test per seed.
- Nothing is reduced in size. Seeds, tasks, steps and instances are those of the paper.

## How to run

Python 3.14.3 and numpy 2.5.5 were used. requirements.lock has the exact versions. There is no GPU code.

```
pip install -r requirements.lock
python reproduce.py --jobs 4
```

reproduce.py is the single entry point. It makes the fixed-granularity runs and the runs of the granularity rules in all four regimes, then builds results/table6.md, results/verdict.md and results.json. Every run writes its full output to logs/. With --jobs 4 a full run took 41 minutes, of which the eight runs took 40.8 (results/run_info.json).

```
python reproduce.py --tables-only
python -m pytest
```

The first line builds the tables again from the result files without any run. The second runs the tests. The same seed gives the same world, the same tasks and the same run. For the world files and for every run behind the tables this was checked between Windows and Linux.

## Files

- SPEC.md has the paper facts and the assumptions.
- NOTES.md has the tuning rules, every try, the gates, the verdict rule, the check results and the justification of the verdict.
- CLAUDE.md has the rules that the coding agent worked under.
- src/repro_wu/ has the library code, tests/ the tests and scripts/ the run scripts.
- worlds/ has the generated graphs and task lists, one file per seed.
- logs/ has the full output of every run. Runs that were later repeated are kept.
- results/ has the tables.
- The worlds and the result tables are also a dataset at https://huggingface.co/datasets/umutyananer/repro-wu-2609-02322-results.

## How this was made

- The coding agent was Claude Code (Claude Opus 5.5). It wrote all code, tests and scripts in this repository, made every run, and made every commit except the first, which holds the GitHub template files. Its rules are in CLAUDE.md.
- A second AI assistant (Claude, in a chat) worked on the planning side with the participant. It wrote the prompts for the coding agent, wrote the texts of SPEC.md and of NOTES.md, apart from the entries in "Check results" that only record numbers, which the coding agent wrote as the prompts asked. It also checked every commit read-only, partly with reference code of its own that the coding agent did not see. The coding agent checked each of these texts against the paper and the result files before it committed them, and stopped when something was wrong.
- The participant chose the paper and the claim, set the rules in CLAUDE.md, approved the tuning rules on 4 December 2026, and passed every prompt and every report on. From 5 December 2026 he left the design decisions of the second stage (tracker, F1, rules, gates and verdict rule) to the planning assistant and was told of each decision.
- The agent trace is at https://huggingface.co/datasets/umutyananer/repro-wu-2609-02322-trace. It covers the session of the coding agent. Home folders, e-mail addresses, keys, account ids and the names, tools and instructions of unrelated connectors were replaced by placeholders. Nothing was summarised or reworded.
- No reproduction of this paper by other people was looked at.
- One of the first authors was asked by e-mail on 4 December 2026 about the parts of Experiment 2 that the paper leaves open, and was sent our results on 12 December 2026. No answer of the authors is used in this work.
- Hardware. CPU only, 12 logical cores, Windows.

## License

MIT, see LICENSE. The paper is by Fei Dai, Hanqi Zhou, Alison Gopnik and Charley M. Wu.
