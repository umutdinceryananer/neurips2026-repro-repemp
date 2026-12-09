# Main comparison in R-medium

Made by scripts/verdict.py from level_rules_R-medium.csv and fixed_levels_<regime>.csv of the four regimes. The rule is NOTES.md, section "Verdict rule". F1 is the mean over the steps of a task (SPEC.md A8.7), then over the tasks of the split and the 30 seeds (A8.8). A SEM is taken over the 150 seed-task instances, with n - 1 (A8.9), where a table does not say otherwise.

## Main analysis

| condition           | variant     | F1, held-out | SEM    | share of medium |
|---|---|---|---|---|
| repemp-width+envemp | 0.5-aware   | 0.0548       | 0.0030 | 0.0164          |
| repemp-width+envemp | 0.5-blind   | 0.0292       | 0.0012 | 0.0166          |
| repemp-width+envemp | 0.125-aware | 0.1168       | 0.0129 | 0.0179          |
| repemp-width+envemp | 0.125-blind | 0.0317       | 0.0015 | 0.0164          |
| repemp-width+envemp | 0.019-aware | 0.1374       | 0.0126 | 0.0201          |
| repemp-width+envemp | 0.019-blind | 0.0360       | 0.0020 | 0.0168          |
| repemp-half+envemp  | 0.5-aware   | 0.3786       | 0.0130 | 0.9586          |
| repemp-half+envemp  | 0.5-blind   | 0.0295       | 0.0013 | 0.0166          |
| repemp-half+envemp  | 0.125-aware | 0.4259       | 0.0152 | 0.9539          |
| repemp-half+envemp  | 0.125-blind | 0.0316       | 0.0014 | 0.0167          |
| repemp-half+envemp  | 0.019-aware | 0.5047       | 0.0195 | 0.9410          |
| repemp-half+envemp  | 0.019-blind | 0.0368       | 0.0020 | 0.0169          |
| infogain+envemp     | 0.5-aware   | 0.2724       | 0.0109 | 0.3322          |
| infogain+envemp     | 0.5-blind   | 0.0464       | 0.0022 | 0.3324          |
| infogain+envemp     | 0.125-aware | 0.3531       | 0.0154 | 0.3323          |
| infogain+envemp     | 0.125-blind | 0.0632       | 0.0033 | 0.3323          |
| infogain+envemp     | 0.019-aware | 0.3965       | 0.0211 | 0.3325          |
| infogain+envemp     | 0.019-blind | 0.0867       | 0.0053 | 0.3323          |
| random+envemp       | 0.5-aware   | 0.2802       | 0.0114 | 0.3340          |
| random+envemp       | 0.5-blind   | 0.0451       | 0.0020 | 0.3343          |
| random+envemp       | 0.125-aware | 0.3451       | 0.0146 | 0.3341          |
| random+envemp       | 0.125-blind | 0.0604       | 0.0032 | 0.3342          |
| random+envemp       | 0.019-aware | 0.3771       | 0.0210 | 0.3341          |
| random+envemp       | 0.019-blind | 0.0882       | 0.0055 | 0.3342          |

## Criteria

- (a) d = F1(RepEmp) - F1(InfoGain), held-out. (a) holds when d >= 2 x the combined SEM and d >= 0.139.
- (b) The share of medium of RepEmp is above 0.5.
- (c) The variant passed gate G2.
- The claim holds in our runs for a combination when (a) and (b) hold.

