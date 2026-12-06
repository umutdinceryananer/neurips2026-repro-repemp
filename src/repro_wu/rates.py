"""The change rates of the tracker and the check count of A5.8 (SPEC.md A5.5, A5.8).

The tracker of A5 adds log(d / f) or log((1 - d) / (1 - f)) to a log-odds
(A5.3). d is how often the bin of a visible pair q differs between the two
readings of a step when q is a direct child of the pair p that was set. f is
the same when q is not downstream of p. Both are measured on the generator
and are not tuned (A5.5).

Cells. A cell is a noise model, a level and a noise value. CELLS holds the
six cells of a noise model, each with the regime whose runs measure it. With
the two noise models there are twelve cells (A5.5).

Counting (A5.5). At every step, every visible pair q of another variable
than the set pair p is looked at. pair_groups sorts these pairs into three
groups: the direct children of p, which are cases for d, the pairs that are
downstream of p but not children, which are not counted, and the pairs that
are not downstream of p, which are cases for f. A case is a change if the bin
of q differs between the reading before and the reading after.

measure_cell makes one plain run per seed (A10.4) and returns the four whole
numbers of the cell. scripts/measure_rates.py runs it on the measurement
worlds, the seeds 1000 to 1039, and no other code uses them (A10.9). COUNTS
holds the four numbers of every cell, copied from the log of that script,
and rate_d and rate_f compute d and f from them, so the rates are exact.

The check count of A5.8. A candidate is an ordered pair (p, q) of pairs of
different variables (A5.1). It is taken once for every task that shows both
of its pairs, and it is an effect if q is downstream of p. effect_count gives
the number of effects and of candidates. The count is a check of the fixed
start belief .019 and changes no setting (A5.8).

Draws. Nothing here draws. The runs draw from their own run streams (A10.4).
"""

from typing import NamedTuple

import numpy as np

from repro_wu.checks import known_name, whole_number
from repro_wu.conditions import condition
from repro_wu.graph import N_PAIRS, PROPERTIES
from repro_wu.levels import LEVELS
from repro_wu.readings import NOISE_MODELS, check_state, check_visible
from repro_wu.run import run
from repro_wu.state import State
from repro_wu.tasks import EPISODES_PER_TASK, STEPS_PER_EPISODE, visible_pairs
from repro_wu.world import make_world

# The six cells of a noise model as (level, noise), each with the regime
# whose runs measure it (A5.5). Both noise models have the same six cells.
CELLS = {
    ("coarse", 0.5): "flat",
    ("medium", 0.5): "flat",
    ("fine", 0.5): "flat",
    ("coarse", 2.0): "R-medium",
    ("medium", 2.0): "R-fine",
    ("fine", 3.0): "R-medium",
}


class Counts(NamedTuple):
    """The four whole numbers of a cell (A5.5)."""

    changes_d: int
    cases_d: int
    changes_f: int
    cases_f: int


class Groups(NamedTuple):
    """The visible pairs of other variables than the set pair, in three groups (A5.5).

    direct holds the direct children of the set pair, the cases for d.
    indirect holds the pairs downstream of it that are not children, which
    are not counted. not_downstream holds the pairs that no chain of edges
    reaches from it, the cases for f. Each group keeps the order of visible.
    """

    direct: tuple[int, ...]
    indirect: tuple[int, ...]
    not_downstream: tuple[int, ...]


class EffectCount(NamedTuple):
    """The check count of A5.8: the effects among the candidates, and all candidates."""

    effects: int
    candidates: int


