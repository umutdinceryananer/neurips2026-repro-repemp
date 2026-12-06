"""Tests for the noisy readings (SPEC.md A9, A10.7)."""

import functools
import math

import numpy as np
import pytest

from repro_wu.graph import Edge, Graph, make_graph
from repro_wu.levels import LEVELS, N_BINS, level_bin
from repro_wu.readings import (
    DEFAULT_NOISE_MODEL,
    NOISE_MODELS,
    check_state,
    check_visible,
    mechanism_values,
    noisy_values,
    observation_values,
    reading,
)
from repro_wu.regimes import REGIMES, noise_sd, regime_id
from repro_wu.state import State
from repro_wu.streams import run_streams, world_streams
from repro_wu.tasks import visible_pairs

# The hand-made example: the graph of the example in tests/test_state.py,
# with x0 = 8 for all 30 pairs.
V1S, V2S, V3S, V3W, V4S, V5W = 0, 3, 6, 7, 9, 13
EXAMPLE_GRAPH = Graph(
    order=tuple(range(10)),
    edges=(
        Edge(0, 1, "strong", 0.5),  # V1.strong -> V2.strong
        Edge(0, 2, "strong", 0.75),  # V1.strong -> V3.strong
        Edge(1, 2, "weak", -0.8),  # V2.strong -> V3.weak
        Edge(1, 3, "strong", 0.6),  # V2.strong -> V4.strong
        Edge(3, 4, "weak", 0.5),  # V4.strong -> V5.weak
    ),
)

# The pairs with parents in graph order. The eps tuples are in this order.
WITH_PARENTS = (V2S, V3S, V3W, V4S, V5W)

# "mechanism", values of V1.s V2.s V3.s V3.w V4.s V5.w. A pair that is not
# in the table holds its stored value, which is 8 for all of them.
COLUMNS = (V1S, V2S, V3S, V3W, V4S, V5W)
EPS_A = (1.6, -0.7, 0.4, -2.5, 0.2)
EPS_B = (9.0, -9.0, 0.3, 4.4, -0.49)
ROW_A = (8, 10, 7, 7, 7, 8)  # start, eps a
ROW_B = (8, 16, 1, 2, 16, 12)  # start, eps b
STORED_AFTER_SET = (8, 2, 8, 13, 4, 6)  # after V2.strong is set to 2
ROW_C = (8, 2, 7, 13, 2, 5)  # eps a, set pair V2.strong
ROW_D = (8, 4, 7, 12, 3, 6)  # eps a, no set pair

# "observation", on the state after the intervention. visible is the nine
# pairs of V2, V3 and V4, sorted.
OBS_VISIBLE = (3, 4, 5, 6, 7, 8, 9, 10, 11)
OBS_STORED = (2, 8, 8, 8, 13, 8, 4, 8, 8)
OBS_EPS = (0.4, -0.6, 2.5, -1.5, 8.2, -9.0, 0.49, -0.5, 1.5)
OBS_NOISY = (2, 7, 11, 7, 16, 1, 4, 8, 10)
OBS_BINS = {
    "coarse": (1, 1, 2, 1, 2, 1, 1, 1, 2),
    "medium": (1, 2, 3, 2, 4, 1, 1, 2, 3),
    "fine": (1, 4, 6, 4, 8, 1, 2, 4, 5),
}


def with_row(columns, row):
    """All 30 values: the row in its columns and 8 everywhere else."""
    v = np.full(30, 8, dtype=np.int64)
    v[list(columns)] = row
    return v


def example_after_set():
    """The state of the hand-made example after V2.strong is set to 2."""
    state = State(EXAMPLE_GRAPH, [8] * 30)
    state.intervene(V2S, 2)
    return state


class FixedNormals(np.random.Generator):
    """A numpy Generator whose standard_normal gives fixed numbers.

    Only for the hand-made example, to send known eps through reading.
    """

    def __init__(self, normals):
        super().__init__(np.random.PCG64(0))
        self.normals = np.array(normals, dtype=np.float64)

    def standard_normal(self, size=None, dtype=np.float64, out=None):
        assert size == len(self.normals)
        return self.normals.copy()


# Random inputs. All of them come from numpy.random.default_rng(2000 + seed).


