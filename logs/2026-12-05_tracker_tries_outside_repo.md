# Tracker tries of 5 December 2026, made outside the repository

This file is not the output of a run of this repository. It is the record of nine explorations that were made on the human side of the project, with an independent prototype, on 5 December 2026, before the repository had a tracker. NOTES.md has the summary.

- The prototype is a second copy of the environment (SPEC.md A1 to A4, A9, A10). It is used to cross-check the repository code and is not part of the repository.
- Explorations 1, 2, 3 and 8 use no paper number. Their numbers come from the generator only.
- Explorations 4, 5, 6, 7 and 9 are tuning tries. Only group 1 numbers were looked at, the low-noise F1 cells of Table 6 (coarse .520, medium .708, fine .753).
- No tracker and no F1 was run in a high-noise cell or outside the flat regime. The rate measurements of explorations 3 and 8 did use the high-noise cells. They are runs of the environment only, on worlds of seeds 1000 to 1039, and exploration 8 made them as fixed-level runs in the flat, R-medium and R-fine regimes. They count how often a bin changes and give no number that the paper reports. No group 2 or group 3 number was compared with anything.
- Explorations 8 and 9 use only the run streams of A10.4 (seed, regime id, condition id), so the repository code has to give their numbers again once it has the tracker. Exploration 3 drew from a stream of its own, and explorations 4 to 7 use its rates. Their numbers are a record and are not expected to come out exactly the same.
- Each part gives the notes of its script first and then the output, unchanged. Where a cell holds three numbers, the order is training / held-out / all ten tasks.
- The file names in the notes (calib_rates.json and so on) are files of the prototype.

## Exploration 1

Notes of the script.

```
Exploration 1 (logged for NOTES.md): structural ceilings of F1, no simulation, no noise.

Question: if a learner found every effect that exists and nothing else, what F1 would it get
against the true direct edges of a task? Uses only the 30 worlds. No Table numbers are used here.

Readings compared:
  truth level: edges between pairs, or between variables
  learner: knows the direct edges only ("direct"), or marks every pair that is downstream ("total")
  empty tasks (no true edge): F1 counted as 0, or as 1 when nothing is learned, or left out
```

Output.

```
tasks: 300, without a true edge among visible variables: 19 (6.3%)
downstream pairs per direct edge, pair level, mean 1.43
truth     learner empty tasks        train     held      all
pair      direct  empty=0            0.927    0.947    0.937
pair      direct  empty=1            1.000    1.000    1.000
pair      direct  empty left out     1.000    1.000    1.000
pair      total   empty=0            0.793    0.826    0.810
pair      total   empty=1            0.847    0.866    0.856
pair      total   empty left out     0.856    0.873    0.865
variable  direct  empty=0            0.927    0.947    0.937
variable  direct  empty=1            1.000    1.000    1.000
variable  direct  empty left out     1.000    1.000    1.000
variable  total   empty=0            0.815    0.845    0.830
variable  total   empty=1            0.869    0.885    0.877
variable  total   empty left out     0.880    0.893    0.886
```

## Exploration 2

Notes of the script.

```
Exploration 2 (for NOTES.md): structure of the 30 worlds, no simulation, no noise, no paper number.

For every task, at the level of pairs:
  D  = true direct edges among the visible pairs (the truth of P10)
  T  = effects among the visible pairs: q is downstream of p in the whole graph, hidden variables included
  R  = T after one pass of "drop (p, q) if some visible r has (p, r) in T and (r, q) in T"
Questions: base rates (for a prior), F1 ceilings of a perfect effect learner with and without the reduction,
how many true edges the reduction removes, how many kept effects are not true edges.
```

Output.

```
tasks 300
candidate ordered pairs of visible pairs, different variables: mean 247.2
base rate of a direct edge  : 0.0139
base rate of an effect      : 0.0190
true edges per task 3.44, effects per task 4.70, reduced effects per task 3.80
true edges removed by the reduction      : 59 of 1032 (5.7%)
effects in T that are not true edges     : 379 of 1411 (26.9%)
effects in R that are not true edges     : 166 of 1139 (14.6%)  (effects through hidden variables only)

perfect learner        both sets empty    train    held     all
direct edges (D)       F1 = 1             1.000   1.000   1.000
direct edges (D)       F1 = 0             0.927   0.947   0.937
all effects (T)        F1 = 1             0.847   0.866   0.856
all effects (T)        F1 = 0             0.793   0.826   0.810
reduced effects (R)    F1 = 1             0.878   0.898   0.888
reduced effects (R)    F1 = 0             0.824   0.858   0.841

tasks with no true edge: 19; of these with no effect either: 14
```

## Exploration 3

Notes of the script.

```
Exploration 3 (for NOTES.md): change rates of the readings, measured on the generator. No paper number.

Protocol: worlds of seeds 1000..1039 (not the seeds of the study), ten tasks, 10 episodes of 100 steps,
uniform random pair, uniform random value, fixed level, given noise sd, both noise models.
For each step and each visible pair q of another variable than the set pair p, q falls in one class:
  child      q is a direct child of p
  indirect   q is downstream of p but not a direct child
  other      q has parents and is not downstream of p
  root       q has no parents (then it is not downstream of anything)
Rate = share of cases in which the level bin of q differs between the reading before and the reading after.
```

Output.

```
model        level     sd |    child indirect    other     root | cases child / indirect / other / root
mechanism    coarse   0.5 |   0.2175   0.1161   0.0374   0.0000 | 75225 / 32871 / 1354682 / 3826222
mechanism    coarse   2.0 |   0.2523   0.1901   0.1464   0.0000 | 74904 / 32335 / 1355938 / 3825823
mechanism    medium   0.5 |   0.4869   0.3026   0.1098   0.0000 | 75247 / 32953 / 1354490 / 3826310
mechanism    medium   2.0 |   0.5302   0.4524   0.3925   0.0000 | 74972 / 32839 / 1354483 / 3826706
mechanism    fine     0.5 |   0.6837   0.5223   0.2503   0.0000 | 74665 / 32855 / 1355347 / 3826133
mechanism    fine     3.0 |   0.7245   0.7026   0.6961   0.0000 | 74889 / 32989 / 1354341 / 3826781
observation  coarse   0.5 |   0.2218   0.1089   0.0327   0.0332 | 74254 / 32563 / 1356025 / 3826158
observation  coarse   2.0 |   0.2468   0.1681   0.1360   0.1395 | 74784 / 32381 / 1355864 / 3825971
observation  medium   0.5 |   0.4849   0.3057   0.0965   0.1009 | 74745 / 33249 / 1355189 / 3825817
observation  medium   2.0 |   0.5317   0.4377   0.3762   0.3938 | 74635 / 33020 / 1354941 / 3826404
observation  fine     0.5 |   0.6869   0.5224   0.2207   0.2358 | 75074 / 32921 / 1354917 / 3826088
observation  fine     3.0 |   0.7589   0.7274   0.7083   0.7217 | 75309 / 32700 / 1354514 / 3826477
seconds 117
```