| reading | variant     | F1 RepEmp | F1 InfoGain | d       | 2 x combined SEM | (a) | share of medium | (b) | (c) | claim holds |
|---|---|---|---|---|---|---|---|---|---|---|
| width   | 0.5-aware   | 0.0548    | 0.2724      | -0.2176 | 0.0225           | no  | 0.0164          | no  | no  | no          |
| width   | 0.5-blind   | 0.0292    | 0.0464      | -0.0172 | 0.0050           | no  | 0.0166          | no  | no  | no          |
| width   | 0.125-aware | 0.1168    | 0.3531      | -0.2363 | 0.0402           | no  | 0.0179          | no  | no  | no          |
| width   | 0.125-blind | 0.0317    | 0.0632      | -0.0315 | 0.0071           | no  | 0.0164          | no  | no  | no          |
| width   | 0.019-aware | 0.1374    | 0.3965      | -0.2590 | 0.0492           | no  | 0.0201          | no  | no  | no          |
| width   | 0.019-blind | 0.0360    | 0.0867      | -0.0508 | 0.0114           | no  | 0.0168          | no  | no  | no          |
| half    | 0.5-aware   | 0.3786    | 0.2724      | 0.1062  | 0.0339           | no  | 0.9586          | yes | no  | no          |
| half    | 0.5-blind   | 0.0295    | 0.0464      | -0.0169 | 0.0051           | no  | 0.0166          | no  | no  | no          |
| half    | 0.125-aware | 0.4259    | 0.3531      | 0.0728  | 0.0432           | no  | 0.9539          | yes | no  | no          |
| half    | 0.125-blind | 0.0316    | 0.0632      | -0.0316 | 0.0071           | no  | 0.0167          | no  | no  | no          |
| half    | 0.019-aware | 0.5047    | 0.3965      | 0.1082  | 0.0575           | no  | 0.9410          | yes | no  | no          |
| half    | 0.019-blind | 0.0368    | 0.0867      | -0.0499 | 0.0114           | no  | 0.0169          | no  | no  | no          |

Combinations for which the claim holds, by reading and noise knowledge.

| reading | noise-aware | noise-blind |
|---|---|---|
| width   | 0 of 3      | 0 of 3      |
| half    | 0 of 3      | 0 of 3      |

## Verdict

Verdict: inconclusive.

- verified needs (a), (b) and (c) for every combination whose variant passed G2, and at least one such combination. Variants that passed G2: none.
- falsified needs (a) or (b) to fail in all 12 combinations, and an answer of the authors that confirms A5 and A6. (a) or (b) fails in 12 of 12. An answer of the authors: none.

## Side views

They do not change the verdict.

### (a) with the last step as task value, and with F1z

| reading | variant     | d, last step | 2 x combined SEM | (a) | d, F1z  | 2 x combined SEM | (a) |
|---|---|---|---|---|---|---|---|
| width   | 0.5-aware   | -0.2220      | 0.0242           | no  | -0.2103 | 0.0233           | no  |
| width   | 0.5-blind   | -0.0169      | 0.0049           | no  | -0.0172 | 0.0050           | no  |
| width   | 0.125-aware | -0.2467      | 0.0430           | no  | -0.2330 | 0.0408           | no  |
| width   | 0.125-blind | -0.0302      | 0.0067           | no  | -0.0315 | 0.0071           | no  |
| width   | 0.019-aware | -0.2834      | 0.0534           | no  | -0.2435 | 0.0503           | no  |
| width   | 0.019-blind | -0.0550      | 0.0112           | no  | -0.0508 | 0.0114           | no  |
| half    | 0.5-aware   | 0.1340       | 0.0398           | no  | 0.1008  | 0.0358           | no  |
| half    | 0.5-blind   | -0.0170      | 0.0049           | no  | -0.0169 | 0.0051           | no  |
| half    | 0.125-aware | 0.0912       | 0.0484           | no  | 0.0633  | 0.0446           | no  |
| half    | 0.125-blind | -0.0298      | 0.0067           | no  | -0.0316 | 0.0071           | no  |
| half    | 0.019-aware | 0.1103       | 0.0630           | no  | 0.1060  | 0.0597           | no  |
| half    | 0.019-blind | -0.0544      | 0.0112           | no  | -0.0499 | 0.0114           | no  |

### RepEmp against random

