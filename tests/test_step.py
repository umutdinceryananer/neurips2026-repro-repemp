"""Tests for one step and the uniform random rules (SPEC.md P8, A3, A9.1, A12)."""

import dataclasses
import functools

import numpy as np
import pytest

from repro_wu.levels import LEVELS, N_BINS
from repro_wu.readings import NOISE_MODELS, reading
from repro_wu.regimes import REGIMES
from repro_wu.state import State
from repro_wu.step import StepRecord, draw_value, take_step, uniform_level, uniform_pair
from repro_wu.streams import run_streams
from repro_wu.tasks import visible_pairs
from repro_wu.world import make_world

# The 18 visible pairs of task 1 of seed 0: the variables V3, V4, V5, V6, V8
# and V9 of worlds/seed_00.json, all three properties, by pair index.
SEED_0_TASK_1_VISIBLE = (6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 21, 22, 23, 24, 25, 26)

# The first five values of draw_value from the values stream, and the first
# five pairs of uniform_pair from the choices stream, with
# SEED_0_TASK_1_VISIBLE, for seed 0, regime 2 and condition 0. Computed once
# from the recipes of A10.4 and of the module docstring with numpy 2.5.5,
# without this package, with the visible pairs taken from the world file.
RUN_0_2_0_VALUES = (12, 7, 13, 3, 16)
RUN_0_2_0_PAIRS = (9, 26, 21, 9, 7)


@functools.cache
def first_task(seed):
    """The graph, the initial state and the visible pairs of task 1 of the seed."""
    world = make_world(seed)
    return world.graph, world.initial_states[0], visible_pairs(world.tasks[0])


def step_inputs(seed, visible, n_steps=100):
    """Level, regime, pair and value of n_steps steps, from default_rng(3000 + seed)."""
    rng = np.random.default_rng(3000 + seed)
    levels = rng.integers(0, len(LEVELS), size=n_steps)
    regimes = rng.integers(0, len(REGIMES), size=n_steps)
    places = rng.integers(0, len(visible), size=n_steps)
    values = rng.integers(1, 17, size=n_steps)
    return [
        (LEVELS[a], REGIMES[b], visible[c], int(d))
        for a, b, c, d in zip(levels, regimes, places, values, strict=True)
    ]


def same_state(state, x, e):
    np.testing.assert_array_equal(state.x, x)
    np.testing.assert_array_equal(state.e, e)


def fresh_noise():
    return run_streams(0, 2, 0).noise


# take_step


@pytest.mark.parametrize("model", NOISE_MODELS)
@pytest.mark.parametrize("seed", range(30))
def test_take_step_against_a_rebuild(seed, model):
    graph, x0, visible = first_task(seed)
    state, twin = State(graph, x0), State(graph, x0)
    # One noise stream for the 100 steps, and a copy of it for the rebuild.
    # The regime changes from step to step only to try all four of them.
    noise, twin_noise = run_streams(seed, 2, 0).noise, run_streams(seed, 2, 0).noise
    for level, regime, pair, value in step_inputs(seed, visible):
        record = take_step(state, visible, level, pair, value, regime, model, noise)
        before = reading(twin, visible, level, regime, model, twin_noise)  # a
        twin.intervene(pair, value)  # b
        after = reading(twin, visible, level, regime, model, twin_noise, set_pair=pair)  # c
        assert record == StepRecord(
            level=level,
            pair=pair,
            value=value,
            before=tuple(before.tolist()),
            after=tuple(after.tolist()),
        )
    same_state(state, twin.x, twin.e)
    assert noise.random() == twin_noise.random()


@pytest.mark.parametrize("model", NOISE_MODELS)
def test_the_record_holds_plain_values_and_cannot_be_changed(model):
    graph, x0, visible = first_task(0)
    state = State(graph, x0)
    noise = fresh_noise()
    for level, regime, pair, value in step_inputs(0, visible, n_steps=20):
        record = take_step(state, visible, np.str_(level), np.int64(pair), np.int8(value),
                           np.str_(regime), np.str_(model), noise)
        assert type(record.level) is str and record.level == level
        assert type(record.pair) is int and record.pair == pair
        assert type(record.value) is int and record.value == value
        for bins in (record.before, record.after):
            assert type(bins) is tuple and len(bins) == len(visible)
            assert all(type(b) is int and 1 <= b <= N_BINS[level] for b in bins)
    for field in ("level", "pair", "value", "before", "after"):
        with pytest.raises(dataclasses.FrozenInstanceError):
            setattr(record, field, None)
    with pytest.raises(TypeError):
        record.before[0] = 1