## Exploration 4

Notes of the script.

```
Exploration 4 (a tuning try, to be logged in NOTES.md): the detection tracker in the flat regime.

Only group 1 numbers are looked at (low-noise F1 cells of Table 6: coarse .520, medium .708, fine .753).
Runs: seeds 0..29, flat regime, fixed level, uniform random pairs, the run streams of A10.4
(so the repository code can repeat these numbers exactly once the tracker exists there).

Tracker: one log-odds number for every ordered pair (p, q) of pairs of different variables, kept for the
whole run (ten tasks). At a step that sets p at level l, for every visible q of another variable:
  changed bin  -> add log(d / f);   same bin -> add log((1 - d) / (1 - f))
with d, f from calib_rates.json (child and other rates of that noise model, level, sd 0.5).
Learned = log-odds above 0, both pairs visible in the current task. Read at the end of each task.
```

Output.

```
noise model mechanism, flat regime, 30 seeds  (24 s)
prior  edges     empty    | coarse  tr / held / all | medium  tr / held / all |          fine       
0.019  effects   F1=1     | 0.853 / 0.889 / 0.871 | 0.897 / 0.895 / 0.896 | 0.882 / 0.883 / 0.883
0.019  effects   F1=0     | 0.793 / 0.849 / 0.821 | 0.830 / 0.855 / 0.842 | 0.816 / 0.843 / 0.829
0.019  reduced   F1=1     | 0.850 / 0.897 / 0.874 | 0.910 / 0.913 / 0.912 | 0.899 / 0.907 / 0.903
0.019  reduced   F1=0     | 0.790 / 0.857 / 0.824 | 0.844 / 0.873 / 0.858 | 0.832 / 0.867 / 0.850
0.5    effects   F1=1     | 0.782 / 0.877 / 0.829 | 0.874 / 0.886 / 0.880 | 0.863 / 0.876 / 0.870
0.5    effects   F1=0     | 0.728 / 0.837 / 0.782 | 0.807 / 0.846 / 0.827 | 0.803 / 0.836 / 0.820
0.5    reduced   F1=1     | 0.775 / 0.886 / 0.831 | 0.893 / 0.909 / 0.901 | 0.883 / 0.901 / 0.892
0.5    reduced   F1=0     | 0.722 / 0.846 / 0.784 | 0.827 / 0.869 / 0.848 | 0.823 / 0.861 / 0.842
   prior 0.019  coarse learned  1123, true 1032, hits  942, precision 0.839, recall 0.913
   prior 0.019  medium learned  1233, true 1032, hits 1007, precision 0.817, recall 0.976
   prior 0.019  fine   learned  1294, true 1032, hits 1015, precision 0.784, recall 0.984
   prior 0.5    coarse learned  1438, true 1032, hits  998, precision 0.694, recall 0.967
   prior 0.5    medium learned  1290, true 1032, hits 1011, precision 0.784, recall 0.980
   prior 0.5    fine   learned  1349, true 1032, hits 1021, precision 0.757, recall 0.989

noise model observation, flat regime, 30 seeds  (25 s)
prior  edges     empty    | coarse  tr / held / all | medium  tr / held / all |          fine       
0.019  effects   F1=1     | 0.721 / 0.856 / 0.789 | 0.870 / 0.880 / 0.875 | 0.885 / 0.882 / 0.884
0.019  effects   F1=0     | 0.675 / 0.823 / 0.749 | 0.810 / 0.847 / 0.828 | 0.825 / 0.842 / 0.834
0.019  reduced   F1=1     | 0.721 / 0.871 / 0.796 | 0.879 / 0.901 / 0.890 | 0.903 / 0.904 / 0.904
0.019  reduced   F1=0     | 0.674 / 0.838 / 0.756 | 0.819 / 0.868 / 0.844 | 0.843 / 0.864 / 0.854
0.5    effects   F1=1     | 0.530 / 0.795 / 0.662 | 0.800 / 0.871 / 0.835 | 0.865 / 0.879 / 0.872
0.5    effects   F1=0     | 0.510 / 0.762 / 0.636 | 0.747 / 0.837 / 0.792 | 0.805 / 0.839 / 0.822
0.5    reduced   F1=1     | 0.532 / 0.805 / 0.668 | 0.813 / 0.895 / 0.854 | 0.886 / 0.904 / 0.895
0.5    reduced   F1=0     | 0.512 / 0.771 / 0.642 | 0.759 / 0.862 / 0.810 | 0.826 / 0.864 / 0.845
   prior 0.019  coarse learned  1440, true 1032, hits  960, precision 0.667, recall 0.930
   prior 0.019  medium learned  1293, true 1032, hits 1014, precision 0.784, recall 0.983
   prior 0.019  fine   learned  1303, true 1032, hits 1023, precision 0.785, recall 0.991
   prior 0.5    coarse learned  2355, true 1032, hits 1001, precision 0.425, recall 0.970
   prior 0.5    medium learned  1443, true 1032, hits 1017, precision 0.705, recall 0.985
   prior 0.5    fine   learned  1349, true 1032, hits 1025, precision 0.760, recall 0.993
```

## Exploration 5

Notes of the script.

```
Exploration 5 (a tuning try, to be logged in NOTES.md): same tracker as exploration 4, but F1 is read
along the task and not only at its end. Flat regime only, group 1 numbers only (.520 / .708 / .753).

F1 readings per task:
  end     the graph after the last step of the task
  curve   mean of F1 over the logged steps of the task, logged after every 10th step (100 logs per task)
  epis    mean of F1 over the ends of the 10 episodes
Edges = all effects with posterior above .5 among the visible pairs. Both sets empty counts as F1 = 1 or 0.
```