@functools.cache
def graph_of(seed):
    """The graph of the seed. A Graph is frozen, so it can be shared."""
    return make_graph(world_streams(seed).graph)


def random_window(rng):
    """visible_pairs of a random task of 4 to 7 variables."""
    size = int(rng.integers(4, 8))
    return visible_pairs(tuple(sorted(rng.choice(10, size=size, replace=False).tolist())))


def walk(seed, n_steps=50):
    """Random states of the graph of the seed.

    Yields (state, set_pair, visible, rng): first the start, with set_pair
    None, then the state after each of n_steps random interventions, with
    the pair that was set. rng is numpy.random.default_rng(2000 + seed).
    x0, the interventions and the windows are drawn from it before the first
    yield, so the states do not depend on what a test draws from rng later.
    The same State object is changed between the yields.
    """
    graph = graph_of(seed)
    rng = np.random.default_rng(2000 + seed)
    x0 = rng.integers(1, 17, size=30)
    pairs = rng.integers(0, 30, size=n_steps).tolist()
    values = rng.integers(1, 17, size=n_steps).tolist()
    windows = [random_window(rng) for _ in range(n_steps + 1)]
    state = State(graph, x0)
    yield state, None, windows[0], rng
    for k, (pair, value) in enumerate(zip(pairs, values), start=1):
        state.intervene(pair, value)
        yield state, pair, windows[k], rng


def set_pairs(set_pair):
    """The set pairs to try: none, and the pair that was set, if there is one."""
    return (None,) if set_pair is None else (None, set_pair)


def mechanism_by_hand(graph, x, e, eps, set_pair):
    """A9.2 rebuilt from the edges of the graph, without the State methods.

    Graph order of the pairs (A1.5), parents in graph order, eps to the
    pairs with parents in graph order (A10.7), (e + sum) + eps, rounded half
    up and clipped (A2.5).
    """
    order = graph.pair_order()
    place = {p: i for i, p in enumerate(order)}
    parents = {p: [] for p in range(30)}
    for edge in graph.edges:
        child = 3 * edge.child + (0 if edge.child_property == "strong" else 1)
        parents[child].append((3 * edge.parent, edge.weight))
    v = [int(value) for value in x]
    with_parents = [p for p in order if parents[p]]
    for k, p in enumerate(with_parents):
        if p == set_pair:
            continue
        s = 0.0
        for q, w in sorted(parents[p], key=lambda qw: place[qw[0]]):
            s += w * v[q]
        v[p] = min(max(math.floor((e[p] + s) + eps[k] + 0.5), 1), 16)
    return v


def observation_by_hand(x, eps, visible):
    """A9.5 rebuilt: round half up and clip (A2.5), visible pairs only."""
    v = [int(value) for value in x]
    for k, p in enumerate(visible):
        v[p] = min(max(math.floor(v[p] + eps[k] + 0.5), 1), 16)
    return v


def rebuild_values(state, model, sd, rng, visible, set_pair):
    """The noisy values, rebuilt from the one draw of the module docstring
    and the two functions that draw nothing."""
    if model == "mechanism":
        eps = sd * rng.standard_normal(len(state.pairs_with_parents))
        return mechanism_values(state, eps, set_pair)
    eps = sd * rng.standard_normal(len(visible))
    return observation_values(state, eps, visible)


def rebuild_reading(state, visible, level, regime, model, rng, set_pair):
    values = rebuild_values(state, model, noise_sd(regime, level), rng, visible, set_pair)
    return level_bin(level, values[list(visible)])


def fresh_rng():
    return np.random.default_rng(7)


def drew_nothing(rng):
    """True if the next number of rng is the first number of a fresh one."""
    return rng.random() == fresh_rng().random()


def test_noise_models_and_the_default():
    # A9.5, A9.8. The order of the two names is kept, so it does not put the
    # default first.
    assert NOISE_MODELS == ("mechanism", "observation")
    assert DEFAULT_NOISE_MODEL == "observation"


# The hand-made example


