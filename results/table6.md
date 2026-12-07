# Fixed levels against Table 6

Made by scripts/table6.py from fixed_levels_flat.csv. The gates are defined in NOTES.md, section "Gates". A value is the mean over the steps of a task, over the tasks of the group and over the 30 seeds (SPEC.md A8.7, A8.8).

## Gate G1, low-noise cells in the flat regime

A reading passes when its three cells are all within 0.05 of the paper.

| variant     | tasks    | score | coarse | medium | fine   | worst gap | G1     |
|---|---|---|---|---|---|---|---|
| paper       |          |       | 0.520  | 0.708  | 0.753  |           |        |
| 0.5-aware   | training | F1    | 0.3640 | 0.6003 | 0.6690 | 0.1560    | fails  |
| 0.5-aware   | all ten  | F1    | 0.5319 | 0.7147 | 0.7541 | 0.0119    | passes |
| 0.5-aware   | training | F1z   | 0.3555 | 0.5657 | 0.6301 | 0.1645    | fails  |
| 0.5-aware   | all ten  | F1z   | 0.5162 | 0.6807 | 0.7151 | 0.0379    | passes |
| 0.5-blind   | training | F1    | 0.3640 | 0.6003 | 0.6690 | 0.1560    | fails  |
| 0.5-blind   | all ten  | F1    | 0.5319 | 0.7147 | 0.7541 | 0.0119    | passes |
| 0.5-blind   | training | F1z   | 0.3555 | 0.5657 | 0.6301 | 0.1645    | fails  |
| 0.5-blind   | all ten  | F1z   | 0.5162 | 0.6807 | 0.7151 | 0.0379    | passes |
| 0.125-aware | training | F1    | 0.5003 | 0.7097 | 0.7693 | 0.0197    | passes |
| 0.125-aware | all ten  | F1    | 0.6399 | 0.7826 | 0.8173 | 0.1199    | fails  |
| 0.125-aware | training | F1z   | 0.4798 | 0.6639 | 0.7196 | 0.0441    | passes |
| 0.125-aware | all ten  | F1z   | 0.6162 | 0.7430 | 0.7724 | 0.0962    | fails  |
| 0.125-blind | training | F1    | 0.5003 | 0.7097 | 0.7693 | 0.0197    | passes |
| 0.125-blind | all ten  | F1    | 0.6399 | 0.7826 | 0.8173 | 0.1199    | fails  |
| 0.125-blind | training | F1z   | 0.4798 | 0.6639 | 0.7196 | 0.0441    | passes |
| 0.125-blind | all ten  | F1z   | 0.6162 | 0.7430 | 0.7724 | 0.0962    | fails  |
| 0.019-aware | training | F1    | 0.5980 | 0.7853 | 0.8079 | 0.0780    | fails  |
| 0.019-aware | all ten  | F1    | 0.7130 | 0.8279 | 0.8412 | 0.1930    | fails  |
| 0.019-aware | training | F1z   | 0.5647 | 0.7258 | 0.7486 | 0.0447    | passes |
| 0.019-aware | all ten  | F1z   | 0.6811 | 0.7807 | 0.7914 | 0.1611    | fails  |
| 0.019-blind | training | F1    | 0.5980 | 0.7853 | 0.8079 | 0.0780    | fails  |
| 0.019-blind | all ten  | F1    | 0.7130 | 0.8279 | 0.8412 | 0.1930    | fails  |
| 0.019-blind | training | F1z   | 0.5647 | 0.7258 | 0.7486 | 0.0447    | passes |
| 0.019-blind | all ten  | F1z   | 0.6811 | 0.7807 | 0.7914 | 0.1611    | fails  |

The reading of a variant is its passing reading with the smallest worst gap.

| variant     | reading       | G1     |
|---|---|---|
| 0.5-aware   | all ten, F1   | passes |
| 0.5-blind   | all ten, F1   | passes |
| 0.125-aware | training, F1  | passes |
| 0.125-blind | training, F1  | passes |
| 0.019-aware | training, F1z | passes |
| 0.019-blind | training, F1z | passes |

## Gate G2, high-noise cells

Not computed. These files are missing: fixed_levels_R-coarse.csv, fixed_levels_R-medium.csv, fixed_levels_R-fine.csv.