Output.

```
noise model mechanism, flat regime, 30 seeds, all effects as edges (30 s). Cells: training / held-out / all
prior   F1     empty  | coarse                | medium                | fine                 
0.0139  end    F1=1   | 0.844 / 0.894 / 0.869 | 0.897 / 0.895 / 0.896 | 0.881 / 0.883 / 0.882
0.0139  end    F1=0   | 0.784 / 0.854 / 0.819 | 0.830 / 0.855 / 0.842 | 0.814 / 0.843 / 0.829
0.0139  curve  F1=1   | 0.733 / 0.883 / 0.808 | 0.815 / 0.892 / 0.854 | 0.802 / 0.877 / 0.839
0.0139  curve  F1=0   | 0.669 / 0.841 / 0.755 | 0.750 / 0.852 / 0.801 | 0.743 / 0.835 / 0.789
0.0139  epis   F1=1   | 0.750 / 0.884 / 0.817 | 0.833 / 0.893 / 0.863 | 0.819 / 0.879 / 0.849
0.0139  epis   F1=0   | 0.688 / 0.843 / 0.766 | 0.768 / 0.853 / 0.811 | 0.760 / 0.837 / 0.798
0.019   end    F1=1   | 0.853 / 0.889 / 0.871 | 0.897 / 0.895 / 0.896 | 0.882 / 0.883 / 0.883
0.019   end    F1=0   | 0.793 / 0.849 / 0.821 | 0.830 / 0.855 / 0.842 | 0.816 / 0.843 / 0.829
0.019   curve  F1=1   | 0.737 / 0.883 / 0.810 | 0.814 / 0.892 / 0.853 | 0.807 / 0.877 / 0.842
0.019   curve  F1=0   | 0.674 / 0.841 / 0.758 | 0.751 / 0.851 / 0.801 | 0.748 / 0.835 / 0.792
0.019   epis   F1=1   | 0.754 / 0.884 / 0.819 | 0.831 / 0.892 / 0.862 | 0.823 / 0.879 / 0.851
0.019   epis   F1=0   | 0.693 / 0.842 / 0.767 | 0.769 / 0.852 / 0.811 | 0.765 / 0.837 / 0.801
0.125   end    F1=1   | 0.837 / 0.880 / 0.859 | 0.887 / 0.887 / 0.887 | 0.871 / 0.877 / 0.874
0.125   end    F1=0   | 0.777 / 0.840 / 0.809 | 0.821 / 0.847 / 0.834 | 0.811 / 0.837 / 0.824
0.125   curve  F1=1   | 0.726 / 0.876 / 0.801 | 0.808 / 0.886 / 0.847 | 0.804 / 0.871 / 0.837
0.125   curve  F1=0   | 0.675 / 0.835 / 0.755 | 0.749 / 0.846 / 0.797 | 0.752 / 0.830 / 0.791
0.125   epis   F1=1   | 0.740 / 0.878 / 0.809 | 0.823 / 0.888 / 0.855 | 0.822 / 0.872 / 0.847
0.125   epis   F1=0   | 0.690 / 0.836 / 0.763 | 0.764 / 0.848 / 0.806 | 0.769 / 0.832 / 0.800
0.25    end    F1=1   | 0.816 / 0.884 / 0.850 | 0.886 / 0.887 / 0.886 | 0.870 / 0.877 / 0.873
0.25    end    F1=0   | 0.763 / 0.844 / 0.803 | 0.820 / 0.847 / 0.833 | 0.810 / 0.837 / 0.823
0.25    curve  F1=1   | 0.693 / 0.865 / 0.779 | 0.790 / 0.881 / 0.835 | 0.788 / 0.867 / 0.827
0.25    curve  F1=0   | 0.652 / 0.824 / 0.738 | 0.735 / 0.841 / 0.788 | 0.740 / 0.827 / 0.783
0.25    epis   F1=1   | 0.707 / 0.867 / 0.787 | 0.806 / 0.883 / 0.844 | 0.808 / 0.868 / 0.838
0.25    epis   F1=0   | 0.665 / 0.826 / 0.746 | 0.751 / 0.843 / 0.797 | 0.758 / 0.828 / 0.793
0.5     end    F1=1   | 0.782 / 0.877 / 0.829 | 0.874 / 0.886 / 0.880 | 0.863 / 0.876 / 0.870
0.5     end    F1=0   | 0.728 / 0.837 / 0.782 | 0.807 / 0.846 / 0.827 | 0.803 / 0.836 / 0.820
0.5     curve  F1=1   | 0.637 / 0.844 / 0.741 | 0.756 / 0.873 / 0.815 | 0.758 / 0.859 / 0.809
0.5     curve  F1=0   | 0.605 / 0.804 / 0.704 | 0.705 / 0.833 / 0.769 | 0.713 / 0.819 / 0.766
0.5     epis   F1=1   | 0.651 / 0.848 / 0.749 | 0.775 / 0.876 / 0.825 | 0.779 / 0.862 / 0.820
0.5     epis   F1=0   | 0.618 / 0.808 / 0.713 | 0.722 / 0.836 / 0.779 | 0.732 / 0.822 / 0.777

noise model observation, flat regime, 30 seeds, all effects as edges (29 s). Cells: training / held-out / all
prior   F1     empty  | coarse                | medium                | fine                 
0.0139  end    F1=1   | 0.728 / 0.861 / 0.794 | 0.873 / 0.880 / 0.876 | 0.886 / 0.882 / 0.884
0.0139  end    F1=0   | 0.681 / 0.827 / 0.754 | 0.813 / 0.847 / 0.830 | 0.826 / 0.842 / 0.834
0.0139  curve  F1=1   | 0.608 / 0.835 / 0.721 | 0.788 / 0.871 / 0.829 | 0.808 / 0.873 / 0.841
0.0139  curve  F1=0   | 0.573 / 0.804 / 0.688 | 0.729 / 0.836 / 0.782 | 0.749 / 0.833 / 0.791
0.0139  epis   F1=1   | 0.625 / 0.838 / 0.731 | 0.805 / 0.871 / 0.838 | 0.826 / 0.874 / 0.850
0.0139  epis   F1=0   | 0.591 / 0.807 / 0.699 | 0.747 / 0.837 / 0.792 | 0.766 / 0.834 / 0.800
0.019   end    F1=1   | 0.721 / 0.856 / 0.789 | 0.870 / 0.880 / 0.875 | 0.885 / 0.882 / 0.884
0.019   end    F1=0   | 0.675 / 0.823 / 0.749 | 0.810 / 0.847 / 0.828 | 0.825 / 0.842 / 0.834
0.019   curve  F1=1   | 0.599 / 0.829 / 0.714 | 0.780 / 0.868 / 0.824 | 0.807 / 0.873 / 0.840
0.019   curve  F1=0   | 0.565 / 0.799 / 0.682 | 0.723 / 0.834 / 0.778 | 0.748 / 0.833 / 0.791
0.019   epis   F1=1   | 0.617 / 0.833 / 0.725 | 0.799 / 0.870 / 0.834 | 0.824 / 0.874 / 0.849
0.019   epis   F1=0   | 0.584 / 0.803 / 0.693 | 0.741 / 0.836 / 0.788 | 0.764 / 0.834 / 0.799
0.125   end    F1=1   | 0.626 / 0.834 / 0.730 | 0.841 / 0.875 / 0.858 | 0.873 / 0.880 / 0.877
0.125   end    F1=0   | 0.600 / 0.800 / 0.700 | 0.788 / 0.841 / 0.815 | 0.813 / 0.840 / 0.827
0.125   curve  F1=1   | 0.502 / 0.782 / 0.642 | 0.702 / 0.854 / 0.778 | 0.760 / 0.863 / 0.811
0.125   curve  F1=0   | 0.482 / 0.755 / 0.618 | 0.658 / 0.820 / 0.739 | 0.712 / 0.823 / 0.768
0.125   epis   F1=1   | 0.517 / 0.789 / 0.653 | 0.722 / 0.858 / 0.790 | 0.783 / 0.865 / 0.824
0.125   epis   F1=0   | 0.497 / 0.761 / 0.629 | 0.676 / 0.824 / 0.750 | 0.732 / 0.825 / 0.779
0.25    end    F1=1   | 0.588 / 0.816 / 0.702 | 0.820 / 0.873 / 0.846 | 0.869 / 0.879 / 0.874
0.25    end    F1=0   | 0.562 / 0.782 / 0.672 | 0.766 / 0.840 / 0.803 | 0.809 / 0.839 / 0.824
0.25    curve  F1=1   | 0.444 / 0.752 / 0.598 | 0.659 / 0.844 / 0.752 | 0.714 / 0.851 / 0.783
0.25    curve  F1=0   | 0.430 / 0.727 / 0.578 | 0.619 / 0.811 / 0.715 | 0.672 / 0.812 / 0.742
0.25    epis   F1=1   | 0.462 / 0.760 / 0.611 | 0.682 / 0.848 / 0.765 | 0.744 / 0.857 / 0.800
0.25    epis   F1=0   | 0.445 / 0.734 / 0.590 | 0.640 / 0.815 / 0.728 | 0.696 / 0.818 / 0.757
0.5     end    F1=1   | 0.530 / 0.795 / 0.662 | 0.800 / 0.871 / 0.835 | 0.865 / 0.879 / 0.872
0.5     end    F1=0   | 0.510 / 0.762 / 0.636 | 0.747 / 0.837 / 0.792 | 0.805 / 0.839 / 0.822
0.5     curve  F1=1   | 0.368 / 0.705 / 0.536 | 0.593 / 0.828 / 0.710 | 0.665 / 0.837 / 0.751
0.5     curve  F1=0   | 0.359 / 0.682 / 0.520 | 0.560 / 0.794 / 0.677 | 0.626 / 0.798 / 0.712
0.5     epis   F1=1   | 0.382 / 0.713 / 0.547 | 0.618 / 0.833 / 0.726 | 0.695 / 0.844 / 0.770
0.5     epis   F1=0   | 0.372 / 0.690 / 0.531 | 0.584 / 0.800 / 0.692 | 0.652 / 0.805 / 0.728
```

