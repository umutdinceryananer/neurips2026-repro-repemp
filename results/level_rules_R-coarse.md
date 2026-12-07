# Level rules in the R-coarse regime

Made by scripts/level_rules.py. The conditions of SPEC.md A16, EnvEmp interventions, seeds 0 to 29, noise model observation, 10 episodes of 100 steps per task, one run per condition, tracker variant and seed (A5.9). The task values and the level counts are in level_rules_R-coarse.csv.

coarse, medium and fine are the shares of the levels over all choices. The last two columns give F1 as the mean over the steps of a task, then over the tasks of the split and the seeds (A8.7, A8.8), with two standard errors in brackets (A8.9). The first is taken over the task values, the second over the means of the seeds.

| condition           | variant     | coarse | medium | fine   | F1, training            | F1, held-out            |
|---|---|---|---|---|---|---|
| repemp-width+envemp | 0.5-aware   | 0.0173 | 0.0168 | 0.9660 | 0.0380 (0.0022, 0.0029) | 0.0436 (0.0023, 0.0030) |
| repemp-width+envemp | 0.5-blind   | 0.0170 | 0.0167 | 0.9663 | 0.0297 (0.0015, 0.0019) | 0.0292 (0.0012, 0.0016) |
| repemp-width+envemp | 0.125-aware | 0.0189 | 0.0185 | 0.9626 | 0.0645 (0.0102, 0.0125) | 0.0695 (0.0093, 0.0128) |
| repemp-width+envemp | 0.125-blind | 0.0168 | 0.0168 | 0.9664 | 0.0291 (0.0019, 0.0026) | 0.0306 (0.0014, 0.0019) |
| repemp-width+envemp | 0.019-aware | 0.0207 | 0.0203 | 0.9590 | 0.0680 (0.0105, 0.0172) | 0.0777 (0.0105, 0.0165) |
| repemp-width+envemp | 0.019-blind | 0.0173 | 0.0168 | 0.9659 | 0.0262 (0.0030, 0.0039) | 0.0337 (0.0020, 0.0027) |
| repemp-half+envemp  | 0.5-aware   | 0.0169 | 0.0168 | 0.9663 | 0.0378 (0.0022, 0.0028) | 0.0464 (0.0026, 0.0030) |
| repemp-half+envemp  | 0.5-blind   | 0.0168 | 0.0164 | 0.9667 | 0.0285 (0.0015, 0.0019) | 0.0295 (0.0012, 0.0017) |
| repemp-half+envemp  | 0.125-aware | 0.0182 | 0.0185 | 0.9634 | 0.0735 (0.0101, 0.0156) | 0.0926 (0.0111, 0.0159) |
| repemp-half+envemp  | 0.125-blind | 0.0166 | 0.0168 | 0.9666 | 0.0320 (0.0021, 0.0028) | 0.0317 (0.0015, 0.0020) |
| repemp-half+envemp  | 0.019-aware | 0.0196 | 0.0195 | 0.9609 | 0.0791 (0.0113, 0.0167) | 0.0953 (0.0118, 0.0180) |
| repemp-half+envemp  | 0.019-blind | 0.0171 | 0.0166 | 0.9663 | 0.0300 (0.0033, 0.0045) | 0.0311 (0.0019, 0.0025) |
| infogain+envemp     | 0.5-aware   | 0.3330 | 0.3333 | 0.3337 | 0.1214 (0.0070, 0.0076) | 0.1699 (0.0085, 0.0110) |
| infogain+envemp     | 0.5-blind   | 0.3332 | 0.3332 | 0.3336 | 0.0304 (0.0018, 0.0020) | 0.0348 (0.0015, 0.0020) |
| infogain+envemp     | 0.125-aware | 0.3334 | 0.3328 | 0.3338 | 0.2136 (0.0152, 0.0188) | 0.2641 (0.0154, 0.0208) |
| infogain+envemp     | 0.125-blind | 0.3331 | 0.3331 | 0.3338 | 0.0378 (0.0031, 0.0035) | 0.0418 (0.0021, 0.0026) |
| infogain+envemp     | 0.019-aware | 0.3331 | 0.3332 | 0.3337 | 0.1474 (0.0167, 0.0219) | 0.2024 (0.0184, 0.0233) |
| infogain+envemp     | 0.019-blind | 0.3330 | 0.3331 | 0.3338 | 0.0367 (0.0044, 0.0054) | 0.0488 (0.0029, 0.0038) |
| random+envemp       | 0.5-aware   | 0.3323 | 0.3334 | 0.3342 | 0.1371 (0.0064, 0.0078) | 0.1866 (0.0082, 0.0111) |
| random+envemp       | 0.5-blind   | 0.3325 | 0.3335 | 0.3340 | 0.0342 (0.0019, 0.0025) | 0.0333 (0.0016, 0.0022) |
| random+envemp       | 0.125-aware | 0.3325 | 0.3333 | 0.3341 | 0.2041 (0.0138, 0.0140) | 0.2904 (0.0145, 0.0150) |
| random+envemp       | 0.125-blind | 0.3325 | 0.3334 | 0.3341 | 0.0435 (0.0030, 0.0040) | 0.0422 (0.0020, 0.0026) |
| random+envemp       | 0.019-aware | 0.3324 | 0.3335 | 0.3342 | 0.1528 (0.0156, 0.0238) | 0.2410 (0.0194, 0.0256) |
| random+envemp       | 0.019-blind | 0.3327 | 0.3333 | 0.3340 | 0.0445 (0.0048, 0.0065) | 0.0538 (0.0031, 0.0037) |