| reading | variant     | F1 RepEmp | F1 random | gap     | gap in combined SEMs |
|---|---|---|---|---|---|
| width   | 0.5-aware   | 0.0548    | 0.2802    | -0.2254 | -19.17               |
| width   | 0.5-blind   | 0.0292    | 0.0451    | -0.0159 | -6.69                |
| width   | 0.125-aware | 0.1168    | 0.3451    | -0.2284 | -11.73               |
| width   | 0.125-blind | 0.0317    | 0.0604    | -0.0287 | -8.17                |
| width   | 0.019-aware | 0.1374    | 0.3771    | -0.2396 | -9.79                |
| width   | 0.019-blind | 0.0360    | 0.0882    | -0.0522 | -8.95                |
| half    | 0.5-aware   | 0.3786    | 0.2802    | 0.0984  | 5.69                 |
| half    | 0.5-blind   | 0.0295    | 0.0451    | -0.0156 | -6.50                |
| half    | 0.125-aware | 0.4259    | 0.3451    | 0.0808  | 3.84                 |
| half    | 0.125-blind | 0.0316    | 0.0604    | -0.0288 | -8.30                |
| half    | 0.019-aware | 0.5047    | 0.3771    | 0.1276  | 4.45                 |
| half    | 0.019-blind | 0.0368    | 0.0882    | -0.0514 | -8.81                |

### InfoGain against random

They choose levels with the same distribution (A14.4), so their gap is chance.

| variant     | F1 InfoGain | F1 random | gap     | gap in combined SEMs |
|---|---|---|---|---|
| 0.5-aware   | 0.2724      | 0.2802    | -0.0078 | -0.50                |
| 0.5-blind   | 0.0464      | 0.0451    | 0.0013  | 0.45                 |
| 0.125-aware | 0.3531      | 0.3451    | 0.0080  | 0.38                 |
| 0.125-blind | 0.0632      | 0.0604    | 0.0028  | 0.61                 |
| 0.019-aware | 0.3965      | 0.3771    | 0.0194  | 0.65                 |
| 0.019-blind | 0.0867      | 0.0882    | -0.0015 | -0.19                |

### Paired test per seed, RepEmp against InfoGain

For each seed, the mean of its five held-out task values for each condition, and their difference. Then the mean of the 30 differences, its SEM with n - 1, and t = mean / SEM.

| reading | variant     | mean of the differences | SEM    | t      |
|---|---|---|---|---|
| width   | 0.5-aware   | -0.2176                 | 0.0107 | -20.29 |
| width   | 0.5-blind   | -0.0172                 | 0.0016 | -10.87 |
| width   | 0.125-aware | -0.2363                 | 0.0244 | -9.69  |
| width   | 0.125-blind | -0.0315                 | 0.0036 | -8.65  |
| width   | 0.019-aware | -0.2590                 | 0.0331 | -7.82  |
| width   | 0.019-blind | -0.0508                 | 0.0070 | -7.20  |
| half    | 0.5-aware   | 0.1062                  | 0.0119 | 8.91   |
| half    | 0.5-blind   | -0.0169                 | 0.0015 | -11.18 |
| half    | 0.125-aware | 0.0728                  | 0.0196 | 3.71   |
| half    | 0.125-blind | -0.0316                 | 0.0036 | -8.88  |
| half    | 0.019-aware | 0.1082                  | 0.0303 | 3.57   |
| half    | 0.019-blind | -0.0499                 | 0.0063 | -7.88  |

### Held-out tasks, with the SEM over the 30 per-seed means