## Exploration 6

Notes of the script.

```
Exploration 6 (a tuning try, to be logged in NOTES.md): as exploration 5, with the false-change rate f
measured over all visible pairs that are not downstream of the set pair (pairs without parents included),
instead of only pairs that have parents. Under the "observation" noise model the two are almost equal.
Under the "mechanism" model pairs without parents never change, so the pooled f is much smaller.
Flat regime only, group 1 numbers only (.520 / .708 / .753).
```

Output.

```
noise model mechanism, pooled f = 0.0098 / 0.0287 / 0.0655 (29 s). Cells: training / held-out / all
prior   F1     empty  | coarse                | medium                | fine                 
0.0139  end    F1=1   | 0.667 / 0.742 / 0.705 | 0.706 / 0.793 / 0.750 | 0.561 / 0.651 / 0.606
0.0139  end    F1=0   | 0.634 / 0.702 / 0.668 | 0.673 / 0.767 / 0.720 | 0.535 / 0.637 / 0.586
0.0139  curve  F1=1   | 0.598 / 0.719 / 0.659 | 0.649 / 0.775 / 0.712 | 0.521 / 0.630 / 0.575
0.0139  curve  F1=0   | 0.577 / 0.686 / 0.631 | 0.616 / 0.744 / 0.680 | 0.496 / 0.612 / 0.554
0.019   end    F1=1   | 0.645 / 0.738 / 0.692 | 0.701 / 0.790 / 0.745 | 0.555 / 0.648 / 0.602
0.019   end    F1=0   | 0.625 / 0.698 / 0.662 | 0.668 / 0.763 / 0.715 | 0.528 / 0.635 / 0.582
0.019   curve  F1=1   | 0.588 / 0.712 / 0.650 | 0.641 / 0.771 / 0.706 | 0.510 / 0.626 / 0.568
0.019   curve  F1=0   | 0.568 / 0.679 / 0.623 | 0.610 / 0.741 / 0.675 | 0.487 / 0.608 / 0.547
0.125   end    F1=1   | 0.576 / 0.700 / 0.638 | 0.656 / 0.772 / 0.714 | 0.522 / 0.628 / 0.575
0.125   end    F1=0   | 0.563 / 0.660 / 0.611 | 0.629 / 0.745 / 0.687 | 0.495 / 0.614 / 0.555
0.125   curve  F1=1   | 0.513 / 0.658 / 0.585 | 0.582 / 0.744 / 0.663 | 0.452 / 0.593 / 0.523
0.125   curve  F1=0   | 0.501 / 0.627 / 0.564 | 0.555 / 0.714 / 0.635 | 0.433 / 0.578 / 0.506
0.25    end    F1=1   | 0.549 / 0.679 / 0.614 | 0.635 / 0.763 / 0.699 | 0.505 / 0.618 / 0.562
0.25    end    F1=0   | 0.535 / 0.639 / 0.587 | 0.608 / 0.736 / 0.672 | 0.478 / 0.605 / 0.542
0.25    curve  F1=1   | 0.476 / 0.630 / 0.553 | 0.553 / 0.731 / 0.642 | 0.429 / 0.579 / 0.504
0.25    curve  F1=0   | 0.466 / 0.602 / 0.534 | 0.528 / 0.703 / 0.615 | 0.412 / 0.566 / 0.489
0.5     end    F1=1   | 0.503 / 0.641 / 0.572 | 0.617 / 0.754 / 0.686 | 0.475 / 0.610 / 0.543
0.5     end    F1=0   | 0.490 / 0.607 / 0.549 | 0.591 / 0.728 / 0.659 | 0.455 / 0.597 / 0.526
0.5     curve  F1=1   | 0.427 / 0.592 / 0.509 | 0.518 / 0.714 / 0.616 | 0.399 / 0.562 / 0.480
0.5     curve  F1=0   | 0.418 / 0.566 / 0.492 | 0.495 / 0.687 / 0.591 | 0.383 / 0.550 / 0.466

noise model observation, pooled f = 0.0330 / 0.0998 / 0.2318 (29 s). Cells: training / held-out / all
prior   F1     empty  | coarse                | medium                | fine                 
0.0139  end    F1=1   | 0.735 / 0.861 / 0.798 | 0.876 / 0.880 / 0.878 | 0.887 / 0.880 / 0.883
0.0139  end    F1=0   | 0.688 / 0.827 / 0.758 | 0.816 / 0.847 / 0.832 | 0.827 / 0.840 / 0.833
0.0139  curve  F1=1   | 0.610 / 0.837 / 0.723 | 0.793 / 0.873 / 0.833 | 0.811 / 0.876 / 0.843
0.0139  curve  F1=0   | 0.575 / 0.806 / 0.690 | 0.732 / 0.837 / 0.785 | 0.750 / 0.835 / 0.793
0.019   end    F1=1   | 0.721 / 0.856 / 0.789 | 0.873 / 0.880 / 0.877 | 0.887 / 0.880 / 0.883
0.019   end    F1=0   | 0.674 / 0.823 / 0.749 | 0.813 / 0.847 / 0.830 | 0.827 / 0.840 / 0.833
0.019   curve  F1=1   | 0.602 / 0.831 / 0.716 | 0.787 / 0.870 / 0.829 | 0.810 / 0.875 / 0.843
0.019   curve  F1=0   | 0.568 / 0.800 / 0.684 | 0.727 / 0.836 / 0.782 | 0.751 / 0.835 / 0.793
0.125   end    F1=1   | 0.629 / 0.836 / 0.732 | 0.845 / 0.878 / 0.861 | 0.879 / 0.881 / 0.880
0.125   end    F1=0   | 0.602 / 0.803 / 0.702 | 0.792 / 0.844 / 0.818 | 0.819 / 0.841 / 0.830
0.125   curve  F1=1   | 0.505 / 0.784 / 0.645 | 0.710 / 0.855 / 0.783 | 0.772 / 0.865 / 0.819
0.125   curve  F1=0   | 0.485 / 0.757 / 0.621 | 0.664 / 0.822 / 0.743 | 0.722 / 0.825 / 0.774
0.25    end    F1=1   | 0.589 / 0.818 / 0.704 | 0.826 / 0.875 / 0.850 | 0.874 / 0.881 / 0.877
0.25    end    F1=0   | 0.563 / 0.784 / 0.674 | 0.772 / 0.842 / 0.807 | 0.814 / 0.841 / 0.827
0.25    curve  F1=1   | 0.445 / 0.754 / 0.600 | 0.666 / 0.846 / 0.756 | 0.733 / 0.858 / 0.795
0.25    curve  F1=0   | 0.431 / 0.728 / 0.579 | 0.625 / 0.813 / 0.719 | 0.688 / 0.818 / 0.753
0.5     end    F1=1   | 0.534 / 0.796 / 0.665 | 0.808 / 0.872 / 0.840 | 0.866 / 0.879 / 0.873
0.5     end    F1=0   | 0.514 / 0.763 / 0.638 | 0.754 / 0.839 / 0.797 | 0.806 / 0.839 / 0.823
0.5     curve  F1=1   | 0.370 / 0.708 / 0.539 | 0.602 / 0.829 / 0.716 | 0.673 / 0.840 / 0.757
0.5     curve  F1=0   | 0.361 / 0.685 / 0.523 | 0.567 / 0.796 / 0.682 | 0.634 / 0.801 / 0.717
```

