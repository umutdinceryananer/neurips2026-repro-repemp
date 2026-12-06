"""Tests for the task generator (SPEC.md A4, items 1 to 5)."""

import numpy as np
import pytest

from repro_wu import tasks as tasks_module
from repro_wu.graph import make_graph
from repro_wu.streams import world_streams
from repro_wu.tasks import keep_and_new, make_tasks, visible_pairs

# (keep, new) of A4.4, written by hand. KEEP_NEW[previous size][size].
KEEP_NEW = {
    4: {4: (2, 2), 5: (2, 3), 6: (2, 4), 7: (2, 5)},
    5: {4: (2, 2), 5: (2, 3), 6: (2, 4), 7: (2, 5)},
    6: {4: (3, 1), 5: (3, 2), 6: (3, 3), 7: (3, 4)},
    7: {4: (3, 1), 5: (3, 2), 6: (3, 3), 7: (4, 3)},
}

# The ten tasks of seed 0. Computed once from the recipe of A4 and A10.3 with
# numpy 2.5.5, without this package.
SEED_0_TASKS = (
    (2, 3, 4, 5, 7, 8),  # task 1: V3 V4 V5 V6 V8 V9
    (4, 6, 7, 8, 9),  # task 2: V5 V7 V8 V9 V10
    (0, 2, 5, 6, 7),  # task 3: V1 V3 V6 V7 V8
    (0, 1, 2, 3, 4, 8, 9),  # task 4: V1 V2 V3 V4 V5 V9 V10
    (1, 2, 5, 6, 7, 9),  # task 5: V2 V3 V6 V7 V8 V10
    (0, 3, 4, 6, 7, 9),  # task 6: V1 V4 V5 V7 V8 V10
    (2, 3, 4, 7),  # task 7: V3 V4 V5 V8
    (2, 5, 7, 8),  # task 8: V3 V6 V8 V9
    (5, 6, 8, 9),  # task 9: V6 V7 V9 V10
    (0, 4, 5, 7, 9),  # task 10: V1 V5 V6 V8 V10
)


def make(seed):
    return make_tasks(world_streams(seed).tasks)


@pytest.fixture(scope="module")
def all_tasks():
    """Tasks of the seeds 0 to 199. The list index is the seed."""
    return [make(seed) for seed in range(200)]


@pytest.fixture(scope="module")
def pooled_tasks():
    """Tasks of the seeds 2000 to 3999, for the tests that pool them.

    The pool leaves out the seeds 1000 to 1039. Their worlds are the
    measurement worlds, which only the measuring script uses (A10.9).
    """
    return [make(seed) for seed in range(2000, 4000)]


def test_constants():
    assert tasks_module.N_TASKS == 10
    assert tasks_module.N_TRAINING_TASKS == 5
    assert tasks_module.N_HELD_OUT_TASKS == 5
    assert tasks_module.TASK_SIZES == (4, 5, 6, 7)
    assert tasks_module.EPISODES_PER_TASK == 10
    assert tasks_module.STEPS_PER_EPISODE == 100


@pytest.mark.parametrize("previous_size", [4, 5, 6, 7])
@pytest.mark.parametrize("size", [4, 5, 6, 7])
def test_keep_and_new(previous_size, size):
    keep, new = keep_and_new(previous_size, size)
    assert (keep, new) == KEEP_NEW[previous_size][size]
    assert type(keep) is int and type(new) is int


def test_keep_and_new_errors():
    for bad in ((3, 5), (8, 5), (5, 3), (5, 8)):
        with pytest.raises(ValueError):
            keep_and_new(*bad)
    for bad in ((5.0, 5), (5, 5.0), (True, 5), (None, 5)):
        with pytest.raises(TypeError):
            keep_and_new(*bad)


def test_same_seed_same_tasks(all_tasks):
    for seed in range(30):
        assert make(seed) == all_tasks[seed], seed


def test_tasks_of_seeds_0_to_29_are_not_all_the_same(all_tasks):
    assert len(set(all_tasks[:30])) > 1


