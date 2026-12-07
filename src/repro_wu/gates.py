"""The gates G1 and G2 on the F1 numbers of Table 6 (NOTES.md, section "Gates").

Cells. A cell of Table 6 is a level and its noise (SPEC.md section 2). Our
value is a table value (A8.8) of the fixed-level runs, which
scripts/fixed_levels.py writes to results/fixed_levels_<regime>.csv.
read_cells makes the cells of a regime from the text of its file.

Readings. A reading of Table 6 is a group of tasks together with a score. The
task value is always the mean over the steps (A8.7). On a tie in G1 the
earlier reading in READINGS wins.

G1 (g1). A reading of a variant passes when its three flat cells are all
within G1_LIMIT of the paper. The worst gap is the largest of the three
distances. The reading of the variant is its passing reading with the
smallest worst gap. A variant without a passing reading has no reading.

High-noise cells (high_cell). Each one is in two regimes, and its value is
the mean of its two table values.

G2 (g2). For a variant under its reading, three points have to hold:

1. Each high-noise cell is within G2_LIMIT of the paper.
2. fine at 3.0 is the lowest of the three.
3. Each high-noise cell is below the flat cell of the same level.

A variant without a reading fails.

g1 and g2 are functions of numbers only. They compare plain floats and round
nothing. So a decimal exactly at a limit can fall on either side of it: as
floats, 0.52 - 0.47 is a little more than 0.05.
"""

import csv
from typing import NamedTuple

from repro_wu.beliefs import VARIANTS, variant_name
from repro_wu.checks import known_name
from repro_wu.f1 import table_values
from repro_wu.levels import LEVELS
from repro_wu.regimes import REGIMES, noise_sd
from repro_wu.tasks import N_TASKS, N_TRAINING_TASKS
from repro_wu.world import SEEDS

# The F1 numbers of Table 6, paper page 22 (SPEC.md section 2). The low-noise
# cells have the noise 0.5, the high-noise cells the noise of HIGH_NOISE.
PAPER_LOW = {"coarse": 0.520, "medium": 0.708, "fine": 0.753}
PAPER_HIGH = {"coarse": 0.343, "medium": 0.370, "fine": 0.185}
HIGH_NOISE = {"coarse": 2.0, "medium": 2.0, "fine": 3.0}

# The largest distance from the paper that passes (NOTES.md, "Gates").
G1_LIMIT = 0.05
G2_LIMIT = 0.10

# The names of the six tracker variants (A5.8).
NAMES = tuple(variant_name(variant) for variant in VARIANTS)


class Reading(NamedTuple):
    """A reading of Table 6: a group of tasks and a score (NOTES.md, "Gates")."""

    tasks: str
    score: str


READINGS = (
    Reading("training", "F1"),
    Reading("all ten", "F1"),
    Reading("training", "F1z"),
    Reading("all ten", "F1z"),
)

# The task numbers of a group and the column of a score in the .csv files.
_TASKS = {"training": range(1, N_TRAINING_TASKS + 1), "all ten": range(1, N_TASKS + 1)}
_COLUMN = {"F1": "mean_f1", "F1z": "mean_f1z"}


class G1(NamedTuple):
    """The worst gap of every reading, and the reading of the variant or None."""

    gaps: dict[Reading, float]
    reading: Reading | None


class HighCell(NamedTuple):
    """A high-noise cell: its two regimes, its two table values and their mean."""

    regimes: tuple[str, str]
    values: tuple[float, float]
    mean: float


class G2(NamedTuple):
    """The three points of G2, None for a variant without a reading, and the result."""

    points: tuple[bool, bool, bool] | None
    passes: bool


def read_cells(text: str, regime: str) -> dict[tuple[str, Reading], dict[str, float]]:
    """The cells of a regime from the text of results/fixed_levels_<regime>.csv (A8.8).

    Returns, for every (variant name, reading), the table value of each
    level over the tasks of the reading and the 30 seeds. The text must hold
    every level, seed, task and variant exactly once, all of this regime,
    otherwise ValueError.
    """
    regime = known_name(regime, REGIMES, "regime")
    rows = list(csv.DictReader(text.splitlines()))
    values = {(r["level"], int(r["seed"]), int(r["task"]), r["variant"]): r for r in rows}
    expected = {
        (level, seed, task, name)
        for level in LEVELS for seed in SEEDS for task in _TASKS["all ten"] for name in NAMES
    }
    if (
        len(rows) != len(expected)
        or set(values) != expected
        or any(r["regime"] != regime for r in rows)
    ):
        raise ValueError(
            f"the text must hold every level, seed, task and variant of {regime} exactly once"
        )

    def cell(name: str, reading: Reading, level: str) -> float:
        column = _COLUMN[reading.score]
        return table_values(
            [
                (seed, float(values[(level, seed, task, name)][column]))
                for seed in SEEDS for task in _TASKS[reading.tasks]
            ]
        ).mean

    return {
        (name, reading): {level: cell(name, reading, level) for level in LEVELS}
        for name in NAMES for reading in READINGS
    }


def g1(flat: dict[Reading, dict[str, float]]) -> G1:
    """Gate G1 for one variant. flat[reading][level] is its flat cell."""
    gaps = {
        reading: max(abs(flat[reading][level] - PAPER_LOW[level]) for level in LEVELS)
        for reading in READINGS
    }
    passing = [reading for reading in READINGS if gaps[reading] <= G1_LIMIT]
    # min gives the first one on a tie, and passing has the order of READINGS.
    return G1(gaps, min(passing, key=gaps.__getitem__, default=None))


def high_regimes(level: str) -> tuple[str, ...]:
    """The regimes in which the level has its high noise (P7), in the order of REGIMES."""
    return tuple(regime for regime in REGIMES if noise_sd(regime, level) == HIGH_NOISE[level])


def high_cell(cells: dict, name: str, reading: Reading, level: str) -> HighCell:
    """The high-noise cell of a level. cells[regime] is the result of read_cells."""
    first, second = high_regimes(level)
    a = cells[first][(name, reading)][level]
    b = cells[second][(name, reading)][level]
    return HighCell((first, second), (a, b), (a + b) / 2)


def g2(high: dict[str, float] | None, flat: dict[str, float] | None) -> G2:
    """Gate G2 for one variant under its reading.

    high[level] is the value of its high-noise cell and flat[level] its flat
    cell. Both are None for a variant without a reading, which fails.
    """
    if high is None or flat is None:
        return G2(None, False)
    points = (
        all(abs(high[level] - PAPER_HIGH[level]) <= G2_LIMIT for level in LEVELS),
        high["fine"] < high["coarse"] and high["fine"] < high["medium"],
        all(high[level] < flat[level] for level in LEVELS),
    )
    return G2(points, all(points))