| condition           | variant     | F1, held-out | SEM over 150 | SEM over 30 seed means |
|---|---|---|---|---|
| repemp-width+envemp | 0.5-aware   | 0.0548       | 0.0030       | 0.0045                 |
| repemp-width+envemp | 0.5-blind   | 0.0292       | 0.0012       | 0.0015                 |
| repemp-width+envemp | 0.125-aware | 0.1168       | 0.0129       | 0.0181                 |
| repemp-width+envemp | 0.125-blind | 0.0317       | 0.0015       | 0.0018                 |
| repemp-width+envemp | 0.019-aware | 0.1374       | 0.0126       | 0.0176                 |
| repemp-width+envemp | 0.019-blind | 0.0360       | 0.0020       | 0.0021                 |
| repemp-half+envemp  | 0.5-aware   | 0.3786       | 0.0130       | 0.0140                 |
| repemp-half+envemp  | 0.5-blind   | 0.0295       | 0.0013       | 0.0016                 |
| repemp-half+envemp  | 0.125-aware | 0.4259       | 0.0152       | 0.0167                 |
| repemp-half+envemp  | 0.125-blind | 0.0316       | 0.0014       | 0.0018                 |
| repemp-half+envemp  | 0.019-aware | 0.5047       | 0.0195       | 0.0214                 |
| repemp-half+envemp  | 0.019-blind | 0.0368       | 0.0020       | 0.0026                 |
| infogain+envemp     | 0.5-aware   | 0.2724       | 0.0109       | 0.0124                 |
| infogain+envemp     | 0.5-blind   | 0.0464       | 0.0022       | 0.0029                 |
| infogain+envemp     | 0.125-aware | 0.3531       | 0.0154       | 0.0182                 |
| infogain+envemp     | 0.125-blind | 0.0632       | 0.0033       | 0.0046                 |
| infogain+envemp     | 0.019-aware | 0.3965       | 0.0211       | 0.0277                 |
| infogain+envemp     | 0.019-blind | 0.0867       | 0.0053       | 0.0078                 |
| random+envemp       | 0.5-aware   | 0.2802       | 0.0114       | 0.0133                 |
| random+envemp       | 0.5-blind   | 0.0451       | 0.0020       | 0.0024                 |
| random+envemp       | 0.125-aware | 0.3451       | 0.0146       | 0.0190                 |
| random+envemp       | 0.125-blind | 0.0604       | 0.0032       | 0.0044                 |
| random+envemp       | 0.019-aware | 0.3771       | 0.0210       | 0.0279                 |
| random+envemp       | 0.019-blind | 0.0882       | 0.0055       | 0.0073                 |

### Training tasks, with the SEM over the 30 per-seed means

| condition           | variant     | F1, training | SEM over 150 | SEM over 30 seed means |
|---|---|---|---|---|
| repemp-width+envemp | 0.5-aware   | 0.0477       | 0.0028       | 0.0036                 |
| repemp-width+envemp | 0.5-blind   | 0.0283       | 0.0016       | 0.0021                 |
| repemp-width+envemp | 0.125-aware | 0.0937       | 0.0116       | 0.0159                 |
| repemp-width+envemp | 0.125-blind | 0.0316       | 0.0023       | 0.0031                 |
| repemp-width+envemp | 0.019-aware | 0.1059       | 0.0132       | 0.0186                 |
| repemp-width+envemp | 0.019-blind | 0.0339       | 0.0038       | 0.0046                 |
| repemp-half+envemp  | 0.5-aware   | 0.2625       | 0.0101       | 0.0105                 |
| repemp-half+envemp  | 0.5-blind   | 0.0273       | 0.0015       | 0.0020                 |
| repemp-half+envemp  | 0.125-aware | 0.3255       | 0.0146       | 0.0147                 |
| repemp-half+envemp  | 0.125-blind | 0.0277       | 0.0018       | 0.0026                 |
| repemp-half+envemp  | 0.019-aware | 0.3274       | 0.0204       | 0.0229                 |
| repemp-half+envemp  | 0.019-blind | 0.0282       | 0.0030       | 0.0040                 |
| infogain+envemp     | 0.5-aware   | 0.1864       | 0.0083       | 0.0096                 |
| infogain+envemp     | 0.5-blind   | 0.0441       | 0.0023       | 0.0033                 |
| infogain+envemp     | 0.125-aware | 0.2748       | 0.0145       | 0.0158                 |
| infogain+envemp     | 0.125-blind | 0.0601       | 0.0038       | 0.0054                 |
| infogain+envemp     | 0.019-aware | 0.2410       | 0.0192       | 0.0263                 |
| infogain+envemp     | 0.019-blind | 0.0647       | 0.0062       | 0.0078                 |
| random+envemp       | 0.5-aware   | 0.1858       | 0.0095       | 0.0109                 |
| random+envemp       | 0.5-blind   | 0.0434       | 0.0025       | 0.0033                 |
| random+envemp       | 0.125-aware | 0.2499       | 0.0151       | 0.0182                 |
| random+envemp       | 0.125-blind | 0.0618       | 0.0046       | 0.0058                 |
| random+envemp       | 0.019-aware | 0.2295       | 0.0185       | 0.0214                 |
| random+envemp       | 0.019-blind | 0.0767       | 0.0073       | 0.0103                 |

