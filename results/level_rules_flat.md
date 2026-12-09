# Level rules in the flat regime

Made by scripts/level_rules.py. The conditions of SPEC.md A16, EnvEmp interventions, seeds 0 to 29, noise model observation, 10 episodes of 100 steps per task, one run per condition, tracker variant and seed (A5.9). The task values and the level counts are in level_rules_flat.csv.

coarse, medium and fine are the shares of the levels over all choices. The last two columns give F1 as the mean over the steps of a task, then over the tasks of the split and the seeds (A8.7, A8.8), with two standard errors in brackets (A8.9). The first is taken over the task values, the second over the means of the seeds.

| condition           | variant     | coarse | medium | fine   | F1, training            | F1, held-out            |
|---|---|---|---|---|---|---|
| repemp-width+envemp | 0.5-aware   | 0.0303 | 0.0308 | 0.9389 | 0.3798 (0.0144, 0.0160) | 0.5158 (0.0171, 0.0261) |
| repemp-width+envemp | 0.5-blind   | 0.0303 | 0.0308 | 0.9389 | 0.3798 (0.0144, 0.0160) | 0.5158 (0.0171, 0.0261) |
| repemp-width+envemp | 0.125-aware | 0.0322 | 0.0325 | 0.9352 | 0.5152 (0.0175, 0.0207) | 0.6414 (0.0162, 0.0222) |
| repemp-width+envemp | 0.125-blind | 0.0322 | 0.0325 | 0.9352 | 0.5152 (0.0175, 0.0207) | 0.6414 (0.0162, 0.0222) |
| repemp-width+envemp | 0.019-aware | 0.0374 | 0.0384 | 0.9242 | 0.5588 (0.0203, 0.0219) | 0.7249 (0.0180, 0.0242) |
| repemp-width+envemp | 0.019-blind | 0.0374 | 0.0384 | 0.9242 | 0.5588 (0.0203, 0.0219) | 0.7249 (0.0180, 0.0242) |
| repemp-half+envemp  | 0.5-aware   | 0.0304 | 0.0302 | 0.9394 | 0.3716 (0.0140, 0.0161) | 0.5238 (0.0170, 0.0242) |
| repemp-half+envemp  | 0.5-blind   | 0.0304 | 0.0302 | 0.9394 | 0.3716 (0.0140, 0.0161) | 0.5238 (0.0170, 0.0242) |
| repemp-half+envemp  | 0.125-aware | 0.0321 | 0.0313 | 0.9366 | 0.5173 (0.0165, 0.0193) | 0.6468 (0.0160, 0.0218) |
| repemp-half+envemp  | 0.125-blind | 0.0321 | 0.0313 | 0.9366 | 0.5173 (0.0165, 0.0193) | 0.6468 (0.0160, 0.0218) |
| repemp-half+envemp  | 0.019-aware | 0.0376 | 0.0375 | 0.9249 | 0.5777 (0.0201, 0.0214) | 0.7352 (0.0162, 0.0205) |
| repemp-half+envemp  | 0.019-blind | 0.0376 | 0.0375 | 0.9249 | 0.5777 (0.0201, 0.0214) | 0.7352 (0.0162, 0.0205) |
| infogain+envemp     | 0.5-aware   | 0.3335 | 0.3331 | 0.3334 | 0.3359 (0.0121, 0.0137) | 0.4768 (0.0163, 0.0250) |
| infogain+envemp     | 0.5-blind   | 0.3335 | 0.3331 | 0.3334 | 0.3359 (0.0121, 0.0137) | 0.4768 (0.0163, 0.0250) |
| infogain+envemp     | 0.125-aware | 0.3339 | 0.3332 | 0.3329 | 0.4752 (0.0163, 0.0197) | 0.5518 (0.0166, 0.0214) |
| infogain+envemp     | 0.125-blind | 0.3339 | 0.3332 | 0.3329 | 0.4752 (0.0163, 0.0197) | 0.5518 (0.0166, 0.0214) |
| infogain+envemp     | 0.019-aware | 0.3335 | 0.3334 | 0.3330 | 0.5045 (0.0187, 0.0201) | 0.6500 (0.0185, 0.0216) |
| infogain+envemp     | 0.019-blind | 0.3335 | 0.3334 | 0.3330 | 0.5045 (0.0187, 0.0201) | 0.6500 (0.0185, 0.0216) |
| random+envemp       | 0.5-aware   | 0.3330 | 0.3334 | 0.3336 | 0.3231 (0.0126, 0.0151) | 0.4366 (0.0151, 0.0201) |
| random+envemp       | 0.5-blind   | 0.3330 | 0.3334 | 0.3336 | 0.3231 (0.0126, 0.0151) | 0.4366 (0.0151, 0.0201) |
| random+envemp       | 0.125-aware | 0.3331 | 0.3327 | 0.3342 | 0.4588 (0.0161, 0.0198) | 0.5515 (0.0162, 0.0218) |
| random+envemp       | 0.125-blind | 0.3331 | 0.3327 | 0.3342 | 0.4588 (0.0161, 0.0198) | 0.5515 (0.0162, 0.0218) |
| random+envemp       | 0.019-aware | 0.3332 | 0.3331 | 0.3337 | 0.4800 (0.0192, 0.0202) | 0.6523 (0.0187, 0.0189) |
| random+envemp       | 0.019-blind | 0.3332 | 0.3331 | 0.3337 | 0.4800 (0.0192, 0.0202) | 0.6523 (0.0187, 0.0189) |