def test_hand_made_example_mechanism():
    state = State(EXAMPLE_GRAPH, [8] * 30)
    assert state.pairs_with_parents == WITH_PARENTS
    for eps, row in ((EPS_A, ROW_A), (EPS_B, ROW_B)):
        got = mechanism_values(state, eps)
        assert type(got) is np.ndarray and got.dtype == np.int64
        np.testing.assert_array_equal(got, with_row(COLUMNS, row))
    # Row a: V3.weak is 7 because it comes from the noisy V2.strong 10. From
    # the stored 8, which V2.strong keeps as a set pair, it would be 8.
    assert mechanism_values(state, EPS_A, set_pair=V2S)[V3W] == 8

    state.intervene(V2S, 2)
    np.testing.assert_array_equal(state.x, with_row(COLUMNS, STORED_AFTER_SET))
    np.testing.assert_array_equal(
        mechanism_values(state, EPS_A, set_pair=V2S), with_row(COLUMNS, ROW_C)
    )
    np.testing.assert_array_equal(mechanism_values(state, EPS_A), with_row(COLUMNS, ROW_D))


def test_the_additions_come_in_the_order_e_plus_sum_then_eps():
    # V3.strong at the start: e = 8 - 0.75 * 8 = 2.0 and the parent sum is
    # 0.75 * 8 = 6.0, both exact. With this eps the two orders of the
    # additions fall on the two sides of the tie 9.5.
    eps = 1.499999999999999
    assert (2.0 + 6.0) + eps < 9.5 <= 2.0 + (6.0 + eps)
    state = State(EXAMPLE_GRAPH, [8] * 30)
    assert state.e[V3S] == 2.0 and state.parent_sum(V3S, state.x) == 6.0
    assert mechanism_values(state, (0.0, eps, 0.0, 0.0, 0.0))[V3S] == 9


def test_hand_made_example_observation():
    state = example_after_set()
    assert visible_pairs((1, 2, 3)) == OBS_VISIBLE
    np.testing.assert_array_equal(state.x[list(OBS_VISIBLE)], OBS_STORED)
    expected = state.x
    expected[list(OBS_VISIBLE)] = OBS_NOISY
    got = observation_values(state, OBS_EPS, OBS_VISIBLE)
    assert type(got) is np.ndarray and got.dtype == np.int64
    np.testing.assert_array_equal(got, expected)
    # The ties 8 + 2.5, 8 - 1.5, 8 - 0.5 and 8 + 1.5 go up.
    assert got[5] == 11 and got[6] == 7 and got[10] == 8 and got[11] == 10
    # visible in another order gives the same values.
    np.testing.assert_array_equal(
        observation_values(state, OBS_EPS[::-1], OBS_VISIBLE[::-1]), expected
    )


# Each regime with an sd that is a power of 2, so sd * (eps / sd) == eps.
@pytest.mark.parametrize(
    ("level", "regime"), [("coarse", "R-medium"), ("medium", "R-medium"), ("fine", "R-fine")]
)
def test_hand_made_example_bins_through_reading(level, regime):
    sd = noise_sd(regime, level)
    assert sd in (0.5, 2.0)
    normals = [d / sd for d in OBS_EPS]
    got = reading(example_after_set(), OBS_VISIBLE, level, regime, "observation",
                  FixedNormals(normals))
    assert type(got) is np.ndarray and got.dtype == np.int64
    np.testing.assert_array_equal(got, OBS_BINS[level])
    # The same bins come from level_bin of the noisy values of the table.
    np.testing.assert_array_equal(level_bin(level, OBS_NOISY), OBS_BINS[level])
    # visible in another order gives the bins in that order.
    got = reading(example_after_set(), OBS_VISIBLE[::-1], level, regime, "observation",
                  FixedNormals(normals[::-1]))
    np.testing.assert_array_equal(got, OBS_BINS[level][::-1])


# Random states of the graphs of seeds 0 to 29


@pytest.mark.parametrize("seed", range(30))
def test_eps_all_0_gives_back_the_stored_values(seed):
    for state, set_pair, visible, _ in walk(seed):
        stored = state.x
        zeros = np.zeros(len(state.pairs_with_parents))
        for sp in set_pairs(set_pair):
            np.testing.assert_array_equal(mechanism_values(state, zeros, sp), stored)
        np.testing.assert_array_equal(
            observation_values(state, np.zeros(len(visible)), visible), stored
        )


