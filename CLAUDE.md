# repro-wu

Reproduction of one claim from "What Is Worth Representing? Representational Empowerment for Continual Model Construction" (arXiv 2609.02322, NeurIPS 2026) for the NeurIPS 2026 x ML Intern Repro Hackathon.

## Claim

Experiment 2 of the paper is a simulation. An agent learns a hidden causal graph by intervening on variables. On every step it first chooses how fine its observations are (coarse, medium or fine) and then chooses an intervention.

The claim is about the R-medium noise regime, where the observation noise is 2.0 for coarse, 0.5 for medium and 3.0 for fine. EnvEmp chooses every intervention. Only the rule that chooses the granularity changes.

- Held-out edge F1 is .703 (SEM .021) when RepEmp chooses the granularity.
- It is .425 (.014) when InfoGain chooses it.
- It is .376 (.015) when it is chosen uniformly at random.
- RepEmp chooses medium on 63% of its decisions.

The numbers are from Table 2 (page 7) and Table 7 (page 22). The paper uses 30 seeds. Each seed has one ten-variable DAG with edge probability .25, 5 training tasks and 5 held-out tasks. Each task shows 4 to 7 of the variables and allows 1,000 interventions. Each number is a mean over 150 seed-task instances.

The claim counts as falsified if, in a faithful reimplementation, RepEmp does not beat InfoGain on held-out F1 by clearly more than the combined SEM (a gap well below the reported .278), or if RepEmp does not mostly choose medium.

## Our scope

1. Fixed-granularity agents with uniform random interventions, to compare with Table 6 of the paper. This comes first.
2. The main comparison in R-medium only. Three granularity rules (RepEmp, InfoGain, uniform random), all with EnvEmp interventions.

Every reduction against the paper goes into NOTES.md.

## No author code

There is no public code for this experiment. Everything here is written from the paper. The paper leaves several parts open. SPEC.md lists what the paper states, with page numbers, and what we assume, with numbers A1, A2 and so on.

The paper is at https://arxiv.org/abs/2609.02322 (version 1). You may read it to check SPEC.md. If SPEC.md and the paper disagree, stop and tell me.

## Rules

1. SPEC.md is the source for paper facts and assumptions. Every design choice in the code must point to a paper page or to an assumption number in SPEC.md. If something is not in SPEC.md, stop and ask. Do not guess.
2. Never use the numbers of the claim itself to choose any setting. These are the numbers of Table 2 and the R-medium column of Table 7. Do not build a preference for the medium granularity into any rule. Which other paper numbers may be used for tuning is written in NOTES.md. If it is not written there, ask.
3. Work one step at a time. After each step, stop, report what you did, and wait for my OK.
4. Each step is one small change and ends in exactly one commit. Do not push unless I ask.
5. Every new function comes with tests. Run the tests before each commit and report the result.
6. All randomness comes from explicit seeds. The same seed must give the same world, the same tasks and the same run.
7. Before any run that may take longer than 10 minutes, give a time estimate and wait for my OK.
8. Save the full output of every run under logs/, including failed runs, with the command, seed, settings, git commit, and start and end time.
9. Record exact package versions in a lock file.
10. Never print, log or commit tokens or secrets. Keep personal data out of files we will publish, including local user paths. The session logs of this project will be published.
11. Do not set up Modal or Trackio until I ask. Before any command that starts anything on Modal, give a time and cost estimate and wait for my OK. Never use a GPU, never deploy an app, and never keep containers running when no run is going.
12. Do not look at other people's reproductions of this paper.

## Layout

- SPEC.md holds paper facts and assumptions
- NOTES.md holds decisions, deviations, check results and timings
- src/repro_wu/ holds the library code
- tests/ holds the tests
- scripts/ holds the run scripts
- worlds/ holds the generated graphs and task lists, one file per seed
- logs/ holds full run outputs
- results/ holds tables and figures