## Exploration 7

Notes of the script.

```
Exploration 7 (a tuning try, to be logged in NOTES.md): as exploration 6, but F1 is logged after every step
(1,000 logs per task) and not after every 10th step. As in exploration 6, the false-change rate f is measured
over all visible pairs that are not downstream of the set pair (pairs without parents included).
Flat regime only, group 1 numbers only (.520 / .708 / .753).
```

Output.

```
noise model mechanism, pooled f = 0.0098 / 0.0287 / 0.0655 (52 s). Cells: training / held-out / all
prior   F1     empty  | coarse                | medium                | fine                 
0.0139  end    F1=1   | 0.667 / 0.742 / 0.705 | 0.706 / 0.793 / 0.750 | 0.561 / 0.651 / 0.606
0.0139  end    F1=0   | 0.634 / 0.702 / 0.668 | 0.673 / 0.767 / 0.720 | 0.535 / 0.637 / 0.586
0.0139  curve  F1=1   | 0.597 / 0.719 / 0.658 | 0.648 / 0.775 / 0.711 | 0.520 / 0.629 / 0.574
0.0139  curve  F1=0   | 0.575 / 0.685 / 0.630 | 0.615 / 0.744 / 0.679 | 0.495 / 0.611 / 0.553
0.019   end    F1=1   | 0.645 / 0.738 / 0.692 | 0.701 / 0.790 / 0.745 | 0.555 / 0.648 / 0.602
0.019   end    F1=0   | 0.625 / 0.698 / 0.662 | 0.668 / 0.763 / 0.715 | 0.528 / 0.635 / 0.582
0.019   curve  F1=1   | 0.587 / 0.711 / 0.649 | 0.640 / 0.771 / 0.706 | 0.509 / 0.625 / 0.567
0.019   curve  F1=0   | 0.567 / 0.678 / 0.623 | 0.608 / 0.740 / 0.674 | 0.486 / 0.608 / 0.547
0.125   end    F1=1   | 0.576 / 0.700 / 0.638 | 0.656 / 0.772 / 0.714 | 0.522 / 0.628 / 0.575
0.125   end    F1=0   | 0.563 / 0.660 / 0.611 | 0.629 / 0.745 / 0.687 | 0.495 / 0.614 / 0.555
0.125   curve  F1=1   | 0.512 / 0.657 / 0.585 | 0.581 / 0.743 / 0.662 | 0.451 / 0.593 / 0.522
0.125   curve  F1=0   | 0.500 / 0.627 / 0.563 | 0.554 / 0.714 / 0.634 | 0.432 / 0.578 / 0.505
0.25    end    F1=1   | 0.549 / 0.679 / 0.614 | 0.635 / 0.763 / 0.699 | 0.505 / 0.618 / 0.562
0.25    end    F1=0   | 0.535 / 0.639 / 0.587 | 0.608 / 0.736 / 0.672 | 0.478 / 0.605 / 0.542
0.25    curve  F1=1   | 0.475 / 0.630 / 0.553 | 0.552 / 0.731 / 0.642 | 0.428 / 0.579 / 0.504
0.25    curve  F1=0   | 0.465 / 0.602 / 0.533 | 0.527 / 0.702 / 0.615 | 0.411 / 0.566 / 0.488
0.5     end    F1=1   | 0.503 / 0.641 / 0.572 | 0.617 / 0.754 / 0.686 | 0.475 / 0.610 / 0.543
0.5     end    F1=0   | 0.490 / 0.607 / 0.549 | 0.591 / 0.728 / 0.659 | 0.455 / 0.597 / 0.526
0.5     curve  F1=1   | 0.426 / 0.591 / 0.509 | 0.517 / 0.714 / 0.616 | 0.398 / 0.561 / 0.480
0.5     curve  F1=0   | 0.417 / 0.566 / 0.491 | 0.494 / 0.686 / 0.590 | 0.382 / 0.550 / 0.466

noise model observation, pooled f = 0.0330 / 0.0998 / 0.2318 (51 s). Cells: training / held-out / all
prior   F1     empty  | coarse                | medium                | fine                 
0.0139  end    F1=1   | 0.735 / 0.861 / 0.798 | 0.876 / 0.880 / 0.878 | 0.887 / 0.880 / 0.883
0.0139  end    F1=0   | 0.688 / 0.827 / 0.758 | 0.816 / 0.847 / 0.832 | 0.827 / 0.840 / 0.833
0.0139  curve  F1=1   | 0.608 / 0.836 / 0.722 | 0.791 / 0.873 / 0.832 | 0.810 / 0.875 / 0.842
0.0139  curve  F1=0   | 0.573 / 0.805 / 0.689 | 0.730 / 0.837 / 0.783 | 0.749 / 0.835 / 0.792
0.019   end    F1=1   | 0.721 / 0.856 / 0.789 | 0.873 / 0.880 / 0.877 | 0.887 / 0.880 / 0.883
0.019   end    F1=0   | 0.674 / 0.823 / 0.749 | 0.813 / 0.847 / 0.830 | 0.827 / 0.840 / 0.833
0.019   curve  F1=1   | 0.600 / 0.830 / 0.715 | 0.785 / 0.870 / 0.828 | 0.809 / 0.875 / 0.842
0.019   curve  F1=0   | 0.566 / 0.800 / 0.683 | 0.726 / 0.836 / 0.781 | 0.749 / 0.835 / 0.792
0.125   end    F1=1   | 0.629 / 0.836 / 0.732 | 0.845 / 0.878 / 0.861 | 0.879 / 0.881 / 0.880
0.125   end    F1=0   | 0.602 / 0.803 / 0.702 | 0.792 / 0.844 / 0.818 | 0.819 / 0.841 / 0.830
0.125   curve  F1=1   | 0.504 / 0.784 / 0.644 | 0.709 / 0.855 / 0.782 | 0.770 / 0.865 / 0.818
0.125   curve  F1=0   | 0.484 / 0.756 / 0.620 | 0.663 / 0.822 / 0.742 | 0.720 / 0.825 / 0.773
0.25    end    F1=1   | 0.589 / 0.818 / 0.704 | 0.826 / 0.875 / 0.850 | 0.874 / 0.881 / 0.877
0.25    end    F1=0   | 0.563 / 0.784 / 0.674 | 0.772 / 0.842 / 0.807 | 0.814 / 0.841 / 0.827
0.25    curve  F1=1   | 0.444 / 0.753 / 0.599 | 0.664 / 0.846 / 0.755 | 0.731 / 0.857 / 0.794
0.25    curve  F1=0   | 0.429 / 0.728 / 0.579 | 0.624 / 0.812 / 0.718 | 0.686 / 0.818 / 0.752
0.5     end    F1=1   | 0.534 / 0.796 / 0.665 | 0.808 / 0.872 / 0.840 | 0.866 / 0.879 / 0.873
0.5     end    F1=0   | 0.514 / 0.763 / 0.638 | 0.754 / 0.839 / 0.797 | 0.806 / 0.839 / 0.823
0.5     curve  F1=1   | 0.369 / 0.707 / 0.538 | 0.600 / 0.829 / 0.715 | 0.671 / 0.840 / 0.755
0.5     curve  F1=0   | 0.360 / 0.684 / 0.522 | 0.566 / 0.796 / 0.681 | 0.632 / 0.801 / 0.716
```

