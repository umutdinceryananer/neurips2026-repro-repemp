# Level rules in the R-fine regime

Made by scripts/level_rules.py. The conditions of SPEC.md A16, EnvEmp interventions, seeds 0 to 29, noise model observation, 10 episodes of 100 steps per task, one run per condition, tracker variant and seed (A5.9). The task values and the level counts are in level_rules_R-fine.csv.

coarse, medium and fine are the shares of the levels over all choices. The last two columns give F1 as the mean over the steps of a task, then over the tasks of the split and the seeds (A8.7, A8.8), with two standard errors in brackets (A8.9). The first is taken over the task values, the second over the means of the seeds.

| condition           | variant     | coarse | medium | fine   | F1, training            | F1, held-out            |
|---|---|---|---|---|---|---|
| repemp-width+envemp | 0.5-aware   | 0.0307 | 0.0304 | 0.9389 | 0.3661 (0.0147, 0.0160) | 0.5067 (0.0183, 0.0282) |
| repemp-width+envemp | 0.5-blind   | 0.0241 | 0.0237 | 0.9522 | 0.3335 (0.0109, 0.0134) | 0.4771 (0.0148, 0.0188) |
| repemp-width+envemp | 0.125-aware | 0.0337 | 0.0341 | 0.9322 | 0.5355 (0.0151, 0.0185) | 0.6396 (0.0159, 0.0218) |
| repemp-width+envemp | 0.125-blind | 0.0258 | 0.0258 | 0.9484 | 0.4813 (0.0147, 0.0173) | 0.5925 (0.0151, 0.0180) |
| repemp-width+envemp | 0.019-aware | 0.0412 | 0.0413 | 0.9175 | 0.5753 (0.0195, 0.0215) | 0.7191 (0.0165, 0.0223) |
| repemp-width+envemp | 0.019-blind | 0.0333 | 0.0337 | 0.9331 | 0.4965 (0.0192, 0.0173) | 0.6726 (0.0178, 0.0180) |
| repemp-half+envemp  | 0.5-aware   | 0.0310 | 0.0309 | 0.9380 | 0.3720 (0.0146, 0.0160) | 0.5059 (0.0169, 0.0255) |
| repemp-half+envemp  | 0.5-blind   | 0.0242 | 0.0242 | 0.9516 | 0.3312 (0.0106, 0.0126) | 0.4732 (0.0151, 0.0209) |
| repemp-half+envemp  | 0.125-aware | 0.0349 | 0.0345 | 0.9306 | 0.5203 (0.0162, 0.0189) | 0.6358 (0.0163, 0.0235) |
| repemp-half+envemp  | 0.125-blind | 0.0257 | 0.0257 | 0.9486 | 0.4842 (0.0156, 0.0168) | 0.5828 (0.0141, 0.0188) |
| repemp-half+envemp  | 0.019-aware | 0.0420 | 0.0424 | 0.9155 | 0.5543 (0.0212, 0.0247) | 0.6940 (0.0171, 0.0229) |
| repemp-half+envemp  | 0.019-blind | 0.0319 | 0.0320 | 0.9361 | 0.4912 (0.0180, 0.0207) | 0.6394 (0.0188, 0.0195) |
| infogain+envemp     | 0.5-aware   | 0.3350 | 0.3319 | 0.3332 | 0.2785 (0.0121, 0.0117) | 0.4108 (0.0146, 0.0200) |
| infogain+envemp     | 0.5-blind   | 0.3347 | 0.3322 | 0.3331 | 0.0572 (0.0031, 0.0046) | 0.0637 (0.0028, 0.0036) |
| infogain+envemp     | 0.125-aware | 0.3351 | 0.3316 | 0.3333 | 0.4537 (0.0161, 0.0172) | 0.5684 (0.0154, 0.0179) |
| infogain+envemp     | 0.125-blind | 0.3351 | 0.3319 | 0.3330 | 0.0735 (0.0056, 0.0088) | 0.0818 (0.0042, 0.0060) |
| infogain+envemp     | 0.019-aware | 0.3352 | 0.3317 | 0.3332 | 0.5109 (0.0210, 0.0244) | 0.6876 (0.0187, 0.0241) |
| infogain+envemp     | 0.019-blind | 0.3350 | 0.3319 | 0.3331 | 0.0678 (0.0072, 0.0118) | 0.1005 (0.0065, 0.0095) |
| random+envemp       | 0.5-aware   | 0.3325 | 0.3333 | 0.3341 | 0.2733 (0.0116, 0.0109) | 0.4123 (0.0160, 0.0231) |
| random+envemp       | 0.5-blind   | 0.3324 | 0.3332 | 0.3344 | 0.0596 (0.0031, 0.0041) | 0.0639 (0.0028, 0.0035) |
| random+envemp       | 0.125-aware | 0.3324 | 0.3333 | 0.3343 | 0.4475 (0.0158, 0.0188) | 0.5522 (0.0162, 0.0221) |
| random+envemp       | 0.125-blind | 0.3326 | 0.3332 | 0.3342 | 0.0816 (0.0055, 0.0071) | 0.0832 (0.0041, 0.0054) |
| random+envemp       | 0.019-aware | 0.3326 | 0.3330 | 0.3344 | 0.5230 (0.0207, 0.0243) | 0.6377 (0.0201, 0.0239) |
| random+envemp       | 0.019-blind | 0.3327 | 0.3331 | 0.3342 | 0.0921 (0.0087, 0.0121) | 0.1131 (0.0067, 0.0087) |
