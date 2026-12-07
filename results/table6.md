# Fixed levels against Table 6

Made by scripts/table6.py from fixed_levels_flat.csv, fixed_levels_R-coarse.csv, fixed_levels_R-medium.csv, fixed_levels_R-fine.csv. The gates are defined in NOTES.md, section "Gates". A value is the mean over the steps of a task, over the tasks of the group and over the 30 seeds (SPEC.md A8.7, A8.8).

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

Each variant under its reading. A high-noise cell is in two regimes, and its value is the mean of the two.

| variant     | reading       | cell          | flat cell | first regime    | second regime   | mean   | paper | distance |
|---|---|---|---|---|---|---|---|---|
| 0.5-aware   | all ten, F1   | coarse at 2.0 | 0.5319    | R-medium 0.1387 | R-fine 0.1418   | 0.1403 | 0.343 | 0.2027   |
| 0.5-aware   | all ten, F1   | medium at 2.0 | 0.7147    | R-coarse 0.1799 | R-fine 0.1773   | 0.1786 | 0.370 | 0.1914   |
| 0.5-aware   | all ten, F1   | fine at 3.0   | 0.7541    | R-coarse 0.0506 | R-medium 0.0551 | 0.0529 | 0.185 | 0.1321   |
| 0.5-blind   | all ten, F1   | coarse at 2.0 | 0.5319    | R-medium 0.0348 | R-fine 0.0349   | 0.0349 | 0.343 | 0.3081   |
| 0.5-blind   | all ten, F1   | medium at 2.0 | 0.7147    | R-coarse 0.0286 | R-fine 0.0287   | 0.0287 | 0.370 | 0.3413   |
| 0.5-blind   | all ten, F1   | fine at 3.0   | 0.7541    | R-coarse 0.0275 | R-medium 0.0275 | 0.0275 | 0.185 | 0.1575   |
| 0.125-aware | training, F1  | coarse at 2.0 | 0.5003    | R-medium 0.1652 | R-fine 0.1838   | 0.1745 | 0.343 | 0.1685   |
| 0.125-aware | training, F1  | medium at 2.0 | 0.7097    | R-coarse 0.2539 | R-fine 0.2350   | 0.2445 | 0.370 | 0.1255   |
| 0.125-aware | training, F1  | fine at 3.0   | 0.7693    | R-coarse 0.0739 | R-medium 0.0902 | 0.0820 | 0.185 | 0.1030   |
| 0.125-blind | training, F1  | coarse at 2.0 | 0.5003    | R-medium 0.0414 | R-fine 0.0421   | 0.0418 | 0.343 | 0.3012   |
| 0.125-blind | training, F1  | medium at 2.0 | 0.7097    | R-coarse 0.0305 | R-fine 0.0303   | 0.0304 | 0.370 | 0.3396   |
| 0.125-blind | training, F1  | fine at 3.0   | 0.7693    | R-coarse 0.0269 | R-medium 0.0270 | 0.0270 | 0.185 | 0.1580   |
| 0.019-aware | training, F1z | coarse at 2.0 | 0.5647    | R-medium 0.1971 | R-fine 0.2332   | 0.2151 | 0.343 | 0.1279   |
| 0.019-aware | training, F1z | medium at 2.0 | 0.7258    | R-coarse 0.2807 | R-fine 0.2877   | 0.2842 | 0.370 | 0.0858   |
| 0.019-aware | training, F1z | fine at 3.0   | 0.7486    | R-coarse 0.0039 | R-medium 0.0004 | 0.0021 | 0.185 | 0.1829   |
| 0.019-blind | training, F1z | coarse at 2.0 | 0.5647    | R-medium 0.0478 | R-fine 0.0495   | 0.0486 | 0.343 | 0.2944   |
| 0.019-blind | training, F1z | medium at 2.0 | 0.7258    | R-coarse 0.0325 | R-fine 0.0321   | 0.0323 | 0.370 | 0.3377   |
| 0.019-blind | training, F1z | fine at 3.0   | 0.7486    | R-coarse 0.0270 | R-medium 0.0272 | 0.0271 | 0.185 | 0.1579   |

