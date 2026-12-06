"""Tests for the initial states and the world of a seed (SPEC.md A2.2, A10.2)."""

import dataclasses

import numpy as np
import pytest

from repro_wu.graph import make_graph
from repro_wu.state import State
from repro_wu.streams import world_streams
from repro_wu.tasks import make_tasks
from repro_wu.world import World, make_initial_states, make_world

# Initial states of task 1 and task 10 of seed 0, by pair index, one line per
# variable in the order strong, weak, noise. Computed once from the recipe of
# A2.2 and A10.3 with numpy 2.5.5, without this package.
SEED_0_TASK_1 = (
    15, 3, 5,  # V1
    3, 14, 8,  # V2
    3, 7, 7,  # V3
    15, 4, 5,  # V4
    1, 14, 1,  # V5
    11, 14, 8,  # V6
    4, 16, 6,  # V7
    12, 13, 9,  # V8
    4, 10, 11,  # V9
    14, 12, 6,  # V10
)
SEED_0_TASK_10 = (
    8, 16, 1,  # V1
    10, 5, 15,  # V2
    10, 9, 6,  # V3
    10, 14, 6,  # V4
    8, 3, 16,  # V5
    10, 11, 1,  # V6
    15, 5, 15,  # V7
    3, 3, 12,  # V8
    11, 16, 2,  # V9
    14, 8, 9,  # V10
)

# Bad seeds, the same as for world_streams.
BAD_SEED_TYPES = [None, True, False, np.True_, 0.0, 1.0, 2.5, np.float64(3.0), "0", "seed", [0]]
NEGATIVE_SEEDS = [-1, -(2**70), np.int64(-1)]


def make(seed):
    return make_initial_states(world_streams(seed).initial_states)


@pytest.fixture(scope="module")
def all_initial_states():
    """Initial states of the seeds 0 to 199. The list index is the seed."""
    return [make(seed) for seed in range(200)]


@pytest.fixture(scope="module")
def pooled_initial_states():
    """Initial states of the seeds 2000 to 3999, for the tests that pool them.

    The pool leaves out the seeds 1000 to 1039. Their worlds are the
    measurement worlds, which only the measuring script uses (A10.9).
    """
    return [make(seed) for seed in range(2000, 4000)]


@pytest.fixture(scope="module")
def worlds():
    """Worlds of the seeds 0 to 29. The list index is the seed."""
    return [make_world(seed) for seed in range(30)]


def test_initial_states_structure_seeds_0_to_199(all_initial_states):
    for seed, states in enumerate(all_initial_states[:200]):
        assert isinstance(states, tuple) and len(states) == 10, seed
        for x0 in states:
            assert isinstance(x0, tuple) and len(x0) == 30, seed
            assert all(type(v) is int and 1 <= v <= 16 for v in x0), seed


def test_same_seed_same_initial_states(all_initial_states):
    for seed in range(30):
        assert make(seed) == all_initial_states[seed], seed


def test_the_ten_initial_states_of_a_seed_all_differ_seeds_2000_to_3999(pooled_initial_states):
    # Stronger than "not all the same": no two tasks share an initial state.
    for seed, states in enumerate(pooled_initial_states, start=2000):
        assert len(set(states)) == 10, seed


def test_draw_layout_seeds_0_to_29():
    for seed in range(30):
        # The one draw of the module docstring, by hand.
        rng = world_streams(seed).initial_states
        x = rng.integers(1, 17, size=(10, 30))
        next_after_draw = rng.random()

        used = world_streams(seed).initial_states
        expected = tuple(tuple(int(v) for v in row) for row in x)
        assert make_initial_states(used) == expected, seed
        assert used.random() == next_after_draw, seed


def test_each_value_is_within_0_003_of_1_16_seeds_2000_to_3999(pooled_initial_states):
    counts = np.bincount(np.array(pooled_initial_states).ravel(), minlength=17)
    total = 2000 * 10 * 30
    # 17 bins and none for 0: every value lies in 1..16.
    assert len(counts) == 17 and counts[0] == 0 and counts.sum() == total
    for v in range(1, 17):
        assert abs(counts[v] / total - 1 / 16) <= 0.003, v


def test_pinned_initial_states_of_seed_0():
    states = make(0)
    assert states[0] == SEED_0_TASK_1
    assert states[9] == SEED_0_TASK_10


def test_make_world_builds_each_part_from_its_own_stream(worlds):
    for seed, world in enumerate(worlds):
        streams = world_streams(seed)
        assert isinstance(world, World), seed
        assert world.seed == seed and type(world.seed) is int, seed
        assert world.graph == make_graph(streams.graph), seed
        assert world.tasks == make_tasks(streams.tasks), seed
        assert world.initial_states == make_initial_states(streams.initial_states), seed


def test_same_seed_same_world(worlds):
    for seed in range(30):
        assert make_world(seed) == worlds[seed], seed


def test_a_numpy_integer_seed_gives_the_same_world():
    world = make_world(np.int64(3))
    assert world == make_world(3)
    assert type(world.seed) is int


def test_the_30_worlds_are_all_different(worlds):
    assert len(set(worlds)) == 30
    # Each part differs on its own too, so the worlds differ by more than
    # their seed.
    assert len({w.graph for w in worlds}) == 30
    assert len({w.tasks for w in worlds}) == 30
    assert len({w.initial_states for w in worlds}) == 30


def test_a_world_cannot_be_changed(worlds):
    world = worlds[0]
    for field in ("seed", "graph", "tasks", "initial_states"):
        with pytest.raises(dataclasses.FrozenInstanceError):
            setattr(world, field, None)
        with pytest.raises(dataclasses.FrozenInstanceError):
            delattr(world, field)
    # The parts are tuples and a frozen Graph, so they cannot be changed in
    # place either.
    with pytest.raises(TypeError):
        world.tasks[0] = ()
    with pytest.raises(TypeError):
        world.initial_states[0] = ()
    with pytest.raises(TypeError):
        world.initial_states[0][0] = 5
    with pytest.raises(dataclasses.FrozenInstanceError):
        world.graph.order = ()
    assert world == make_world(0)


def test_a_state_can_be_built_from_every_initial_state_seeds_0_to_29(worlds):
    for seed, world in enumerate(worlds):
        for t, x0 in enumerate(world.initial_states):
            state = State(world.graph, x0)
            assert state.x.tolist() == list(x0), (seed, t)


@pytest.mark.parametrize("bad", BAD_SEED_TYPES)
def test_make_world_bad_seed_type(bad):
    with pytest.raises(TypeError):
        world_streams(bad)
    with pytest.raises(TypeError):
        make_world(bad)


@pytest.mark.parametrize("bad", NEGATIVE_SEEDS)
def test_make_world_negative_seed(bad):
    with pytest.raises(ValueError):
        world_streams(bad)
    with pytest.raises(ValueError):
        make_world(bad)


@pytest.mark.parametrize(
    "bad", [np.random, np.random.RandomState(0), np.random.PCG64(0), 0, None]
)
def test_make_initial_states_needs_a_generator(bad):
    with pytest.raises(TypeError):
        make_initial_states(bad)