# The four numbers of every cell, (changes d, cases d, changes f, cases f),
# keyed by (noise model, level, noise) (A5.5). Copied from the log of the
# first measuring run, logs/20261206T004040Z_measure_rates.log.
COUNTS: dict[tuple[str, str, float], tuple[int, int, int, int]] = {
    ("mechanism", "coarse", 0.5): (16276, 75161, 50113, 5181097),
    ("mechanism", "medium", 0.5): (36608, 74879, 148314, 5181659),
    ("mechanism", "fine", 0.5): (51510, 75133, 339806, 5181013),
    ("mechanism", "coarse", 2.0): (18790, 75526, 198099, 5180401),
    ("mechanism", "medium", 2.0): (39416, 74678, 531081, 5181549),
    ("mechanism", "fine", 3.0): (54373, 74893, 941108, 5181483),
    ("observation", "coarse", 0.5): (16406, 75161, 172198, 5181097),
    ("observation", "medium", 0.5): (36411, 74879, 514766, 5181659),
    ("observation", "fine", 0.5): (51496, 75133, 1200739, 5181013),
    ("observation", "coarse", 2.0): (18657, 75526, 716696, 5180401),
    ("observation", "medium", 2.0): (39766, 74678, 2013154, 5181549),
    ("observation", "fine", 3.0): (56899, 74893, 3724379, 5181483),
}


def pair_groups(state: State, pair: int, visible) -> Groups:
    """Sort the visible pairs of other variables than pair into the groups of A5.5.

    state gives the graph. q is a direct child of pair if pair is one of its
    parents (State.parents). q is downstream of pair if it is in
    State.downstream[pair], which follows chains of edges through the whole
    graph, also through variables that are not visible (A2.5). The pairs of
    the variable of pair, pair itself included, are in no group (A5.5). pair
    need not be visible. visible is checked as a reading checks it.
    """
    state = check_state(state)
    pair = whole_number(pair, "pair", lo=0, hi=N_PAIRS - 1)
    visible = check_visible(visible)
    variable = pair // len(PROPERTIES)
    below = set(state.downstream[pair])
    direct, indirect, not_downstream = [], [], []
    for q in visible:
        if q // len(PROPERTIES) == variable:
            continue
        if any(parent == pair for parent, _ in state.parents[q]):
            direct.append(q)
        elif q in below:
            indirect.append(q)
        else:
            not_downstream.append(q)
    return Groups(tuple(direct), tuple(indirect), tuple(not_downstream))


def measure_cell(
    model: str,
    level: str,
    noise: float,
    seeds,
    episodes: int = EPISODES_PER_TASK,
    steps: int = STEPS_PER_EPISODE,
) -> Counts:
    """Measure one cell on the worlds of seeds and return its four numbers (A5.5).

    For every seed, in the order given, one plain run (A10.4) of the
    fixed-level condition of level, which sets uniform random pairs (A12),
    in the regime of the cell, with the noise model model and all ten tasks
    of the world. A task has `episodes` episodes of `steps` steps. The two
    are arguments so that tests can make short runs. The defaults are those
    of A4.6.

    At every step, the visible pairs of other variables than the set pair
    are sorted by pair_groups. Each pair of the group direct is a case for d
    and each pair of the group not_downstream a case for f. A case is a
    change if the bin of the pair differs between record.before and
    record.after. The counts are summed over all steps of all runs.

    model is one of NOISE_MODELS and level one of LEVELS, otherwise
    ValueError. noise is a number, otherwise TypeError, and (level, noise)
    must be a cell of CELLS, otherwise ValueError. seeds is a list, tuple or
    range of whole numbers, 0 or larger. All inputs are checked before the
    first run.
    """
    model = known_name(model, NOISE_MODELS, "noise model")
    level, noise = _check_cell(level, noise)
    regime = CELLS[(level, noise)]
    name = condition(f"fixed-{level}").name
    seeds = _check_seeds(seeds)
    episodes = whole_number(episodes, "episodes", lo=1)
    steps = whole_number(steps, "steps", lo=1)

    totals = [0, 0, 0, 0]
    for seed in seeds:
        world = make_world(seed)
        state = State(world.graph, world.initial_states[0])
        places = [_places(state, visible_pairs(task)) for task in world.tasks]

        def count(task, episode, step, record, places=places):
            direct, not_downstream = places[task][record.pair]
            before, after = record.before, record.after
            totals[0] += sum(before[k] != after[k] for k in direct)
            totals[1] += len(direct)
            totals[2] += sum(before[k] != after[k] for k in not_downstream)
            totals[3] += len(not_downstream)

        run(world, regime, model, name, count, episodes, steps)
    return Counts(*totals)