## Exploration 8

Notes of the script.

```
Exploration 8 (for NOTES.md): change rates with the protocol proposed for SPEC.md. No paper number.

Protocol. Worlds of seeds 1000..1039 (not the seeds of the study). For each cell (level, noise) one fixed-level
run per world with uniform random pairs, in a regime that holds that cell:
  noise 0.5 at coarse, medium, fine -> regime flat;  coarse 2.0 and fine 3.0 -> R-medium;  medium 2.0 -> R-fine.
The runs are plain runs of A10.4 (run streams of seed, regime id, condition id), ten tasks, 10,000 steps.
At every step, for every visible pair q of another variable than the set pair p:
  d counts q when q is a direct child of p;  f counts q when q is not downstream of p.
Rate = share of counted cases in which the bin of q differs between the reading before and the reading after.
```

Output.

```
model        level     sd regime    | d                      f                      | cases d / f
observation  coarse   0.5 flat      | 0.21827809635316187    0.033235818592085804   | 75161 / 5181097
observation  medium   0.5 flat      | 0.4862645067375366     0.09934385879117094    | 74879 / 5181659
observation  fine     0.5 flat      | 0.6853978944005963     0.23175757327765825    | 75133 / 5181013
observation  coarse   2.0 R-medium  | 0.24702751370389006    0.1383475912385933     | 75526 / 5180401
observation  medium   2.0 R-fine    | 0.5324995313211388     0.388523586286649      | 74678 / 5181549
observation  fine     3.0 R-medium  | 0.7597372251078205     0.7187863011419704     | 74893 / 5181483
mechanism    coarse   0.5 flat      | 0.21654847593831908    0.00967227596781145    | 75161 / 5181097
mechanism    medium   0.5 flat      | 0.4888954179409447     0.02862287927476509    | 74879 / 5181659
mechanism    fine     0.5 flat      | 0.6855842306310144     0.06558678775752927    | 75133 / 5181013
mechanism    coarse   2.0 R-medium  | 0.24878849667664116    0.038240089908097845   | 75526 / 5180401
mechanism    medium   2.0 R-fine    | 0.527812742708696      0.10249464011630499    | 74678 / 5181549
mechanism    fine     3.0 R-medium  | 0.7260091063250237     0.18162908186710253    | 74893 / 5181483
seconds 147
```