## Numbers of the paper

Ours next to the paper, with the relative deviation (ours - paper) / paper. A deviation above 15% is marked "named". It does not change the verdict.

| reading | variant     | F1 RepEmp (0.703)      | F1 InfoGain (0.425)    | F1 random (0.376)      | gap (0.278)              | share of medium (0.63) |
|---|---|---|---|---|---|---|
| width   | 0.5-aware   | 0.0548 (-92.2%, named) | 0.2724 (-35.9%, named) | 0.2802 (-25.5%, named) | -0.2176 (-178.3%, named) | 0.0164 (-97.4%, named) |
| width   | 0.5-blind   | 0.0292 (-95.8%, named) | 0.0464 (-89.1%, named) | 0.0451 (-88.0%, named) | -0.0172 (-106.2%, named) | 0.0166 (-97.4%, named) |
| width   | 0.125-aware | 0.1168 (-83.4%, named) | 0.3531 (-16.9%, named) | 0.3451 (-8.2%)         | -0.2363 (-185.0%, named) | 0.0179 (-97.2%, named) |
| width   | 0.125-blind | 0.0317 (-95.5%, named) | 0.0632 (-85.1%, named) | 0.0604 (-83.9%, named) | -0.0315 (-111.3%, named) | 0.0164 (-97.4%, named) |
| width   | 0.019-aware | 0.1374 (-80.5%, named) | 0.3965 (-6.7%)         | 0.3771 (+0.3%)         | -0.2590 (-193.2%, named) | 0.0201 (-96.8%, named) |
| width   | 0.019-blind | 0.0360 (-94.9%, named) | 0.0867 (-79.6%, named) | 0.0882 (-76.5%, named) | -0.0508 (-118.3%, named) | 0.0168 (-97.3%, named) |
| half    | 0.5-aware   | 0.3786 (-46.2%, named) | 0.2724 (-35.9%, named) | 0.2802 (-25.5%, named) | 0.1062 (-61.8%, named)   | 0.9586 (+52.2%, named) |
| half    | 0.5-blind   | 0.0295 (-95.8%, named) | 0.0464 (-89.1%, named) | 0.0451 (-88.0%, named) | -0.0169 (-106.1%, named) | 0.0166 (-97.4%, named) |
| half    | 0.125-aware | 0.4259 (-39.4%, named) | 0.3531 (-16.9%, named) | 0.3451 (-8.2%)         | 0.0728 (-73.8%, named)   | 0.9539 (+51.4%, named) |
| half    | 0.125-blind | 0.0316 (-95.5%, named) | 0.0632 (-85.1%, named) | 0.0604 (-83.9%, named) | -0.0316 (-111.4%, named) | 0.0167 (-97.4%, named) |
| half    | 0.019-aware | 0.5047 (-28.2%, named) | 0.3965 (-6.7%)         | 0.3771 (+0.3%)         | 0.1082 (-61.1%, named)   | 0.9410 (+49.4%, named) |
| half    | 0.019-blind | 0.0368 (-94.8%, named) | 0.0867 (-79.6%, named) | 0.0882 (-76.5%, named) | -0.0499 (-118.0%, named) | 0.0169 (-97.3%, named) |