@pytest.mark.parametrize("seed", range(30))
def test_mechanism_with_random_eps(seed):
    graph = graph_of(seed)
    changed = 0
    for state, set_pair, _, rng in walk(seed):
        stored = state.x
        without_parents = [p for p in range(30) if p not in state.pairs_with_parents]
        for sp in set_pairs(set_pair):
            eps = rng.normal(0.0, 3.0, size=len(state.pairs_with_parents))
            v = mechanism_values(state, eps, sp)
            assert v.dtype == np.int64 and v.shape == (30,)
            assert v.min() >= 1 and v.max() <= 16
            np.testing.assert_array_equal(v[without_parents], stored[without_parents])
            assert v.tolist() == mechanism_by_hand(graph, stored, state.e, eps, sp)
            changed += int(np.count_nonzero(v != stored))
            if sp is None:
                continue
            assert v[sp] == stored[sp]
            if sp in state.pairs_with_parents:
                # The eps of the set pair is not used.
                other = eps.copy()
                other[state.pairs_with_parents.index(sp)] += 100.0
                np.testing.assert_array_equal(mechanism_values(state, other, sp), v)
    assert changed > 0


@pytest.mark.parametrize("seed", range(30))
def test_observation_with_random_eps(seed):
    changed = 0
    for state, _, visible, rng in walk(seed):
        stored = state.x
        hidden = [p for p in range(30) if p not in visible]
        eps = rng.normal(0.0, 3.0, size=len(visible))
        v = observation_values(state, eps, visible)
        assert v.dtype == np.int64 and v.shape == (30,)
        assert v.min() >= 1 and v.max() <= 16
        np.testing.assert_array_equal(v[hidden], stored[hidden])
        assert v.tolist() == observation_by_hand(stored, eps, visible)
        changed += int(np.count_nonzero(v != stored))
    assert changed > 0


@pytest.mark.parametrize("seed", range(30))
def test_draw_layout(seed):
    # noise and again are two copies of the same stream. noisy_values draws
    # from noise, and the rebuild makes the one draw of the module docstring
    # from again. Both must then give the same next number.
    noise = run_streams(seed, 2, 0).noise
    again = run_streams(seed, 2, 0).noise
    hidden_with_parents = set_with_parents = 0
    for state, set_pair, visible, rng in walk(seed):
        sd = float(rng.choice([0.5, 2.0, 3.0]))
        for model in NOISE_MODELS:
            for sp in set_pairs(set_pair):
                got = noisy_values(state, model, sd, noise, visible, sp)
                assert got.dtype == np.int64 and got.shape == (30,)
                np.testing.assert_array_equal(
                    got, rebuild_values(state, model, sd, again, visible, sp)
                )
                assert noise.random() == again.random()
                if model == "mechanism":
                    hidden_with_parents += any(p not in visible for p in state.pairs_with_parents)
                    set_with_parents += sp in state.pairs_with_parents
    # The layout also held when a hidden pair had parents and when the set
    # pair had parents.
    assert hidden_with_parents > 0 and set_with_parents > 0


@pytest.mark.parametrize("model", NOISE_MODELS)
def test_two_readings_in_a_row_use_two_draws_in_a_row(model):
    # A step: one reading before the intervention and one after it.
    for seed in range(30):
        rng = np.random.default_rng(2000 + seed)
        state = State(graph_of(seed), rng.integers(1, 17, size=30))
        visible = random_window(rng)
        pair = int(rng.choice(visible))
        value = int(rng.integers(1, 17))
        level, regime = LEVELS[seed % 3], REGIMES[seed % 4]
        noise = run_streams(seed, regime_id(regime), 0).noise
        again = run_streams(seed, regime_id(regime), 0).noise
        before = reading(state, visible, level, regime, model, noise)
        expected_before = rebuild_reading(state, visible, level, regime, model, again, None)
        state.intervene(pair, value)
        after = reading(state, visible, level, regime, model, noise, set_pair=pair)
        expected_after = rebuild_reading(state, visible, level, regime, model, again, pair)
        np.testing.assert_array_equal(before, expected_before)
        np.testing.assert_array_equal(after, expected_after)
        assert noise.random() == again.random()


