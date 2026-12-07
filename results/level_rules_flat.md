# Level rules in the flat regime

Made by scripts/level_rules.py. The conditions of SPEC.md A16, EnvEmp interventions, seeds 0 to 29, noise model observation, 10 episodes of 100 steps per task, one run per condition, tracker variant and seed (A5.9). The task values and the level counts are in level_rules_flat.csv.

coarse, medium and fine are the shares of the levels over all choices. The last two columns give F1 as the mean over the steps of a task, then over the tasks of the split and the seeds (A8.7, A8.8), with two standard errors in brackets (A8.9). The first is taken over the task values, the second over the means of the seeds.

| condition           | variant     | coarse | medium | fine   | F1, training            | F1, held-out            |
|---|---|---|---|---|---|---|
| repemp-width+envemp | 0.5-aware   | 0.0302 | 0.0304 | 0.9393 | 0.3785 (0.0141, 0.0146) | 0.5164 (0.0171, 0.0255) |
| repemp-width+envemp | 0.5-blind   | 0.0302 | 0.0304 | 0.9393 | 0.3785 (0.0141, 0.0146) | 0.5164 (0.0171, 0.0255) |
| repemp-width+envemp | 0.125-aware | 0.0322 | 0.0325 | 0.9353 | 0.5369 (0.0174, 0.0222) | 0.6404 (0.0152, 0.0198) |
| repemp-width+envemp | 0.125-blind | 0.0322 | 0.0325 | 0.9353 | 0.5369 (0.0174, 0.0222) | 0.6404 (0.0152, 0.0198) |
| repemp-width+envemp | 0.019-aware | 0.0374 | 0.0382 | 0.9244 | 0.5592 (0.0200, 0.0218) | 0.7189 (0.0176, 0.0241) |
| repemp-width+envemp | 0.019-blind | 0.0374 | 0.0382 | 0.9244 | 0.5592 (0.0200, 0.0218) | 0.7189 (0.0176, 0.0241) |
| repemp-half+envemp  | 0.5-aware   | 0.0305 | 0.0295 | 0.9400 | 0.3766 (0.0141, 0.0154) | 0.5119 (0.0163, 0.0223) |
| repemp-half+envemp  | 0.5-blind   | 0.0305 | 0.0295 | 0.9400 | 0.3766 (0.0141, 0.0154) | 0.5119 (0.0163, 0.0223) |
| repemp-half+envemp  | 0.125-aware | 0.0314 | 0.0311 | 0.9376 | 0.5180 (0.0166, 0.0202) | 0.6354 (0.0162, 0.0210) |
| repemp-half+envemp  | 0.125-blind | 0.0314 | 0.0311 | 0.9376 | 0.5180 (0.0166, 0.0202) | 0.6354 (0.0162, 0.0210) |
| repemp-half+envemp  | 0.019-aware | 0.0378 | 0.0371 | 0.9252 | 0.5738 (0.0202, 0.0215) | 0.7264 (0.0164, 0.0205) |
| repemp-half+envemp  | 0.019-blind | 0.0378 | 0.0371 | 0.9252 | 0.5738 (0.0202, 0.0215) | 0.7264 (0.0164, 0.0205) |
| infogain+envemp     | 0.5-aware   | 0.3337 | 0.3330 | 0.3333 | 0.3380 (0.0119, 0.0143) | 0.4723 (0.0160, 0.0239) |
| infogain+envemp     | 0.5-blind   | 0.3337 | 0.3330 | 0.3333 | 0.3380 (0.0119, 0.0143) | 0.4723 (0.0160, 0.0239) |
| infogain+envemp     | 0.125-aware | 0.3337 | 0.3331 | 0.3332 | 0.4730 (0.0160, 0.0191) | 0.5646 (0.0162, 0.0199) |
| infogain+envemp     | 0.125-blind | 0.3337 | 0.3331 | 0.3332 | 0.4730 (0.0160, 0.0191) | 0.5646 (0.0162, 0.0199) |
| infogain+envemp     | 0.019-aware | 0.3335 | 0.3336 | 0.3328 | 0.5028 (0.0188, 0.0199) | 0.6609 (0.0188, 0.0219) |
| infogain+envemp     | 0.019-blind | 0.3335 | 0.3336 | 0.3328 | 0.5028 (0.0188, 0.0199) | 0.6609 (0.0188, 0.0219) |
| random+envemp       | 0.5-aware   | 0.3328 | 0.3332 | 0.3340 | 0.3191 (0.0124, 0.0135) | 0.4510 (0.0159, 0.0232) |
| random+envemp       | 0.5-blind   | 0.3328 | 0.3332 | 0.3340 | 0.3191 (0.0124, 0.0135) | 0.4510 (0.0159, 0.0232) |
| random+envemp       | 0.125-aware | 0.3328 | 0.3332 | 0.3340 | 0.4585 (0.0159, 0.0196) | 0.5544 (0.0158, 0.0196) |
| random+envemp       | 0.125-blind | 0.3328 | 0.3332 | 0.3340 | 0.4585 (0.0159, 0.0196) | 0.5544 (0.0158, 0.0196) |
| random+envemp       | 0.019-aware | 0.3330 | 0.3334 | 0.3336 | 0.4785 (0.0193, 0.0199) | 0.6528 (0.0182, 0.0174) |
| random+envemp       | 0.019-blind | 0.3330 | 0.3334 | 0.3336 | 0.4785 (0.0193, 0.0199) | 0.6528 (0.0182, 0.0174) |
