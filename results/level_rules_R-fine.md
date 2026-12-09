# Level rules in the R-fine regime

Made by scripts/level_rules.py. The conditions of SPEC.md A16, EnvEmp interventions, seeds 0 to 29, noise model observation, 10 episodes of 100 steps per task, one run per condition, tracker variant and seed (A5.9). The task values and the level counts are in level_rules_R-fine.csv.

coarse, medium and fine are the shares of the levels over all choices. The last two columns give F1 as the mean over the steps of a task, then over the tasks of the split and the seeds (A8.7, A8.8), with two standard errors in brackets (A8.9). The first is taken over the task values, the second over the means of the seeds.

| condition           | variant     | coarse | medium | fine   | F1, training            | F1, held-out            |
|---|---|---|---|---|---|---|
| repemp-width+envemp | 0.5-aware   | 0.0305 | 0.0305 | 0.9390 | 0.3623 (0.0142, 0.0146) | 0.5081 (0.0175, 0.0250) |
| repemp-width+envemp | 0.5-blind   | 0.0247 | 0.0243 | 0.9510 | 0.3361 (0.0112, 0.0139) | 0.4750 (0.0138, 0.0181) |
| repemp-width+envemp | 0.125-aware | 0.0335 | 0.0346 | 0.9319 | 0.5390 (0.0157, 0.0183) | 0.6411 (0.0156, 0.0210) |
| repemp-width+envemp | 0.125-blind | 0.0257 | 0.0262 | 0.9481 | 0.4809 (0.0151, 0.0171) | 0.5906 (0.0162, 0.0203) |
| repemp-width+envemp | 0.019-aware | 0.0411 | 0.0411 | 0.9178 | 0.5737 (0.0196, 0.0221) | 0.7222 (0.0164, 0.0228) |
| repemp-width+envemp | 0.019-blind | 0.0333 | 0.0337 | 0.9330 | 0.4942 (0.0191, 0.0169) | 0.6672 (0.0176, 0.0180) |
| repemp-half+envemp  | 0.5-aware   | 0.0303 | 0.0298 | 0.9398 | 0.3722 (0.0142, 0.0168) | 0.5157 (0.0166, 0.0253) |
| repemp-half+envemp  | 0.5-blind   | 0.0244 | 0.0244 | 0.9512 | 0.3277 (0.0106, 0.0129) | 0.4608 (0.0145, 0.0196) |
| repemp-half+envemp  | 0.125-aware | 0.0342 | 0.0340 | 0.9317 | 0.5140 (0.0161, 0.0192) | 0.6332 (0.0166, 0.0247) |
| repemp-half+envemp  | 0.125-blind | 0.0257 | 0.0260 | 0.9483 | 0.4919 (0.0160, 0.0167) | 0.5897 (0.0147, 0.0197) |
| repemp-half+envemp  | 0.019-aware | 0.0419 | 0.0425 | 0.9156 | 0.5493 (0.0212, 0.0241) | 0.6933 (0.0182, 0.0231) |
| repemp-half+envemp  | 0.019-blind | 0.0316 | 0.0318 | 0.9366 | 0.4926 (0.0179, 0.0201) | 0.6373 (0.0187, 0.0195) |
| infogain+envemp     | 0.5-aware   | 0.3349 | 0.3319 | 0.3332 | 0.2788 (0.0122, 0.0116) | 0.4165 (0.0150, 0.0214) |
| infogain+envemp     | 0.5-blind   | 0.3347 | 0.3323 | 0.3330 | 0.0571 (0.0031, 0.0046) | 0.0637 (0.0028, 0.0036) |
| infogain+envemp     | 0.125-aware | 0.3350 | 0.3319 | 0.3331 | 0.4549 (0.0162, 0.0173) | 0.5736 (0.0158, 0.0194) |
| infogain+envemp     | 0.125-blind | 0.3351 | 0.3318 | 0.3332 | 0.0736 (0.0056, 0.0088) | 0.0817 (0.0042, 0.0061) |
| infogain+envemp     | 0.019-aware | 0.3348 | 0.3317 | 0.3335 | 0.5107 (0.0210, 0.0245) | 0.6876 (0.0186, 0.0244) |
| infogain+envemp     | 0.019-blind | 0.3351 | 0.3319 | 0.3329 | 0.0678 (0.0072, 0.0118) | 0.0991 (0.0065, 0.0095) |
| random+envemp       | 0.5-aware   | 0.3325 | 0.3332 | 0.3343 | 0.2724 (0.0116, 0.0108) | 0.4098 (0.0148, 0.0225) |
| random+envemp       | 0.5-blind   | 0.3324 | 0.3332 | 0.3343 | 0.0598 (0.0031, 0.0041) | 0.0640 (0.0028, 0.0036) |
| random+envemp       | 0.125-aware | 0.3325 | 0.3332 | 0.3343 | 0.4543 (0.0160, 0.0193) | 0.5382 (0.0155, 0.0218) |
| random+envemp       | 0.125-blind | 0.3327 | 0.3332 | 0.3341 | 0.0816 (0.0055, 0.0071) | 0.0831 (0.0041, 0.0054) |
| random+envemp       | 0.019-aware | 0.3327 | 0.3329 | 0.3344 | 0.5230 (0.0207, 0.0243) | 0.6374 (0.0200, 0.0237) |
| random+envemp       | 0.019-blind | 0.3327 | 0.3331 | 0.3342 | 0.0921 (0.0087, 0.0121) | 0.1131 (0.0067, 0.0087) |
