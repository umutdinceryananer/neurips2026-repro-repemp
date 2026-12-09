"""The verdict rule of the main comparison (NOTES.md, section "Verdict rule").

Combinations. A combination is one of the two RepEmp conditions (reading
"width" or "half" of A6.5) with one of the six tracker variants, so there are
12. Each is compared with InfoGain of the same variant, in R-medium, on the
held-out tasks.

Criteria. criterion_a is the gap (a), criterion_b the share of medium (b).
(c) is whether the variant passed gate G2 (g2_results). The claim holds in our
runs for a combination when (a) and (b) hold.

Verdict. verdict reads it from the criteria of the 12 combinations, and from
whether the authors have confirmed A5 and A6 as their method.

Side views. paired_test is the paired test per seed, relative_deviation the
deviation from a number of the paper.

Reading the files. read_runs reads results/level_rules_<regime>.csv and
refuses a file that is not complete, so that no verdict comes from part of
the runs.

The claim numbers are used here only to judge the result. No setting is
chosen with them (CLAUDE.md rule 2, NOTES.md "Verdict rule").
"""

import csv
import math
from typing import NamedTuple

from repro_wu.beliefs import VARIANTS, variant_name
from repro_wu.checks import known_name
from repro_wu.f1 import TaskValues
from repro_wu.gates import NAMES, READINGS, g1, g2, high_cell
from repro_wu.levels import LEVELS
from repro_wu.regimes import REGIMES
from repro_wu.tasks import EPISODES_PER_TASK, N_TASKS, STEPS_PER_EPISODE
from repro_wu.world import SEEDS

# The numbers of the claim (SPEC.md section 2: Table 2 and the R-medium column
# of Table 7). Held-out F1 of RepEmp, InfoGain and random with EnvEmp, the gap
# between the first two, and the share of medium of RepEmp.
PAPER_F1 = {"repemp": 0.703, "infogain": 0.425, "random": 0.376}
PAPER_GAP = 0.278
PAPER_MEDIUM = 0.63

# Criterion (a): the gap must be at least SEM_FACTOR times the combined SEM and
# at least GAP_FLOOR, which is half of the gap of the claim (NOTES.md "Verdict
# rule").
SEM_FACTOR = 2
GAP_FLOOR = 0.139

# Criterion (b): the share of medium must be above MEDIUM_FLOOR (NOTES.md
# "Verdict rule").
MEDIUM_FLOOR = 0.5

# A relative deviation from a number of the paper above this is named in the
# write-up. It does not change the verdict (NOTES.md "Verdict rule").
NAMED_DEVIATION = 0.15

# "falsified" needs an answer of the authors that confirms A5 and A6 as their
# method (NOTES.md "Verdict rule"). There is no answer of the authors.
AUTHORS_CONFIRM_A5_A6 = False

# The conditions of the main comparison (A16).
REPEMP = {"width": "repemp-width+envemp", "half": "repemp-half+envemp"}
INFOGAIN = "infogain+envemp"
RANDOM = "random+envemp"
CONDITION_NAMES = (*REPEMP.values(), INFOGAIN, RANDOM)

# The columns of results/level_rules_<regime>.csv.
COLUMNS = ("regime", "condition", "variant", "seed", "task", *TaskValues._fields, *LEVELS)


class Combination(NamedTuple):
    """The three criteria of one combination (NOTES.md "Verdict rule")."""

    a: bool
    b: bool
    c: bool

    @property
    def claim_holds(self) -> bool:
        """The claim holds in our runs for the combination when (a) and (b) hold."""
        return self.a and self.b


class PairedTest(NamedTuple):
    """The paired test per seed: the mean of the differences, its SEM and t."""

    mean: float
    sem: float
    t: float


class Run(NamedTuple):
    """One line of results/level_rules_<regime>.csv: task values and level counts."""

    values: TaskValues
    counts: dict[str, int]


def combined_sem(sem_one: float, sem_two: float) -> float:
    """sqrt(SEM_one^2 + SEM_two^2)."""
    return math.sqrt(sem_one**2 + sem_two**2)


def criterion_a(d: float, sem_repemp: float, sem_infogain: float) -> bool:
    """(a): d >= SEM_FACTOR * combined SEM and d >= GAP_FLOOR.

    d is F1 of RepEmp minus F1 of InfoGain. Plain floats, no rounding.
    """
    return d >= SEM_FACTOR * combined_sem(sem_repemp, sem_infogain) and d >= GAP_FLOOR


def criterion_b(medium_share: float) -> bool:
    """(b): the share of medium is above MEDIUM_FLOOR."""
    return medium_share > MEDIUM_FLOOR