def test_structure_seeds_0_to_199(all_tasks):
    for seed, ts in enumerate(all_tasks[:200]):
        assert isinstance(ts, tuple) and len(ts) == 10, seed
        for task in ts:
            assert isinstance(task, tuple), seed
            assert all(type(v) is int for v in task), seed
            assert 4 <= len(task) <= 7, seed
            assert len(set(task)) == len(task), seed
            assert list(task) == sorted(task), seed
            assert all(0 <= v <= 9 for v in task), seed
        for before, task in zip(ts, ts[1:]):
            keep, new = KEEP_NEW[len(before)][len(task)]
            assert len(set(task) & set(before)) == keep, seed
            assert len(set(task) - set(before)) == new, seed


def test_visible_pairs():
    assert visible_pairs((0, 3, 9)) == (0, 1, 2, 9, 10, 11, 27, 28, 29)
    assert visible_pairs((1, 2, 5, 6)) == (3, 4, 5, 6, 7, 8, 15, 16, 17, 18, 19, 20)


def test_visible_pairs_of_the_tasks_seeds_0_to_199(all_tasks):
    for seed, ts in enumerate(all_tasks[:200]):
        for task in ts:
            pairs = visible_pairs(task)
            assert isinstance(pairs, tuple), seed
            assert len(pairs) == 3 * len(task), seed
            assert list(pairs) == sorted(pairs), seed
            assert set(pairs) == {3 * v + k for v in task for k in range(3)}, seed


def test_visible_pairs_errors():
    for bad in ((1, 1, 2, 3), (0, 10), (-1, 2), (3, 1, 2)):
        with pytest.raises(ValueError):
            visible_pairs(bad)
    for bad in ((1.0, 2), (True, 2)):
        with pytest.raises(TypeError):
            visible_pairs(bad)


def test_draw_layout_seeds_0_to_29():
    for seed in range(30):
        # The eleven draws of the module docstring, by hand.
        rng = world_streams(seed).tasks
        sizes = rng.integers(4, 8, size=10)
        perms = [rng.permutation(10) for _ in range(10)]
        next_after_draws = rng.random()
        expected = []
        for t in range(10):
            perm = perms[t].tolist()
            size = int(sizes[t])
            if t == 0:
                chosen = perm[:size]
            else:
                before = set(expected[-1])
                keep, new = KEEP_NEW[len(before)][size]
                chosen = [v for v in perm if v in before][:keep] + [
                    v for v in perm if v not in before
                ][:new]
            expected.append(tuple(sorted(chosen)))

        used = world_streams(seed).tasks
        assert make_tasks(used) == tuple(expected), seed
        assert used.random() == next_after_draws, seed


def test_pinned_tasks_of_seed_0():
    assert make(0) == SEED_0_TASKS


def test_each_size_is_23_to_27_percent_seeds_2000_to_3999(pooled_tasks):
    sizes = [len(task) for ts in pooled_tasks for task in ts]
    for size in (4, 5, 6, 7):
        assert 0.23 <= sizes.count(size) / len(sizes) <= 0.27, size


def test_each_variable_in_45_to_65_percent_of_first_tasks_seeds_2000_to_3999(pooled_tasks):
    for v in range(10):
        share = sum(v in ts[0] for ts in pooled_tasks) / len(pooled_tasks)
        assert 0.45 <= share <= 0.65, v


def test_later_task_keeps_40_to_55_percent_on_average_seeds_2000_to_3999(pooled_tasks):
    shares = [
        len(set(task) & set(before)) / len(before)
        for ts in pooled_tasks
        for before, task in zip(ts, ts[1:])
    ]
    assert 0.40 <= sum(shares) / len(shares) <= 0.55


def test_tasks_do_not_depend_on_the_graph_stream():
    for seed in range(30):
        streams = world_streams(seed)
        make_graph(streams.graph)
        streams.graph.random(1000)
        assert make_tasks(streams.tasks) == make(seed), seed


@pytest.mark.parametrize("bad", [np.random, np.random.RandomState(0), 0, None])
def test_make_tasks_needs_a_generator(bad):
    with pytest.raises(TypeError):
        make_tasks(bad)