- Point 1. Each high-noise cell is within 0.10 of the paper.
- Point 2. fine at 3.0 is the lowest of the three.
- Point 3. Each high-noise cell is below the flat cell of the same level.

| variant     | reading       | coarse at 2.0 | medium at 2.0 | fine at 3.0 | point 1 | point 2 | point 3 | G2    |
|---|---|---|---|---|---|---|---|---|
| paper       |               | 0.343         | 0.370         | 0.185       |         |         |         |       |
| 0.5-aware   | all ten, F1   | 0.1403        | 0.1786        | 0.0529      | no      | yes     | yes     | fails |
| 0.5-blind   | all ten, F1   | 0.0349        | 0.0287        | 0.0275      | no      | yes     | yes     | fails |
| 0.125-aware | training, F1  | 0.1745        | 0.2445        | 0.0820      | no      | yes     | yes     | fails |
| 0.125-blind | training, F1  | 0.0418        | 0.0304        | 0.0270      | no      | yes     | yes     | fails |
| 0.019-aware | training, F1z | 0.2151        | 0.2842        | 0.0021      | no      | yes     | yes     | fails |
| 0.019-blind | training, F1z | 0.0486        | 0.0323        | 0.0271      | no      | yes     | yes     | fails |

## All cells of the four regimes

Each variant under its reading. The noise is that of coarse, medium and fine. The best level is the one with the highest value. Nothing is chosen with this table.

| variant     | reading       | regime   | noise         | coarse | medium | fine   | best level |
|---|---|---|---|---|---|---|---|
| 0.5-aware   | all ten, F1   | flat     | 0.5, 0.5, 0.5 | 0.5319 | 0.7147 | 0.7541 | fine       |
| 0.5-aware   | all ten, F1   | R-coarse | 0.5, 2.0, 3.0 | 0.5280 | 0.1799 | 0.0506 | coarse     |
| 0.5-aware   | all ten, F1   | R-medium | 2.0, 0.5, 3.0 | 0.1387 | 0.7220 | 0.0551 | medium     |
| 0.5-aware   | all ten, F1   | R-fine   | 2.0, 2.0, 0.5 | 0.1418 | 0.1773 | 0.7566 | fine       |
| 0.5-blind   | all ten, F1   | flat     | 0.5, 0.5, 0.5 | 0.5319 | 0.7147 | 0.7541 | fine       |
| 0.5-blind   | all ten, F1   | R-coarse | 0.5, 2.0, 3.0 | 0.5280 | 0.0286 | 0.0275 | coarse     |
| 0.5-blind   | all ten, F1   | R-medium | 2.0, 0.5, 3.0 | 0.0348 | 0.7220 | 0.0275 | medium     |
| 0.5-blind   | all ten, F1   | R-fine   | 2.0, 2.0, 0.5 | 0.0349 | 0.0287 | 0.7566 | fine       |
| 0.125-aware | training, F1  | flat     | 0.5, 0.5, 0.5 | 0.5003 | 0.7097 | 0.7693 | fine       |
| 0.125-aware | training, F1  | R-coarse | 0.5, 2.0, 3.0 | 0.5044 | 0.2539 | 0.0739 | coarse     |
| 0.125-aware | training, F1  | R-medium | 2.0, 0.5, 3.0 | 0.1652 | 0.7135 | 0.0902 | medium     |
| 0.125-aware | training, F1  | R-fine   | 2.0, 2.0, 0.5 | 0.1838 | 0.2350 | 0.7632 | fine       |
| 0.125-blind | training, F1  | flat     | 0.5, 0.5, 0.5 | 0.5003 | 0.7097 | 0.7693 | fine       |
| 0.125-blind | training, F1  | R-coarse | 0.5, 2.0, 3.0 | 0.5044 | 0.0305 | 0.0269 | coarse     |
| 0.125-blind | training, F1  | R-medium | 2.0, 0.5, 3.0 | 0.0414 | 0.7135 | 0.0270 | medium     |
| 0.125-blind | training, F1  | R-fine   | 2.0, 2.0, 0.5 | 0.0421 | 0.0303 | 0.7632 | fine       |
| 0.019-aware | training, F1z | flat     | 0.5, 0.5, 0.5 | 0.5647 | 0.7258 | 0.7486 | fine       |
| 0.019-aware | training, F1z | R-coarse | 0.5, 2.0, 3.0 | 0.5654 | 0.2807 | 0.0039 | coarse     |
| 0.019-aware | training, F1z | R-medium | 2.0, 0.5, 3.0 | 0.1971 | 0.7188 | 0.0004 | medium     |
| 0.019-aware | training, F1z | R-fine   | 2.0, 2.0, 0.5 | 0.2332 | 0.2877 | 0.7475 | fine       |
| 0.019-blind | training, F1z | flat     | 0.5, 0.5, 0.5 | 0.5647 | 0.7258 | 0.7486 | fine       |
| 0.019-blind | training, F1z | R-coarse | 0.5, 2.0, 3.0 | 0.5654 | 0.0325 | 0.0270 | coarse     |
| 0.019-blind | training, F1z | R-medium | 2.0, 0.5, 3.0 | 0.0478 | 0.7188 | 0.0272 | medium     |
| 0.019-blind | training, F1z | R-fine   | 2.0, 2.0, 0.5 | 0.0495 | 0.0321 | 0.7475 | fine       |