@pytest.mark.parametrize("seed", range(30))
def test_a_reading_never_changes_the_state(seed):
    noise = run_streams(seed, 2, 0).noise
    for state, set_pair, visible, rng in walk(seed):
        x, e = state.x, state.e
        for model in NOISE_MODELS:
            for level in LEVELS:
                reading(state, visible, level, "R-medium", model, noise, set_pair)
            values = noisy_values(state, model, 3.0, noise, visible, set_pair)
            # The values are a new array, not a view of the state.
            values[:] = 99
        mechanism_values(state, rng.normal(0.0, 3.0, len(state.pairs_with_parents)), set_pair)
        observation_values(state, rng.normal(0.0, 3.0, len(visible)), visible)
        np.testing.assert_array_equal(state.x, x)
        np.testing.assert_array_equal(state.e, e)  # nan where e is nan


@pytest.mark.parametrize("model", NOISE_MODELS)
@pytest.mark.parametrize("regime", REGIMES)
@pytest.mark.parametrize("level", LEVELS)
def test_reading_is_the_level_bins_of_the_noisy_values(level, regime, model):
    seen = set()
    for seed in range(30):
        noise = run_streams(seed, regime_id(regime), 0).noise
        again = run_streams(seed, regime_id(regime), 0).noise
        for state, set_pair, visible, _ in walk(seed, n_steps=5):
            got = reading(state, visible, level, regime, model, noise, set_pair)
            assert type(got) is np.ndarray and got.dtype == np.int64
            assert got.shape == (len(visible),)
            expected = rebuild_reading(state, visible, level, regime, model, again, set_pair)
            np.testing.assert_array_equal(got, expected)
            assert got.min() >= 1 and got.max() <= N_BINS[level]
            seen.update(got.tolist())
        assert noise.random() == again.random()
    # Every bin of the level was seen, so the range check above has teeth.
    assert seen == set(range(1, N_BINS[level] + 1))


def test_size_of_the_noise_in_the_observation_model():
    state = State(EXAMPLE_GRAPH, [8] * 30)
    rng = np.random.default_rng(2000)
    values = np.array(
        [noisy_values(state, "observation", 2.0, rng, (V1S,))[V1S] for _ in range(20_000)]
    )
    assert abs(values.mean() - 8) <= 0.06
    # 4 for the noise, plus 1/12 for the rounding.
    assert abs(values.var() - (4 + 1 / 12)) <= 0.2


@pytest.mark.parametrize("model", NOISE_MODELS)
def test_sd_0_gives_back_the_stored_values_and_still_makes_its_draw(model):
    state = example_after_set()
    rng = fresh_rng()
    got = noisy_values(state, model, 0, rng, OBS_VISIBLE, V2S)
    np.testing.assert_array_equal(got, state.x)
    alone = fresh_rng()
    alone.standard_normal(5 if model == "mechanism" else 9)
    assert rng.random() == alone.random()


def test_numpy_inputs_work_like_plain_ones():
    state = example_after_set()
    numpy_visible = tuple(np.int64(p) for p in OBS_VISIBLE)
    plain = observation_values(state, OBS_EPS, OBS_VISIBLE)
    np.testing.assert_array_equal(observation_values(state, OBS_EPS, numpy_visible), plain)
    np.testing.assert_array_equal(
        observation_values(state, np.array(OBS_EPS), np.array(OBS_VISIBLE)), plain
    )
    np.testing.assert_array_equal(
        mechanism_values(state, np.array(EPS_A), np.int64(V2S)),
        mechanism_values(state, EPS_A, V2S),
    )
    a = reading(state, numpy_visible, np.str_("fine"), np.str_("R-fine"),
                np.str_("mechanism"), fresh_rng(), np.int64(V2S))
    b = reading(state, OBS_VISIBLE, "fine", "R-fine", "mechanism", fresh_rng(), V2S)
    np.testing.assert_array_equal(a, b)
    for sd in (np.float64(2.0), np.float32(2.0), np.int64(2), 2):
        np.testing.assert_array_equal(
            noisy_values(state, "observation", sd, fresh_rng(), OBS_VISIBLE),
            noisy_values(state, "observation", 2.0, fresh_rng(), OBS_VISIBLE),
        )


# Errors. A call of noisy_values or reading that raises draws nothing.