## Exploration 9

Notes of the script.

```
Exploration 9 (a tuning try, to be logged in NOTES.md): the proposed reading with the rates of exploration 8.

Flat regime, seeds 0..29, fixed level, uniform random pairs, run streams of A10.4. Group 1 numbers only.
Tracker: log-odds 0 at the start (prior .5) for every ordered pair of pairs of different variables, kept for
the whole run. Step that sets p at level l: every visible q of another variable adds log(d/f) if its bin
changed and log((1-d)/(1-f)) if not (d, f of the noise model, level l, noise 0.5). Learned = log-odds above 0,
both pairs visible in the current task. F1 after every step against the true edges among the visible pairs;
both sets empty counts as 1 (also shown: as 0). Task value = mean over its 1,000 steps (also shown: last step).
```

Output.

```
noise model observation, flat regime, prior .5, rates of exploration 8 (39 s). Cells: training / held-out / all
task value             both empty  | coarse                | medium                | fine                 
mean over the steps    F1 = 1      | 0.364 / 0.700 / 0.532 | 0.600 / 0.829 / 0.715 | 0.669 / 0.839 / 0.754
mean over the steps    F1 = 0      | 0.356 / 0.677 / 0.516 | 0.566 / 0.796 / 0.681 | 0.630 / 0.800 / 0.715
last step              F1 = 1      | 0.527 / 0.793 / 0.660 | 0.808 / 0.872 / 0.840 | 0.865 / 0.879 / 0.872
last step              F1 = 0      | 0.507 / 0.760 / 0.633 | 0.754 / 0.839 / 0.797 | 0.805 / 0.839 / 0.822
   coarse all tasks: mean 0.5319, SEM over 300 tasks 0.0155, SEM over 30 seed means 0.0155; at the last step: learned 2376, true 1032, hits 1001
   medium all tasks: mean 0.7147, SEM over 300 tasks 0.0133, SEM over 30 seed means 0.0159; at the last step: learned 1421, true 1032, hits 1017
   fine   all tasks: mean 0.7541, SEM over 300 tasks 0.0114, SEM over 30 seed means 0.0140; at the last step: learned 1343, true 1032, hits 1024

noise model mechanism, flat regime, prior .5, rates of exploration 8 (36 s). Cells: training / held-out / all
task value             both empty  | coarse                | medium                | fine                 
mean over the steps    F1 = 1      | 0.423 / 0.585 / 0.504 | 0.520 / 0.717 / 0.618 | 0.400 / 0.567 / 0.483
mean over the steps    F1 = 0      | 0.414 / 0.560 / 0.487 | 0.497 / 0.689 / 0.593 | 0.384 / 0.554 / 0.469
last step              F1 = 1      | 0.499 / 0.634 / 0.567 | 0.619 / 0.755 / 0.687 | 0.478 / 0.614 / 0.546
last step              F1 = 0      | 0.486 / 0.601 / 0.543 | 0.593 / 0.728 / 0.660 | 0.458 / 0.601 / 0.530
   coarse all tasks: mean 0.5042, SEM over 300 tasks 0.0135, SEM over 30 seed means 0.0195; at the last step: learned 2972, true 1032, hits 1023
   medium all tasks: mean 0.6184, SEM over 300 tasks 0.0142, SEM over 30 seed means 0.0204; at the last step: learned 2173, true 1032, hits 1026
   fine   all tasks: mean 0.4834, SEM over 300 tasks 0.0142, SEM over 30 seed means 0.0243; at the last step: learned 3427, true 1032, hits 1032

reference, observation, fixed-medium, seed 0, task values (mean over the steps, both empty = 1):
0.411790 0.385777 0.755562 0.653117 0.795374 0.968571 1.000000 1.000000 1.000000 1.000000
```

## Exploration 10

