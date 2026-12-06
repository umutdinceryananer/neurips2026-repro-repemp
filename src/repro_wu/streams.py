"""Random streams of a world and of a run (SPEC.md A10.3, A10.4).

All randomness comes from explicit seeds (CLAUDE.md rule 6). The numbers a
numpy Generator gives can change between numpy versions, so the numpy
version is pinned in requirements.lock (A10.8).

The world streams have the spawn keys (0, i) and the run streams the spawn
keys (1, regime id, condition id, i), with the seed as entropy. The first
number of the key keeps the two kinds apart, so a run shares no random draw
with a world. Two runs with a different seed, regime or condition share no
random draws either (A10.6). The noise model and the tracker variant are not
part of the key (A10.4), so runs that differ only in those start from the
same streams. This is wanted (A10.6).
"""

from typing import NamedTuple

import numpy as np

from repro_wu.checks import whole_number
from repro_wu.regimes import REGIMES


class WorldStreams(NamedTuple):
    """The three world streams, in the order of A10.3."""

    graph: np.random.Generator
    tasks: np.random.Generator
    initial_states: np.random.Generator


def world_streams(seed: int | np.integer) -> WorldStreams:
    """Return new random streams for the world of this seed (A10.3).

    A numpy SeedSequence with entropy = seed and spawn_key = (0,) is spawned
    into three child sequences: graph, tasks, initial states, in this order.
    Each child seeds its own numpy.random.Generator on PCG64. Each part of
    the world must be drawn from its own stream only.

    Every call builds new generators that start from the beginning, so the
    same seed always gives the same numbers.

    The experiment uses the seeds 0 to 29 (A10.1). Larger seeds are allowed,
    because tests need them.

    seed must be a whole number, 0 or larger: a Python int or a numpy
    integer. numpy itself would accept None and then take fresh entropy from
    the system, and it would accept True as 1. Both would break CLAUDE.md
    rule 6, so this function refuses them.

    Raises TypeError if seed is not a whole number (None, True, False, a
    float, text, ...) and ValueError if it is negative.
    """
    seed = whole_number(seed, "seed", lo=0)
    root = np.random.SeedSequence(entropy=seed, spawn_key=(0,))
    children = root.spawn(3)
    return WorldStreams(*(np.random.Generator(np.random.PCG64(c)) for c in children))


class RunStreams(NamedTuple):
    """The three run streams, in the order of A10.4."""

    noise: np.random.Generator
    values: np.random.Generator
    choices: np.random.Generator


def run_streams(
    seed: int | np.integer,
    regime_id: int | np.integer,
    condition_id: int | np.integer,
) -> RunStreams:
    """Return new random streams for one run (A10.4).

    A run has one seed, one regime and one condition, with all ten tasks in
    order. A numpy SeedSequence with entropy = seed and spawn_key =
    (1, regime_id, condition_id) is spawned into three child sequences:
    observation noise, intervention values, choices of the learner, in this
    order. Each child seeds its own numpy.random.Generator on PCG64. The
    order of the draws inside each stream is written down in the code that
    draws from it (A10.7).

    Every call builds new generators that start from the beginning, so the
    same three inputs always give the same numbers, whatever was drawn
    before and in whatever order the runs are started (A10.6).

    seed is checked as in world_streams. regime_id is the place of the
    regime in regimes.REGIMES (A10.5), a whole number from 0 to 3.
    condition_id is a whole number, 0 or larger. Condition ids will come
    from one table in the code (A10.5), which is not written yet.

    Raises TypeError if an input is not a whole number (None, True, a float,
    text, ...) and ValueError if it is out of range.
    """
    seed = whole_number(seed, "seed", lo=0)
    regime_id = whole_number(regime_id, "regime_id", lo=0, hi=len(REGIMES) - 1)
    condition_id = whole_number(condition_id, "condition_id", lo=0)
    root = np.random.SeedSequence(entropy=seed, spawn_key=(1, regime_id, condition_id))
    children = root.spawn(3)
    return RunStreams(*(np.random.Generator(np.random.PCG64(c)) for c in children))