BAD_PAIRS = [
    (-1, ValueError), (30, ValueError), (2**70, ValueError), (np.int64(30), ValueError),
    (2.5, TypeError), (3.0, TypeError), (True, TypeError), ("3", TypeError),
]
BAD_VISIBLE = [
    ((3, 4, 30), ValueError, r"^visible pair "),
    ((-1, 3, 4), ValueError, r"^visible pair "),
    ((np.int64(30),), ValueError, r"^visible pair "),
    ((3, 4.0), TypeError, r"^visible pair "),
    ((True, 4), TypeError, r"^visible pair "),
    (("3",), TypeError, r"^visible pair "),
    ((3, 3, 4), ValueError, r"^visible holds a pair twice"),
    ((3, np.int64(3)), ValueError, r"^visible holds a pair twice"),
    (None, TypeError, None),
    (5, TypeError, None),
]


@pytest.mark.parametrize("bad", ["Mechanism", "observe", "", "flat", "medium", None, 0, True])
def test_unknown_model_raises(bad):
    rng = fresh_rng()
    state = example_after_set()
    with pytest.raises(ValueError, match=r"^unknown noise model "):
        noisy_values(state, bad, 1.0, rng, OBS_VISIBLE)
    with pytest.raises(ValueError, match=r"^unknown noise model "):
        reading(state, OBS_VISIBLE, "medium", "R-medium", bad, rng)
    assert drew_nothing(rng)


@pytest.mark.parametrize("bad", ["R-Medium", "", "medium", "mechanism", None, 2])
def test_unknown_regime_raises(bad):
    rng = fresh_rng()
    with pytest.raises(ValueError, match=r"^unknown regime "):
        reading(example_after_set(), OBS_VISIBLE, "medium", bad, "mechanism", rng)
    assert drew_nothing(rng)


@pytest.mark.parametrize("bad", ["Medium", "", "strong", "R-medium", None, 1])
def test_unknown_level_raises(bad):
    rng = fresh_rng()
    with pytest.raises(ValueError, match=r"^unknown level "):
        reading(example_after_set(), OBS_VISIBLE, bad, "R-medium", "mechanism", rng)
    assert drew_nothing(rng)


@pytest.mark.parametrize("model", NOISE_MODELS)
@pytest.mark.parametrize(
    ("bad", "error"),
    [
        (-0.5, ValueError), (-1e-300, ValueError), (-np.inf, ValueError),
        (np.inf, ValueError), (np.nan, ValueError), (np.float64(-2.0), ValueError),
        (True, TypeError), (np.True_, TypeError), (None, TypeError),
        ("0.5", TypeError), ([0.5], TypeError),
    ],
)
def test_bad_sd_raises(bad, error, model):
    rng = fresh_rng()
    with pytest.raises(error, match=r"^sd "):
        noisy_values(example_after_set(), model, bad, rng, OBS_VISIBLE)
    assert drew_nothing(rng)


@pytest.mark.parametrize("n", [0, 4, 6, 9, 30])
def test_mechanism_eps_of_the_wrong_length(n):
    with pytest.raises(ValueError, match=r"^eps must hold 5 values, one per pair with parents"):
        mechanism_values(example_after_set(), np.zeros(n))


@pytest.mark.parametrize("n", [0, 5, 8, 10, 30])
def test_observation_eps_of_the_wrong_length(n):
    with pytest.raises(ValueError, match=r"^eps must hold 9 values, one per visible pair"):
        observation_values(example_after_set(), np.zeros(n), OBS_VISIBLE)


def test_eps_of_the_wrong_shape_or_kind():
    state = example_after_set()
    cases = [
        (np.zeros((5, 1)), np.zeros((9, 1)), ValueError, r"^eps must hold "),
        (0.0, 0.0, ValueError, r"^eps must hold "),
        (["a"] * 5, ["a"] * 9, TypeError, r"^eps must hold numbers"),
        ([None] * 5, [None] * 9, TypeError, r"^eps must hold numbers"),
        ([True] * 5, [True] * 9, TypeError, r"^eps must hold numbers"),
        (np.zeros(5, dtype=complex), np.zeros(9, dtype=complex), TypeError, r"^eps must hold numbers"),
        ((0, 0, np.nan, 0, 0), (0,) * 8 + (np.nan,), ValueError, r"^eps values must be finite"),
        ((np.inf, 0, 0, 0, 0), (-np.inf,) + (0,) * 8, ValueError, r"^eps values must be finite"),
    ]
    for mech_eps, obs_eps, error, match in cases:
        with pytest.raises(error, match=match):
            mechanism_values(state, mech_eps)
        with pytest.raises(error, match=match):
            observation_values(state, obs_eps, OBS_VISIBLE)


