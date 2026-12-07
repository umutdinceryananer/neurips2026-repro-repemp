"""F1 and the tracked runs (SPEC.md A8, A5.9).

Edges. true_edges gives the true edges of a task (A8.2) and Tracker.learned
the learned ones (A8.3). Both are boolean arrays over the visible pairs, with
the pair that an edge starts from as the row and the pair that it ends at as
the column. The level does not change the true edges (A8.4).

F1 and F1z (A8.5). f1_values compares the two arrays. When there is no true
edge and no learned edge, F1 is 1 and F1z is 0. In every other case they are
the same number.

Tracked runs (A5.9). If the rules of a condition do not read the beliefs, its
choices are the same for every tracker variant. tracked_run then makes one
run, feeds all six trackers from it and returns the task values of A8.7.
variant_run makes one run with the tracker of one variant, which the rules
can read. It works for every condition.

Table values (A8.8, A8.9). table_values gives the mean of a group of task
values and its two standard errors.

Arithmetic. F1 is one division of two whole numbers. The mean over the steps
of a task adds the step values one by one, in step order, and divides by the
number of steps. Python's sum() is not used for this. Since Python 3.12 it
corrects the rounding of float sums, so it can end in other digits. A second
implementation that adds in the same way gets the same task values, bit for
bit.

Draws. Nothing here draws. A run draws from its own run streams (A10.4).
"""

import math
from typing import NamedTuple

import numpy as np

from repro_wu.beliefs import VARIANTS, Tracker
from repro_wu.checks import whole_number
from repro_wu.conditions import condition
from repro_wu.readings import check_state, check_visible
from repro_wu.run import run
from repro_wu.state import State
from repro_wu.tasks import EPISODES_PER_TASK, STEPS_PER_EPISODE, visible_pairs
from repro_wu.world import World


class TaskValues(NamedTuple):
    """The four numbers of one task and one tracker variant (A8.5, A8.7).

    mean_f1 and mean_f1z are the means of F1 and F1z over all steps of the
    task. last_f1 and last_f1z are F1 and F1z after its last step. The main
    task value is mean_f1 (A8.7).
    """

    mean_f1: float
    mean_f1z: float
    last_f1: float
    last_f1z: float


class TableValue(NamedTuple):
    """A table value and its two standard errors (A8.8, A8.9).

    sem is taken over the task values, seed_sem over the means of the seeds.
    """

    mean: float
    sem: float
    seed_sem: float


def true_edges(state: State, visible) -> np.ndarray:
    """The true edges among the visible pairs (A8.2).

    A boolean array of shape (n, n), with n the number of visible pairs, in
    the order of visible. Entry [i, j] is True when the graph has an edge
    from visible[i] to visible[j]. An effect that reaches a pair only
    through other variables is not a true edge. state gives the graph
    (State.parents), and its values do not matter. visible is checked as a
    reading checks it.
    """
    state = check_state(state)
    visible = check_visible(visible)
    place = {p: i for i, p in enumerate(visible)}
    out = np.zeros((len(visible), len(visible)), dtype=bool)
    for j, q in enumerate(visible):
        for parent, _ in state.parents[q]:
            if parent in place:
                out[place[parent], j] = True
    return out


def f1_values(true, learned) -> tuple[float, float]:
    """(F1, F1z) of the true and the learned edges (A8.5).

    true and learned are boolean arrays of the same shape. tp is the number
    of entries that are True in both. If neither array has a True entry, the
    result is (1.0, 0.0). Otherwise both numbers are 2 * tp / (number of true
    edges + number of learned edges), one division of two whole numbers.

    TypeError for anything that is not a boolean array, ValueError for
    shapes that differ.
    """
    for name, array in (("true", true), ("learned", learned)):
        if not isinstance(array, np.ndarray) or array.dtype != bool:
            raise TypeError(f"{name} must be a boolean array")
    if true.shape != learned.shape:
        raise ValueError(
            f"true and learned must have the same shape, got {true.shape} and {learned.shape}"
        )
    edges = int(np.count_nonzero(true)) + int(np.count_nonzero(learned))
    if edges == 0:
        return 1.0, 0.0
    tp = int(np.count_nonzero(true & learned))
    f1 = 2 * tp / edges
    return f1, f1