Added on 5 December 2026 after the second look (see NOTES.md). The header of this file counts nine explorations. This is the tenth. It is a tuning try and a diagnostic. It uses only the run streams of A10.4 and the rates of exploration 8, so the repository code has to give its numbers again once it has the tracker. Trailing spaces of the output lines were removed.

Notes of the script.

```
Exploration 10 (a tuning try and a diagnostic, to be logged in NOTES.md). Flat regime, group 1 numbers only.

Why. After the record was stored, the columns for the training tasks alone and the held-out tasks alone were
scanned too (before, only the all-ten-tasks column had been scanned for fits). In exploration 7 the row
"observation, start belief .125, mean over every step" is within .02 of the three group 1 cells on the training
tasks alone. This exploration repeats that row with the rates of exploration 8, next to the row of exploration 9.

Setup as in exploration 9: seeds 0..29, flat regime, fixed level, uniform random pairs, run streams of A10.4,
observation noise model, rates of exploration 8, F1 after every step, task value = mean over its 1,000 steps.
Start beliefs: .5 and .125. Both sets empty counts as F1 = 1 (also shown: as 0).

Diagnostic, not a candidate setting: the same runs with all beliefs set back to the start belief at the start
of every task. P11 says beliefs are carried across tasks, so this reading is not on the table. It only tests the
statement that held-out tasks score higher because beliefs are carried.
```

Output.

```
observation model, flat regime, rates of exploration 8. Cells: training / held-out / all
start   beliefs   task value           both empty | coarse                | medium                | fine
0.5     carried   mean over the steps  F1 = 1     | 0.364 / 0.700 / 0.532 | 0.600 / 0.829 / 0.715 | 0.669 / 0.839 / 0.754
0.5     carried   mean over the steps  F1 = 0     | 0.356 / 0.677 / 0.516 | 0.566 / 0.796 / 0.681 | 0.630 / 0.800 / 0.715
0.5     carried   last step            F1 = 1     | 0.527 / 0.793 / 0.660 | 0.808 / 0.872 / 0.840 | 0.865 / 0.879 / 0.872
0.5     carried   last step            F1 = 0     | 0.507 / 0.760 / 0.633 | 0.754 / 0.839 / 0.797 | 0.805 / 0.839 / 0.822
        start 0.5 coarse mean over the steps, F1 = 1: training 0.3640 (SEM 0.0159 over 150), held-out 0.6998 (SEM 0.0184 over 150)
        start 0.5 medium mean over the steps, F1 = 1: training 0.6003 (SEM 0.0166 over 150), held-out 0.8290 (SEM 0.0161 over 150)
        start 0.5 fine   mean over the steps, F1 = 1: training 0.6690 (SEM 0.0138 over 150), held-out 0.8393 (SEM 0.0152 over 150)
0.125   carried   mean over the steps  F1 = 1     | 0.500 / 0.780 / 0.640 | 0.710 / 0.855 / 0.783 | 0.769 / 0.865 / 0.817
0.125   carried   mean over the steps  F1 = 0     | 0.480 / 0.753 / 0.616 | 0.664 / 0.822 / 0.743 | 0.720 / 0.825 / 0.772
0.125   carried   last step            F1 = 1     | 0.624 / 0.833 / 0.728 | 0.845 / 0.878 / 0.861 | 0.879 / 0.881 / 0.880
0.125   carried   last step            F1 = 0     | 0.597 / 0.800 / 0.698 | 0.792 / 0.844 / 0.818 | 0.819 / 0.841 / 0.830
        start 0.125 coarse mean over the steps, F1 = 1: training 0.5003 (SEM 0.0173 over 150), held-out 0.7796 (SEM 0.0169 over 150)
        start 0.125 medium mean over the steps, F1 = 1: training 0.7097 (SEM 0.0152 over 150), held-out 0.8554 (SEM 0.0154 over 150)
        start 0.125 fine   mean over the steps, F1 = 1: training 0.7693 (SEM 0.0130 over 150), held-out 0.8653 (SEM 0.0147 over 150)
0.5     reset     mean over the steps  F1 = 1     | 0.256 / 0.275 / 0.265 | 0.479 / 0.512 / 0.495 | 0.581 / 0.597 / 0.589
0.5     reset     mean over the steps  F1 = 0     | 0.250 / 0.271 / 0.260 | 0.457 / 0.497 / 0.477 | 0.547 / 0.576 / 0.561
0.5     reset     last step            F1 = 1     | 0.422 / 0.463 / 0.442 | 0.770 / 0.789 / 0.780 | 0.854 / 0.869 / 0.861
0.5     reset     last step            F1 = 0     | 0.402 / 0.449 / 0.426 | 0.724 / 0.769 / 0.746 | 0.800 / 0.829 / 0.815
0.125   reset     mean over the steps  F1 = 1     | 0.378 / 0.405 / 0.391 | 0.599 / 0.624 / 0.612 | 0.693 / 0.704 / 0.699
0.125   reset     mean over the steps  F1 = 0     | 0.364 / 0.393 / 0.378 | 0.567 / 0.605 / 0.586 | 0.652 / 0.677 / 0.664
0.125   reset     last step            F1 = 1     | 0.538 / 0.587 / 0.562 | 0.828 / 0.840 / 0.834 | 0.878 / 0.877 / 0.877
0.125   reset     last step            F1 = 0     | 0.511 / 0.560 / 0.536 | 0.775 / 0.813 / 0.794 | 0.818 / 0.837 / 0.827
by task place, start .125, carried, mean over the steps, F1 = 1 (tasks 1 to 10):
  coarse 0.381 0.404 0.504 0.577 0.634 0.740 0.751 0.756 0.815 0.835
  medium 0.602 0.617 0.717 0.795 0.818 0.839 0.841 0.855 0.863 0.881
  fine   0.682 0.696 0.796 0.817 0.855 0.876 0.833 0.870 0.873 0.874
by task place, start .5, carried, mean over the steps, F1 = 1 (tasks 1 to 10):
  coarse 0.274 0.273 0.360 0.428 0.485 0.619 0.679 0.663 0.759 0.778
  medium 0.477 0.495 0.604 0.696 0.729 0.793 0.812 0.816 0.854 0.871
  fine   0.573 0.574 0.692 0.730 0.776 0.823 0.808 0.835 0.864 0.866
seconds 128
```