## High-noise cells under all four readings

For the record. G2 uses only the reading that G1 gave to the variant.

| variant     | tasks    | score | coarse at 2.0 | medium at 2.0 | fine at 3.0 |
|---|---|---|---|---|---|
| 0.5-aware   | training | F1    | 0.0963        | 0.1113        | 0.0435      |
| 0.5-aware   | all ten  | F1    | 0.1403        | 0.1786        | 0.0529      |
| 0.5-aware   | training | F1z   | 0.0963        | 0.1113        | 0.0435      |
| 0.5-aware   | all ten  | F1z   | 0.1403        | 0.1785        | 0.0529      |
| 0.5-blind   | training | F1    | 0.0361        | 0.0288        | 0.0268      |
| 0.5-blind   | all ten  | F1    | 0.0349        | 0.0287        | 0.0275      |
| 0.5-blind   | training | F1z   | 0.0361        | 0.0288        | 0.0268      |
| 0.5-blind   | all ten  | F1z   | 0.0349        | 0.0287        | 0.0275      |
| 0.125-aware | training | F1    | 0.1745        | 0.2445        | 0.0820      |
| 0.125-aware | all ten  | F1    | 0.2366        | 0.3382        | 0.1021      |
| 0.125-aware | training | F1z   | 0.1732        | 0.2405        | 0.0396      |
| 0.125-aware | all ten  | F1z   | 0.2360        | 0.3321        | 0.0764      |
| 0.125-blind | training | F1    | 0.0418        | 0.0304        | 0.0270      |
| 0.125-blind | all ten  | F1    | 0.0389        | 0.0296        | 0.0276      |
| 0.125-blind | training | F1z   | 0.0417        | 0.0303        | 0.0270      |
| 0.125-blind | all ten  | F1z   | 0.0389        | 0.0295        | 0.0276      |
| 0.019-aware | training | F1    | 0.2317        | 0.3255        | 0.0755      |
| 0.019-aware | all ten  | F1    | 0.3190        | 0.4566        | 0.0759      |
| 0.019-aware | training | F1z   | 0.2151        | 0.2842        | 0.0021      |
| 0.019-aware | all ten  | F1z   | 0.3094        | 0.4204        | 0.0135      |
| 0.019-blind | training | F1    | 0.0489        | 0.0325        | 0.0274      |
| 0.019-blind | all ten  | F1    | 0.0440        | 0.0308        | 0.0278      |
| 0.019-blind | training | F1z   | 0.0486        | 0.0323        | 0.0271      |
| 0.019-blind | all ten  | F1z   | 0.0439        | 0.0307        | 0.0277      |