def count_effects(state: State, tasks) -> EffectCount:
    """The check count of A5.8 for the graph of state and the given tasks.

    For every task, every ordered pair (p, q) of its visible pairs with p and
    q of different variables is a candidate, and it is an effect if q is
    downstream of p (State.downstream). A candidate that two tasks show
    counts twice (A5.8). tasks holds tasks as visible_pairs takes them.
    """
    state = check_state(state)
    effects = candidates = 0
    for task in tasks:
        visible = visible_pairs(task)
        for p in visible:
            below = set(state.downstream[p])
            for q in visible:
                if q // len(PROPERTIES) != p // len(PROPERTIES):
                    candidates += 1
                    effects += int(q in below)
    return EffectCount(effects, candidates)


def effect_count(seeds) -> EffectCount:
    """The check count of A5.8 over the ten tasks of the world of every seed.

    seeds is checked as in measure_cell. The counts are summed over the
    seeds. The share of effects is effects / candidates.
    """
    seeds = _check_seeds(seeds)
    effects = candidates = 0
    for seed in seeds:
        world = make_world(seed)
        found = count_effects(State(world.graph, world.initial_states[0]), world.tasks)
        effects += found.effects
        candidates += found.candidates
    return EffectCount(effects, candidates)


def rate_d(model: str, level: str, noise: float) -> float:
    """d of the cell, changes / cases for d, from COUNTS (A5.5).

    ValueError for an unknown noise model or level, for a (level, noise)
    that is not a cell and for a cell that COUNTS does not hold. TypeError
    if noise is not a number.
    """
    changes, cases, _, _ = _counts_of(model, level, noise)
    return changes / cases


def rate_f(model: str, level: str, noise: float) -> float:
    """f of the cell, changes / cases for f, from COUNTS (A5.5).

    The errors are those of rate_d.
    """
    _, _, changes, cases = _counts_of(model, level, noise)
    return changes / cases


def _counts_of(model, level, noise) -> tuple[int, int, int, int]:
    model = known_name(model, NOISE_MODELS, "noise model")
    level, noise = _check_cell(level, noise)
    try:
        return COUNTS[(model, level, noise)]
    except KeyError:
        raise ValueError(f"COUNTS holds no counts for the cell {(model, level, noise)}") from None


def _check_cell(level, noise) -> tuple[str, float]:
    """(level, noise) of a cell of CELLS, with noise as a plain float."""
    level = known_name(level, LEVELS, "level")
    if isinstance(noise, (bool, np.bool_)) or not isinstance(
        noise, (int, float, np.integer, np.floating)
    ):
        raise TypeError(f"noise must be a number, got {type(noise).__name__}")
    noise = float(noise)
    if (level, noise) not in CELLS:
        raise ValueError(f"({level!r}, {noise}) is not a cell of A5.5, the cells are {tuple(CELLS)}")
    return level, noise


def _check_seeds(seeds) -> list[int]:
    """seeds as a list of plain ints, each a whole number, 0 or larger."""
    if not isinstance(seeds, (list, tuple, range)):
        raise TypeError(f"seeds must be a list, tuple or range, got {type(seeds).__name__}")
    return [whole_number(seed, "seed", lo=0) for seed in seeds]


def _places(state: State, visible: tuple[int, ...]) -> dict:
    """For every pair of visible: the places in visible of its groups direct and not_downstream."""
    place = {q: k for k, q in enumerate(visible)}
    table = {}
    for p in visible:
        groups = pair_groups(state, p, visible)
        table[p] = (
            tuple(place[q] for q in groups.direct),
            tuple(place[q] for q in groups.not_downstream),
        )
    return table
