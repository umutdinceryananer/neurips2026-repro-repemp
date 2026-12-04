"""Initial states and the world of a seed (SPEC.md A2.2, A10.2).

The world of a seed is its graph, its ten tasks and their initial states. It
depends only on the seed. Every condition and every regime reads the same
world (A10.2). make_world builds each part from its own stream of
world_streams (A10.3).

Draws. make_initial_states takes the initial_states stream of world_streams
(A10.3). For every seed it makes this one draw (A10.3):

a. x = rng.integers(1, 17, size=(10, 30)), in one call. x[t] is the initial
   state of task t + 1, by pair index (A2.1, A2.2).

A change of this draw changes the worlds, so it needs its own commit and new
world files (A10.3).
"""

from dataclasses import dataclass

import numpy as np

from repro_wu.checks import numpy_generator
from repro_wu.graph import N_PAIRS, Graph, make_graph
from repro_wu.levels import X_MAX, X_MIN
from repro_wu.streams import world_streams
from repro_wu.tasks import N_TASKS, make_tasks


def make_initial_states(rng: np.random.Generator) -> tuple[tuple[int, ...], ...]:
    """Draw the initial states of the ten tasks of a seed (A2.2, A10.3).

    rng is the initial_states stream of world_streams. The draw is written in
    the module docstring. Each value of all 30 pairs, also of the pairs that
    the task does not show, is drawn uniformly from the whole numbers 1 to 16
    (A2.1, A2.2). Returns a tuple of ten tuples of 30 plain ints. Element t
    is the initial state of task t + 1, by pair index. rng must be a numpy
    Generator (CLAUDE.md rule 6).
    """
    rng = numpy_generator(rng)
    # a. rng.integers(1, 17, size=(10, 30)), in one call
    x = rng.integers(X_MIN, X_MAX + 1, size=(N_TASKS, N_PAIRS))
    return tuple(tuple(row) for row in x.tolist())


@dataclass(frozen=True)
class World:
    """The world of a seed: its graph, its ten tasks and their initial states (A10.2).

    tasks[t] and initial_states[t] belong to task t + 1. A World is frozen,
    and make_world fills it only with tuples, plain ints and a frozen Graph,
    so a world from make_world cannot be changed after it is built.
    """

    seed: int
    graph: Graph
    tasks: tuple[tuple[int, ...], ...]
    initial_states: tuple[tuple[int, ...], ...]


def make_world(seed: int | np.integer) -> World:
    """Build the world of a seed (A10.2).

    Each part comes from its own stream of world_streams(seed) (A10.3): the
    graph from the graph stream, the tasks from the tasks stream and the
    initial states from the initial_states stream. The same seed always gives
    the same world.

    world_streams checks the seed: a whole number, 0 or larger, else
    TypeError or ValueError. The experiment uses the seeds 0 to 29 (A10.1).
    World.seed is stored as a plain int.
    """
    streams = world_streams(seed)
    return World(
        # world_streams has checked the seed, so int() is safe here.
        seed=int(seed),
        graph=make_graph(streams.graph),
        tasks=make_tasks(streams.tasks),
        initial_states=make_initial_states(streams.initial_states),
    )