def tracked_run(
    world: World,
    regime: str,
    model: str,
    condition_name: str,
    episodes: int = EPISODES_PER_TASK,
    steps: int = STEPS_PER_EPISODE,
) -> tuple[tuple[TaskValues, ...], ...]:
    """Make one run, feed all six tracker variants from it and score them (A5.9, A8).

    There is one Tracker for every variant of VARIANTS, and it lives for the
    whole run (A5.7). After every step, each tracker gets the record of the
    step (A5.3), and then F1 and F1z of its learned edges are computed
    (A8.6).

    Returns the task values of A8.7. Element [t][k] is the TaskValues of task
    t + 1 and of the variant VARIANTS[k].

    The arguments are those of run, without on_step, and all are checked
    before the first step. A condition with the mark reads_beliefs is refused
    with ValueError: its choices depend on the variant, so it needs one run
    for each variant (A5.9).
    """
    if not isinstance(world, World):
        raise TypeError(f"world must be a World, got {type(world).__name__}")
    cond = condition(condition_name)
    if cond.reads_beliefs:
        raise ValueError(
            f"the rules of the condition {cond.name!r} read the beliefs,"
            " so it needs one run for each tracker variant (A5.9)"
        )
    trackers = tuple(Tracker(variant, regime, model) for variant in VARIANTS)
    episodes = whole_number(episodes, "episodes", lo=1)
    steps = whole_number(steps, "steps", lo=1)

    # The true edges depend only on the graph, so one state serves all tasks.
    state = State(world.graph, world.initial_states[0])
    visible = [visible_pairs(task) for task in world.tasks]
    true = [true_edges(state, pairs) for pairs in visible]
    # For every task and variant: the sums of F1 and F1z over the steps so
    # far, and (F1, F1z) after the latest step.
    sums = [[[0.0, 0.0] for _ in VARIANTS] for _ in world.tasks]
    latest = [[(0.0, 0.0) for _ in VARIANTS] for _ in world.tasks]

    def on_step(task, episode, step, record):
        for k, tracker in enumerate(trackers):
            tracker.update(record, visible[task])
            f1, f1z = f1_values(true[task], tracker.learned(visible[task]))
            sums[task][k][0] += f1
            sums[task][k][1] += f1z
            latest[task][k] = (f1, f1z)

    run(world, regime, model, cond.name, on_step, episodes, steps)
    n = episodes * steps
    return tuple(
        tuple(
            TaskValues(f1_sum / n, f1z_sum / n, f1, f1z)
            for (f1_sum, f1z_sum), (f1, f1z) in zip(sums[task], latest[task], strict=True)
        )
        for task in range(len(world.tasks))
    )


def variant_run(
    world: World,
    regime: str,
    model: str,
    condition_name: str,
    variant,
    episodes: int = EPISODES_PER_TASK,
    steps: int = STEPS_PER_EPISODE,
    on_step=None,
) -> tuple[TaskValues, ...]:
    """Make one run with one tracker variant and score it (A5.9, A8).

    The run gets a new Tracker of the variant, and its rules can read it.
    After every step, after the update of that step, F1 and F1z of the
    learned edges are computed (A8.6).

    Returns the task values of A8.7, one TaskValues for each of the tasks 1
    to 10. If the rules of the condition do not read the beliefs, these are
    the values that tracked_run gives for the variant.

    variant is one of VARIANTS, otherwise ValueError. The other arguments are
    those of run, and all are checked before the first step. on_step is
    called after every step, after the F1 of that step.
    """
    if not isinstance(world, World):
        raise TypeError(f"world must be a World, got {type(world).__name__}")
    tracker = Tracker(variant, regime, model)
    episodes = whole_number(episodes, "episodes", lo=1)
    steps = whole_number(steps, "steps", lo=1)
    if on_step is not None and not callable(on_step):
        raise TypeError(f"on_step must be callable or None, got {type(on_step).__name__}")

    # The true edges depend only on the graph, so one state serves all tasks.
    state = State(world.graph, world.initial_states[0])
    visible = [visible_pairs(task) for task in world.tasks]
    true = [true_edges(state, pairs) for pairs in visible]
    # For every task: the sums of F1 and F1z over the steps so far, and
    # (F1, F1z) after the latest step.
    sums = [[0.0, 0.0] for _ in world.tasks]
    latest = [(0.0, 0.0) for _ in world.tasks]

    def score(task, episode, step, record):
        # run has already updated the tracker with this record.
        f1, f1z = f1_values(true[task], tracker.learned(visible[task]))
        sums[task][0] += f1
        sums[task][1] += f1z
        latest[task] = (f1, f1z)
        if on_step is not None:
            on_step(task, episode, step, record)

    run(world, regime, model, condition_name, score, episodes, steps, tracker)
    n = episodes * steps
    return tuple(
        TaskValues(f1_sum / n, f1z_sum / n, f1, f1z)
        for (f1_sum, f1z_sum), (f1, f1z) in zip(sums, latest, strict=True)
    )


def table_values(values) -> TableValue:
    """The mean of a group of task values and its two standard errors (A8.8, A8.9).

    values is a list of (seed, task value) pairs. mean is the mean of the
    task values. sem is their standard deviation, with n - 1 in the
    denominator, divided by the square root of n. seed_sem is the same over
    the means of the seeds, because the tasks of one seed are not
    independent (A8.9).

    In a group of A8.8 every seed has the same number of tasks. ValueError if
    the numbers differ, or if there are fewer than two seeds, because
    seed_sem needs two. The sums are exact before one final rounding
    (math.fsum), so the order of values does not matter.
    """
    by_seed: dict[int, list[float]] = {}
    for seed, value in values:
        by_seed.setdefault(whole_number(seed, "seed", lo=0), []).append(value)
    if len(by_seed) < 2:
        raise ValueError(f"a table value needs at least two seeds, got {len(by_seed)}")
    sizes = sorted({len(group) for group in by_seed.values()})
    if len(sizes) > 1:
        raise ValueError(f"every seed needs the same number of task values (A8.8), got {sizes}")
    mean, sem = _mean_and_sem([value for group in by_seed.values() for value in group])
    _, seed_sem = _mean_and_sem([math.fsum(group) / len(group) for group in by_seed.values()])
    return TableValue(mean, sem, seed_sem)


def _mean_and_sem(values: list[float]) -> tuple[float, float]:
    """The mean of two or more values and its standard error, with n - 1 (A8.9)."""
    n = len(values)
    mean = math.fsum(values) / n
    sd = math.sqrt(math.fsum((value - mean) ** 2 for value in values) / (n - 1))
    return mean, sd / math.sqrt(n)
