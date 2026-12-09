"""The rules of the main comparison (SPEC.md A6, A7, A12, A13, A14).

The rules have the shape that conditions.py describes. A level rule is called
as level_rule(rng, visible, beliefs) and a pair rule as pair_rule(rng,
visible, level, beliefs). rng is the choices stream of the run and beliefs
its tracker (beliefs.Tracker).

Selection (A7). select turns scores into a choice. With chance EPS the choice
is uniform over all options, otherwise uniform over the options with the
highest score. A score within TIE_MARGIN of the highest one counts as equal
to it (A7.4, A7.6).

RepEmp level rule (A6). The score of a level l is n * s(l). n is the number
of visible pairs that have a learned edge from a visible pair (A6.4). s(l) is
the information about the goals of one pair that l can express (A6.8). The
noise of a level comes from the tracker (Tracker.noise), so the tracker and
the rule have one state of knowledge (A6.7). There is one rule for each
reading of A6.5, "width" and "half".

InfoGain level rule (A14). Its three scores are 1.0 at every step.

Uniform random level rule (A12). random_level is uniform_level of step.py in
the shape of a level rule. It does not use the selection (A7.5).

EnvEmp pair rule (A13). The score of a visible pair p is the sum of the
beliefs of the candidates (p, q) over the visible pairs q of the other
variables. It does not depend on the level.

Draws (A7.4, A10.7). All are made on the choices stream.

a. select(rng, options, scores): x = rng.random(), then
   k = rng.integers(0, number of candidates). Both are always made.
b. random_level(rng, visible, beliefs): the one draw of uniform_level.
"""

import functools
import math
from collections.abc import Callable

import numpy as np

from repro_wu.checks import known_name, numpy_generator
from repro_wu.levels import LEVELS, N_BINS
from repro_wu.step import uniform_level

# The chance of a uniform choice, for the level and for the pair (A7.3).
EPS = 0.05

# With m the highest score, every score of at least
# m - TIE_MARGIN * max(1, |m|) ties with it (A7.4, A7.6).
TIE_MARGIN = 1e-9

# The two readings of the reliability of a goal (A6.5).
READINGS = ("width", "half")

# The width of a bin of each level in fundamental values (A6.2).
BIN_WIDTH = {"coarse": 8, "medium": 4, "fine": 2}


def select(rng: np.random.Generator, options, scores):
    """Choose one of options by its score (A7.2, A7.4). Draws a of the module docstring.

    options and scores are tuples or lists of the same length, 1 or more. The
    candidates are all options if x < EPS. Otherwise, with m the highest
    score, they are the options whose score is at least
    m - TIE_MARGIN * max(1, |m|). Returns candidate k. A call that raises
    draws nothing.
    """
    rng = numpy_generator(rng)
    if len(options) != len(scores) or not options:
        raise ValueError(f"need one score per option, got {len(options)} and {len(scores)}")
    x = rng.random()
    if x < EPS:
        candidates = options
    else:
        m = max(scores)
        lowest = m - TIE_MARGIN * max(1, abs(m))
        candidates = [option for option, score in zip(options, scores) if score >= lowest]
    return candidates[int(rng.integers(0, len(candidates)))]


# RepEmp (A6)


def reliability(reading: str, width: float, sigma: float) -> float:
    """The chance r that a plan reaches a goal with this bin width (A6.5).

    The outcome of the plan is the target plus a normal error with the
    standard deviation sigma. With the reading "width" the error may be as
    large as the bin width, with "half" as large as half of it.
    """
    reading = known_name(reading, READINGS, "reading")
    largest_error = width if reading == "width" else width / 2
    return math.erf(largest_error / (sigma * math.sqrt(2)))


def capacity(r: float) -> float:
    """C(r), the capacity in bits of the Z-channel of one goal (A6.6)."""
    if r == 1.0:
        return 1.0
    return math.log2(1 + r * (1 - r) ** ((1 - r) / r))


@functools.cache
def information(reading: str, level: str, sigma: float) -> float:
    """s(l) of A6.8, in bits, for a level whose noise is sigma.

    The sum of B(g) * C(r) over the levels g that the level can express
    (A6.3), in the order coarse, medium, fine (A6.11).
    """
    level = known_name(level, LEVELS, "level")
    total = 0.0
    for goal_level in LEVELS:
        if BIN_WIDTH[goal_level] >= BIN_WIDTH[level]:
            r = reliability(reading, BIN_WIDTH[goal_level], sigma)
            total += N_BINS[goal_level] * capacity(r)
    return total


def repemp_scores(reading: str, visible, beliefs) -> list[float]:
    """The RepEmp score n * s(l) of every level, in the order of LEVELS (A6.8)."""
    # Column j of learned holds the edges that end at visible[j] (A6.4).
    n = int(np.count_nonzero(beliefs.learned(visible).any(axis=0)))
    return [n * information(reading, level, beliefs.noise(level)) for level in LEVELS]


def repemp_level(reading: str) -> Callable:
    """The RepEmp level rule with this reading, "width" or "half" (A6.10)."""
    reading = known_name(reading, READINGS, "reading")

    def level_rule(rng, visible, beliefs) -> str:
        return select(rng, LEVELS, repemp_scores(reading, visible, beliefs))

    level_rule.__name__ = level_rule.__qualname__ = f"repemp_level({reading!r})"
    return level_rule


# InfoGain and uniform random (A14, A12)


def infogain_level(rng, visible, beliefs) -> str:
    """The InfoGain level rule: the selection of A7 with three equal scores (A14.3)."""
    return select(rng, LEVELS, (1.0, 1.0, 1.0))


def random_level(rng, visible, beliefs) -> str:
    """The uniform random level rule (A12). Draw b of the module docstring."""
    return uniform_level(rng)


# EnvEmp (A13)


def envemp_scores(visible, beliefs) -> list[float]:
    """The EnvEmp score of every visible pair, in the order of visible (A13.1, A13.6)."""
    return [math.fsum(row) for row in beliefs.belief_rows(visible)]


def envemp_pair(rng, visible, level, beliefs) -> int:
    """The EnvEmp pair rule (A13). level is not used (A13.4)."""
    return select(rng, visible, envemp_scores(visible, beliefs))