def verdict(combinations, authors_confirm: bool) -> str:
    """The verdict from the criteria of the 12 combinations (NOTES.md "Verdict rule").

    "verified" needs (a), (b) and (c) for every combination whose variant
    passed G2, and at least one such combination. "falsified" needs (a) or
    (b) to fail in all 12 combinations, and an answer of the authors that
    confirms A5 and A6 (authors_confirm). Every other case is "inconclusive".
    ValueError if there are not 12 combinations: no verdict from part of them.
    """
    combinations = list(combinations)
    if len(combinations) != 2 * len(VARIANTS):
        raise ValueError(f"the verdict needs 12 combinations, got {len(combinations)}")
    passed_g2 = [c for c in combinations if c.c]
    if passed_g2 and all(c.a and c.b for c in passed_g2):
        return "verified"
    if authors_confirm and not any(c.claim_holds for c in combinations):
        return "falsified"
    return "inconclusive"


def paired_test(repemp: dict, infogain: dict) -> PairedTest:
    """The paired test per seed of RepEmp against InfoGain (NOTES.md "Verdict rule").

    repemp and infogain map a seed to its held-out task values. For each seed
    the two means are taken and their difference. Returns the mean of the
    differences, its SEM with n - 1, and t = mean / SEM. t is infinite when the
    SEM is 0 and the mean is not, and nan when both are 0. ValueError unless
    both have the same seeds, two or more.
    """
    if set(repemp) != set(infogain) or len(repemp) < 2:
        raise ValueError("the paired test needs the same seeds on both sides, two or more")
    differences = [
        math.fsum(repemp[seed]) / len(repemp[seed]) - math.fsum(infogain[seed]) / len(infogain[seed])
        for seed in sorted(repemp)
    ]
    n = len(differences)
    mean = math.fsum(differences) / n
    sd = math.sqrt(math.fsum((x - mean) ** 2 for x in differences) / (n - 1))
    sem = sd / math.sqrt(n)
    if sem > 0:
        t = mean / sem
    else:
        t = math.copysign(math.inf, mean) if mean != 0 else math.nan
    return PairedTest(mean, sem, t)


def relative_deviation(ours: float, paper: float) -> float:
    """(ours - paper) / paper."""
    return (ours - paper) / paper


def read_runs(text: str, regime: str) -> dict[tuple, Run]:
    """The lines of results/level_rules_<regime>.csv, by (condition, variant name, seed, task).

    The file must have the columns of COLUMNS, and every condition of A16,
    variant, seed from 0 to 29 and task from 1 to 10 exactly once, all of this
    regime, with one level choice per step of the task. Otherwise ValueError:
    no verdict from part of the runs (NOTES.md "Verdict rule", Failures).
    """
    regime = known_name(regime, REGIMES, "regime")
    reader = csv.DictReader(text.splitlines())
    if tuple(reader.fieldnames or ()) != COLUMNS:
        raise ValueError(f"the file of {regime} does not have the columns {COLUMNS}")
    runs = {}
    for row in reader:
        key = (row["condition"], row["variant"], int(row["seed"]), int(row["task"]))
        if row["regime"] != regime or key in runs:
            raise ValueError(f"the file of {regime} holds a line of another regime or a line twice: {key}")
        counts = {level: int(row[level]) for level in LEVELS}
        if sum(counts.values()) != EPISODES_PER_TASK * STEPS_PER_EPISODE:
            raise ValueError(f"the line {key} does not count one level choice per step")
        values = TaskValues(*(float(row[field]) for field in TaskValues._fields))
        runs[key] = Run(values, counts)
    expected = {
        (condition, variant_name(variant), seed, task)
        for condition in CONDITION_NAMES for variant in VARIANTS
        for seed in SEEDS for task in range(1, N_TASKS + 1)
    }
    if set(runs) != expected:
        raise ValueError(f"the file of {regime} does not hold every run of A16 exactly once")
    return runs


def g2_results(cells: dict) -> dict[str, bool]:
    """Whether each variant passed gate G2, by variant name (NOTES.md "Gates").

    cells[regime] is the result of gates.read_cells for each of the four
    regimes. A variant without a reading of G1 fails G2.
    """
    results = {}
    for name in NAMES:
        reading = g1({r: cells["flat"][(name, r)] for r in READINGS}).reading
        if reading is None:
            results[name] = g2(None, None).passes
            continue
        high = {level: high_cell(cells, name, reading, level).mean for level in LEVELS}
        results[name] = g2(high, cells["flat"][(name, reading)]).passes
    return results
