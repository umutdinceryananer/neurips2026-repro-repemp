# Level rules in the R-medium regime

Made by scripts/level_rules.py. The conditions of SPEC.md A16, EnvEmp interventions, seeds 0 to 29, noise model observation, 10 episodes of 100 steps per task, one run per condition, tracker variant and seed (A5.9). The task values and the level counts are in level_rules_R-medium.csv.

coarse, medium and fine are the shares of the levels over all choices. The last two columns give F1 as the mean over the steps of a task, then over the tasks of the split and the seeds (A8.7, A8.8), with two standard errors in brackets (A8.9). The first is taken over the task values, the second over the means of the seeds.

| condition           | variant     | coarse | medium | fine   | F1, training            | F1, held-out            |
|---|---|---|---|---|---|---|
| repemp-width+envemp | 0.5-aware   | 0.0167 | 0.0164 | 0.9669 | 0.0477 (0.0028, 0.0036) | 0.0548 (0.0030, 0.0045) |
| repemp-width+envemp | 0.5-blind   | 0.0168 | 0.0166 | 0.9665 | 0.0283 (0.0016, 0.0021) | 0.0292 (0.0012, 0.0015) |
| repemp-width+envemp | 0.125-aware | 0.0183 | 0.0179 | 0.9638 | 0.0937 (0.0116, 0.0159) | 0.1168 (0.0129, 0.0181) |
| repemp-width+envemp | 0.125-blind | 0.0168 | 0.0164 | 0.9668 | 0.0316 (0.0023, 0.0031) | 0.0317 (0.0015, 0.0018) |
| repemp-width+envemp | 0.019-aware | 0.0200 | 0.0201 | 0.9599 | 0.1059 (0.0132, 0.0186) | 0.1374 (0.0126, 0.0176) |
| repemp-width+envemp | 0.019-blind | 0.0169 | 0.0168 | 0.9663 | 0.0339 (0.0038, 0.0046) | 0.0360 (0.0020, 0.0021) |
| repemp-half+envemp  | 0.5-aware   | 0.0206 | 0.9586 | 0.0208 | 0.2625 (0.0101, 0.0105) | 0.3786 (0.0130, 0.0140) |
| repemp-half+envemp  | 0.5-blind   | 0.0170 | 0.0166 | 0.9664 | 0.0273 (0.0015, 0.0020) | 0.0295 (0.0013, 0.0016) |
| repemp-half+envemp  | 0.125-aware | 0.0231 | 0.9539 | 0.0230 | 0.3255 (0.0146, 0.0147) | 0.4259 (0.0152, 0.0167) |
| repemp-half+envemp  | 0.125-blind | 0.0171 | 0.0167 | 0.9663 | 0.0277 (0.0018, 0.0026) | 0.0316 (0.0014, 0.0018) |
| repemp-half+envemp  | 0.019-aware | 0.0292 | 0.9410 | 0.0298 | 0.3274 (0.0204, 0.0229) | 0.5047 (0.0195, 0.0214) |
| repemp-half+envemp  | 0.019-blind | 0.0169 | 0.0169 | 0.9662 | 0.0282 (0.0030, 0.0040) | 0.0368 (0.0020, 0.0026) |
| infogain+envemp     | 0.5-aware   | 0.3346 | 0.3322 | 0.3332 | 0.1864 (0.0083, 0.0096) | 0.2724 (0.0109, 0.0124) |
| infogain+envemp     | 0.5-blind   | 0.3343 | 0.3324 | 0.3333 | 0.0441 (0.0023, 0.0033) | 0.0464 (0.0022, 0.0029) |
| infogain+envemp     | 0.125-aware | 0.3345 | 0.3323 | 0.3332 | 0.2748 (0.0145, 0.0158) | 0.3531 (0.0154, 0.0182) |
| infogain+envemp     | 0.125-blind | 0.3342 | 0.3323 | 0.3335 | 0.0601 (0.0038, 0.0054) | 0.0632 (0.0033, 0.0046) |
| infogain+envemp     | 0.019-aware | 0.3342 | 0.3325 | 0.3333 | 0.2410 (0.0192, 0.0263) | 0.3965 (0.0211, 0.0277) |
| infogain+envemp     | 0.019-blind | 0.3342 | 0.3323 | 0.3335 | 0.0647 (0.0062, 0.0078) | 0.0867 (0.0053, 0.0078) |
| random+envemp       | 0.5-aware   | 0.3334 | 0.3340 | 0.3326 | 0.1858 (0.0095, 0.0109) | 0.2802 (0.0114, 0.0133) |
| random+envemp       | 0.5-blind   | 0.3334 | 0.3343 | 0.3322 | 0.0434 (0.0025, 0.0033) | 0.0451 (0.0020, 0.0024) |
| random+envemp       | 0.125-aware | 0.3334 | 0.3341 | 0.3326 | 0.2499 (0.0151, 0.0182) | 0.3451 (0.0146, 0.0190) |
| random+envemp       | 0.125-blind | 0.3331 | 0.3342 | 0.3326 | 0.0618 (0.0046, 0.0058) | 0.0604 (0.0032, 0.0044) |
| random+envemp       | 0.019-aware | 0.3334 | 0.3341 | 0.3325 | 0.2295 (0.0185, 0.0214) | 0.3771 (0.0210, 0.0279) |
| random+envemp       | 0.019-blind | 0.3332 | 0.3342 | 0.3326 | 0.0767 (0.0073, 0.0103) | 0.0882 (0.0055, 0.0073) |
