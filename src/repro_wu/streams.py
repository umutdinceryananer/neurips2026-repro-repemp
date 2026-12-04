"""Random streams of a world (SPEC.md A10.3).

All randomness comes from explicit seeds (CLAUDE.md rule 6). The numbers a
numpy Generator gives can change between numpy versions, so the numpy
version is pinned in requirements.lock (A10.8).

The run streams of A10.4 are not here yet.
"""

from typing import NamedTuple

import numpy as np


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
    # bool is a subclass of int, so it must be refused by name.
    if isinstance(seed, bool) or not isinstance(seed, (int, np.integer)):
        raise TypeError(f"seed must be a whole number, got {type(seed).__name__}")
    if seed < 0:
        raise ValueError(f"seed must be 0 or larger, got {seed}")
    root = np.random.SeedSequence(entropy=int(seed), spawn_key=(0,))
    children = root.spawn(3)
    return WorldStreams(*(np.random.Generator(np.random.PCG64(c)) for c in children))