def test_the_eps_of_the_set_pair_must_be_finite_too():
    # It is not used, but it is part of the draw (A10.7).
    eps = (np.nan,) + EPS_A[1:]
    with pytest.raises(ValueError, match=r"^eps values must be finite"):
        mechanism_values(example_after_set(), eps, set_pair=V2S)


@pytest.mark.parametrize(("bad", "error"), BAD_PAIRS)
def test_bad_set_pair_raises(bad, error):
    state = example_after_set()
    with pytest.raises(error, match=r"^set_pair "):
        mechanism_values(state, EPS_A, bad)
    for model in NOISE_MODELS:
        rng = fresh_rng()
        with pytest.raises(error, match=r"^set_pair "):
            noisy_values(state, model, 1.0, rng, OBS_VISIBLE, bad)
        with pytest.raises(error, match=r"^set_pair "):
            reading(state, OBS_VISIBLE, "medium", "R-medium", model, rng, bad)
        assert drew_nothing(rng)


@pytest.mark.parametrize(("bad", "error", "match"), BAD_VISIBLE)
def test_bad_visible_raises(bad, error, match):
    state = example_after_set()
    with pytest.raises(error, match=match):
        observation_values(state, np.zeros(3), bad)
    for model in NOISE_MODELS:
        rng = fresh_rng()
        with pytest.raises(error, match=match):
            noisy_values(state, model, 1.0, rng, bad)
        with pytest.raises(error, match=match):
            reading(state, bad, "medium", "R-medium", model, rng)
        assert drew_nothing(rng)


@pytest.mark.parametrize("bad", [np.random.RandomState(0), np.random.PCG64(0), np.random, None, 0])
def test_rng_must_be_a_numpy_generator(bad):
    state = example_after_set()
    for model in NOISE_MODELS:
        with pytest.raises(TypeError, match=r"^rng must be a numpy Generator"):
            noisy_values(state, model, 1.0, bad, OBS_VISIBLE)
        with pytest.raises(TypeError, match=r"^rng must be a numpy Generator"):
            reading(state, OBS_VISIBLE, "medium", "R-medium", model, bad)


@pytest.mark.parametrize("bad", [None, EXAMPLE_GRAPH, np.full(30, 8), [8] * 30])
def test_state_must_be_a_state(bad):
    rng = fresh_rng()
    with pytest.raises(TypeError, match=r"^state must be a State"):
        mechanism_values(bad, EPS_A)
    with pytest.raises(TypeError, match=r"^state must be a State"):
        observation_values(bad, OBS_EPS, OBS_VISIBLE)
    with pytest.raises(TypeError, match=r"^state must be a State"):
        noisy_values(bad, "mechanism", 1.0, rng, OBS_VISIBLE)
    with pytest.raises(TypeError, match=r"^state must be a State"):
        reading(bad, OBS_VISIBLE, "medium", "R-medium", "mechanism", rng)
    assert drew_nothing(rng)


# check_state and check_visible, which step.py uses too.


def test_check_state_gives_back_the_same_state():
    state = example_after_set()
    assert check_state(state) is state
    for bad in (None, EXAMPLE_GRAPH, np.full(30, 8), [8] * 30):
        with pytest.raises(TypeError, match=r"^state must be a State"):
            check_state(bad)


def test_check_visible_gives_back_a_tuple_of_plain_ints():
    for given in (OBS_VISIBLE, list(OBS_VISIBLE), iter(OBS_VISIBLE), np.array(OBS_VISIBLE),
                  tuple(np.int64(p) for p in OBS_VISIBLE)):
        out = check_visible(given)
        assert out == OBS_VISIBLE and type(out) is tuple
        assert all(type(p) is int for p in out)
    assert check_visible(OBS_VISIBLE[::-1]) == OBS_VISIBLE[::-1]
    assert check_visible(()) == ()


@pytest.mark.parametrize(("bad", "error", "match"), BAD_VISIBLE)
def test_check_visible_errors(bad, error, match):
    with pytest.raises(error, match=match):
        check_visible(bad)