def test_the_set_pair_holds_its_value_after_the_step():
    graph, x0, visible = first_task(0)
    state = State(graph, x0)
    noise = fresh_noise()
    for level, regime, pair, value in step_inputs(0, visible, n_steps=50):
        take_step(state, visible, level, pair, value, regime, "mechanism", noise)
        assert state.x[pair] == value


def test_a_pair_that_is_not_visible_raises_and_changes_nothing():
    graph, x0, visible = first_task(0)
    assert visible == SEED_0_TASK_1_VISIBLE
    state = State(graph, x0)
    x, e = state.x, state.e
    noise = fresh_noise()
    hidden = [p for p in range(30) if p not in visible]
    assert len(hidden) == 12
    for pair in hidden:
        for model in NOISE_MODELS:
            with pytest.raises(ValueError, match=r"^pair \d+ is not visible"):
                take_step(state, visible, "medium", pair, 5, "R-medium", model, noise)
    same_state(state, x, e)
    assert noise.random() == fresh_noise().random()


# The three draw functions


@pytest.mark.parametrize("seed", range(30))
def test_draw_value_is_the_draw_of_the_docstring(seed):
    rng, again = run_streams(seed, 2, 0).values, run_streams(seed, 2, 0).values
    for _ in range(20):
        value = draw_value(rng)
        assert type(value) is int and value == int(again.integers(1, 17))
        assert rng.random() == again.random()


def test_draw_value_shares_over_160000_draws():
    rng = run_streams(0, 2, 0).values
    counts = np.bincount([draw_value(rng) for _ in range(160_000)], minlength=17)
    assert len(counts) == 17 and counts[0] == 0
    for v in range(1, 17):
        assert abs(counts[v] / 160_000 - 1 / 16) <= 0.003, v


@pytest.mark.parametrize("seed", range(30))
def test_uniform_level_is_the_draw_of_the_docstring(seed):
    rng, again = run_streams(seed, 2, 0).choices, run_streams(seed, 2, 0).choices
    for _ in range(20):
        level = uniform_level(rng)
        assert type(level) is str and level == LEVELS[int(again.integers(0, 3))]
        assert rng.random() == again.random()


def test_uniform_level_shares_over_30000_draws():
    rng = run_streams(0, 2, 0).choices
    levels = [uniform_level(rng) for _ in range(30_000)]
    assert set(levels) == set(LEVELS)
    for level in LEVELS:
        assert abs(levels.count(level) / 30_000 - 1 / 3) <= 0.01, level


@pytest.mark.parametrize("seed", range(30))
def test_uniform_pair_is_the_draw_of_the_docstring(seed):
    _, _, visible = first_task(seed)
    rng, again = run_streams(seed, 2, 0).choices, run_streams(seed, 2, 0).choices
    for _ in range(20):
        pair = uniform_pair(rng, visible)
        assert type(pair) is int and pair in visible
        assert pair == visible[int(again.integers(0, len(visible)))]
        assert rng.random() == again.random()


def test_uniform_pair_shares_over_180000_draws():
    rng = run_streams(0, 2, 0).choices
    counts = dict.fromkeys(SEED_0_TASK_1_VISIBLE, 0)
    for _ in range(180_000):
        counts[uniform_pair(rng, SEED_0_TASK_1_VISIBLE)] += 1
    # Every result was visible, noise pairs (8, 11, 14, 17, 23, 26) included.
    assert sum(counts.values()) == 180_000
    for pair, count in counts.items():
        assert abs(count / 180_000 - 1 / 18) <= 0.003, pair


def test_pinned_values_and_pairs_for_seed_0_regime_2_condition_0():
    streams = run_streams(0, 2, 0)
    assert tuple(draw_value(streams.values) for _ in range(5)) == RUN_0_2_0_VALUES
    visible = first_task(0)[2]
    assert visible == SEED_0_TASK_1_VISIBLE
    assert tuple(uniform_pair(streams.choices, visible) for _ in range(5)) == RUN_0_2_0_PAIRS


def test_level_first_then_pair_on_one_choices_stream():
    # P8: when a step needs both choices, the level is drawn first.
    rng, again = run_streams(0, 2, 0).choices, run_streams(0, 2, 0).choices
    visible = SEED_0_TASK_1_VISIBLE
    for _ in range(50):
        level, pair = uniform_level(rng), uniform_pair(rng, visible)
        assert level == LEVELS[int(again.integers(0, 3))]
        assert pair == visible[int(again.integers(0, len(visible)))]


# Errors. A call that raises changes nothing and draws nothing.

NOT_A_GENERATOR = [np.random.RandomState(0), np.random.PCG64(0), np.random, None, 0]


def check_take_step_raises(error, match, **changes):
    """take_step with some arguments changed must raise and change nothing."""
    graph, x0, visible = first_task(0)
    state = State(graph, x0)
    noise = fresh_noise()
    args = dict(state=state, visible=visible, level="medium", pair=visible[0], value=5,
                regime="R-medium", model="mechanism", noise_rng=noise)
    args.update(changes)
    with pytest.raises(error, match=match):
        take_step(**args)
    same_state(state, State(graph, x0).x, State(graph, x0).e)
    assert noise.random() == fresh_noise().random()


@pytest.mark.parametrize("bad", ["Medium", "", "strong", "R-medium", None, 1])
def test_take_step_bad_level(bad):
    check_take_step_raises(ValueError, r"^unknown level ", level=bad)


@pytest.mark.parametrize("bad", ["R-Medium", "", "medium", None, 2])
def test_take_step_bad_regime(bad):
    check_take_step_raises(ValueError, r"^unknown regime ", regime=bad)


@pytest.mark.parametrize("bad", ["Mechanism", "", "flat", None, 0])
def test_take_step_bad_model(bad):
    check_take_step_raises(ValueError, r"^unknown noise model ", model=bad)


@pytest.mark.parametrize(
    ("bad", "error"),
    [(0, ValueError), (17, ValueError), (-1, ValueError), (2.5, TypeError),
     (5.0, TypeError), (True, TypeError), ("5", TypeError), (None, TypeError)],
)
def test_take_step_bad_value(bad, error):
    check_take_step_raises(error, r"^value ", value=bad)


@pytest.mark.parametrize(
    ("bad", "error"),
    [(-1, ValueError), (30, ValueError), (2.5, TypeError), (True, TypeError), (None, TypeError)],
)
def test_take_step_bad_pair(bad, error):
    check_take_step_raises(error, r"^pair ", pair=bad)


@pytest.mark.parametrize(
    ("bad", "error", "match"),
    [((6, 7, 30), ValueError, r"^visible pair "), ((6, 6, 7), ValueError, r"^visible holds"),
     ((6, 7.0), TypeError, r"^visible pair "), (None, TypeError, None)],
)
def test_take_step_bad_visible(bad, error, match):
    check_take_step_raises(error, match, visible=bad, pair=6)


@pytest.mark.parametrize("bad", [None, np.full(30, 8), first_task(0)[0]])
def test_take_step_needs_a_state(bad):
    noise = fresh_noise()
    with pytest.raises(TypeError, match=r"^state must be a State"):
        take_step(bad, SEED_0_TASK_1_VISIBLE, "medium", 6, 5, "R-medium", "mechanism", noise)
    assert noise.random() == fresh_noise().random()


@pytest.mark.parametrize("bad", NOT_A_GENERATOR)
def test_not_a_generator(bad):
    check_take_step_raises(TypeError, r"^noise_rng must be a numpy Generator", noise_rng=bad)
    with pytest.raises(TypeError, match=r"^rng must be a numpy Generator"):
        draw_value(bad)
    with pytest.raises(TypeError, match=r"^rng must be a numpy Generator"):
        uniform_level(bad)
    with pytest.raises(TypeError, match=r"^rng must be a numpy Generator"):
        uniform_pair(bad, SEED_0_TASK_1_VISIBLE)


@pytest.mark.parametrize("empty", [(), [], iter(())])
def test_uniform_pair_with_an_empty_visible(empty):
    rng = run_streams(0, 2, 0).choices
    with pytest.raises(ValueError, match=r"^visible holds no pair"):
        uniform_pair(rng, empty)
    assert rng.random() == run_streams(0, 2, 0).choices.random()


@pytest.mark.parametrize(
    ("bad", "error"),
    [((6, 30), ValueError), ((6, 6), ValueError), ((6, True), TypeError), (None, TypeError)],
)
def test_uniform_pair_with_a_bad_visible(bad, error):
    rng = run_streams(0, 2, 0).choices
    with pytest.raises(error):
        uniform_pair(rng, bad)
    assert rng.random() == run_streams(0, 2, 0).choices.random()
