"""Tests for the world and run random streams (SPEC.md A10.3, A10.4, A10.6)."""

import numpy as np
import pytest

from repro_wu.regimes import REGIMES, regime_id
from repro_wu.streams import RunStreams, WorldStreams, run_streams, world_streams

FIELDS = ("graph", "tasks", "initial_states")
RUN_FIELDS = ("noise", "values", "choices")

# Bad seeds, for world_streams and run_streams alike.
BAD_SEED_TYPES = [None, True, False, np.True_, 0.0, 1.0, 2.5, np.float64(3.0), "0", "seed", [0]]
NEGATIVE_SEEDS = [-1, -(2**70), np.int64(-1)]

# Bad regime ids and condition ids, with the error each one raises.
BAD_REGIME_IDS = [
    (-1, ValueError), (4, ValueError), (2.5, TypeError), (True, TypeError),
    (np.int64(4), ValueError), (2**64, ValueError), (-(2**70), ValueError),
    (False, TypeError), (np.True_, TypeError), (None, TypeError),
    (2.0, TypeError), ("2", TypeError), ("R-medium", TypeError),
]
BAD_CONDITION_IDS = [
    (-1, ValueError), (2.5, TypeError), (True, TypeError),
    (np.int64(-1), ValueError), (-(2**70), ValueError),
    (False, TypeError), (None, TypeError), (0.0, TypeError), ("0", TypeError),
]

# First random() number of each stream for seed 0. Computed once from the
# recipe of A10.3 with numpy 2.5.5, without this package, and written with
# full precision (repr gives back exactly the same float). A change of the
# recipe, or of the numpy version (A10.8), makes the test below fail.
SEED_0_FIRST = {
    "graph": 0.5651317655614634,
    "tasks": 0.36480310130787075,
    "initial_states": 0.12537320607303704,
}

# First random() number of each run stream for seed 0, regime 2 (R-medium)
# and condition 0. Computed once from the recipe of A10.4 with numpy 2.5.5,
# without this package, and written with full precision.
RUN_0_2_0_FIRST = {
    "noise": 0.6634956575339053,
    "values": 0.41473396161757126,
    "choices": 0.9634387847542628,
}


def test_fields_in_the_order_of_A10_3():
    assert WorldStreams._fields == FIELDS
    assert isinstance(world_streams(0), WorldStreams)


@pytest.mark.parametrize("seed", [0, 1, 29, 30, 12345, 2**64 + 1])
def test_same_seed_gives_same_numbers(seed):
    a = world_streams(seed)
    first = {f: getattr(a, f).random(10) for f in FIELDS}
    # b is built after a was used. Its generators are new and start from
    # the beginning.
    b = world_streams(seed)
    for f in FIELDS:
        assert getattr(b, f) is not getattr(a, f)
        np.testing.assert_array_equal(getattr(b, f).random(10), first[f])


@pytest.mark.parametrize("field", FIELDS)
def test_first_number_differs_between_seeds_0_to_29(field):
    firsts = [getattr(world_streams(seed), field).random() for seed in range(30)]
    assert len(set(firsts)) == 30


@pytest.mark.parametrize("seed", range(30))
def test_three_streams_of_one_seed_differ(seed):
    numbers = np.concatenate([g.random(10) for g in world_streams(seed)])
    assert len(set(numbers.tolist())) == 30


@pytest.mark.parametrize("extra", FIELDS)
def test_extra_draws_leave_the_other_streams_as_they_are(extra):
    used = world_streams(0)
    fresh = world_streams(0)
    getattr(used, extra).random(1000)
    for f in FIELDS:
        x = getattr(used, f).random(10)
        y = getattr(fresh, f).random(10)
        if f == extra:
            assert not np.array_equal(x, y)
        else:
            np.testing.assert_array_equal(x, y)


@pytest.mark.parametrize("seed", [0, 29])
def test_generators_on_pcg64_with_spawn_keys(seed):
    for i, g in enumerate(world_streams(seed)):
        assert type(g) is np.random.Generator
        assert type(g.bit_generator) is np.random.PCG64
        seq = g.bit_generator.seed_seq
        assert seq.entropy == seed
        assert seq.spawn_key == (0, i)


def test_pinned_first_numbers_for_seed_0():
    s = world_streams(0)
    for f in FIELDS:
        assert getattr(s, f).random() == SEED_0_FIRST[f]


@pytest.mark.parametrize("seed", [np.int64(7), np.uint32(7), np.int8(7)])
def test_numpy_integer_seed_gives_the_same_streams(seed):
    a = world_streams(seed)
    b = world_streams(7)
    for f in FIELDS:
        np.testing.assert_array_equal(getattr(a, f).random(10), getattr(b, f).random(10))
    assert type(a.graph.bit_generator.seed_seq.entropy) is int


@pytest.mark.parametrize("bad", BAD_SEED_TYPES)
def test_bad_seed_type_raises_type_error(bad):
    with pytest.raises(TypeError):
        world_streams(bad)


@pytest.mark.parametrize("bad", NEGATIVE_SEEDS)
def test_negative_seed_raises_value_error(bad):
    with pytest.raises(ValueError):
        world_streams(bad)


# Run streams (A10.4, A10.6).


@pytest.fixture(scope="module")
def first_ten_numbers():
    """The first ten random() numbers of 2250 streams.

    These are the world streams of the seeds 0 to 29, keyed by
    ("world", seed, field), and the run streams of these seeds with the
    regimes 0 to 3 and the conditions 0 to 5, keyed by
    ("run", seed, regime, condition, field).
    """
    numbers = {}
    for seed in range(30):
        for f, g in zip(FIELDS, world_streams(seed), strict=True):
            numbers[("world", seed, f)] = g.random(10)
        for regime in range(4):
            for condition in range(6):
                streams = run_streams(seed, regime, condition)
                for f, g in zip(RUN_FIELDS, streams, strict=True):
                    numbers[("run", seed, regime, condition, f)] = g.random(10)
    return numbers


def test_run_fields_in_the_order_of_A10_4():
    assert RunStreams._fields == RUN_FIELDS
    assert isinstance(run_streams(0, 2, 0), RunStreams)


@pytest.mark.parametrize(
    "seed, regime, condition",
    [(0, 0, 0), (0, 2, 0), (29, 3, 5), (12345, 1, 7), (2**64 + 1, 2, 2**40)],
)
def test_same_inputs_give_same_run_numbers(seed, regime, condition):
    a = run_streams(seed, regime, condition)
    first = {f: getattr(a, f).random(10) for f in RUN_FIELDS}
    # b is built after a was used. Its generators are new and start from
    # the beginning.
    b = run_streams(seed, regime, condition)
    for f in RUN_FIELDS:
        assert getattr(b, f) is not getattr(a, f)
        np.testing.assert_array_equal(getattr(b, f).random(10), first[f])


@pytest.mark.parametrize("seed, regime, condition", [(0, 2, 0), (29, 3, 5), (7, 0, 12)])
def test_run_generators_on_pcg64_with_spawn_keys(seed, regime, condition):
    for i, g in enumerate(run_streams(seed, regime, condition)):
        assert type(g) is np.random.Generator
        assert type(g.bit_generator) is np.random.PCG64
        seq = g.bit_generator.seed_seq
        assert seq.entropy == seed
        assert seq.spawn_key == (1, regime, condition, i)


def test_runs_share_no_first_numbers_seeds_0_to_29(first_ten_numbers):
    # A10.6. The first numbers of the 30 x 4 x 6 x 3 = 2160 run streams all
    # differ from each other and from those of the 30 x 3 = 90 world
    # streams of the same seeds.
    run_firsts = [x[0] for k, x in first_ten_numbers.items() if k[0] == "run"]
    world_firsts = [x[0] for k, x in first_ten_numbers.items() if k[0] == "world"]
    assert len(run_firsts) == 2160 and len(world_firsts) == 90
    assert len(set(run_firsts)) == 2160
    assert set(run_firsts).isdisjoint(world_firsts)
    assert len(set(world_firsts)) == 90


def test_no_stream_repeats_a_number_of_another_in_its_first_ten(first_ten_numbers):
    # Stronger than the first numbers alone: no stream is a copy of another
    # one shifted by up to nine draws.
    numbers = np.concatenate(list(first_ten_numbers.values())).tolist()
    assert len(numbers) == 22500
    assert len(set(numbers)) == 22500


def test_the_order_in_which_runs_are_started_does_not_matter(first_ten_numbers):
    # A10.6. The fixture built the runs one by one, seeds first, and drew
    # each run in full. Here they are all started first, in reverse order,
    # then drawn in the other order, with world draws in between.
    keys = [(s, r, c) for s in (0, 1, 29) for r in range(4) for c in (0, 5)]
    started = {key: run_streams(*key) for key in reversed(keys)}
    for key in keys:
        world_streams(key[0]).graph.random(100)
        for f in reversed(RUN_FIELDS):
            np.testing.assert_array_equal(
                getattr(started[key], f).random(10), first_ten_numbers[("run", *key, f)]
            )


@pytest.mark.parametrize("extra", RUN_FIELDS)
def test_extra_draws_from_one_run_stream_leave_the_others_as_they_are(extra):
    world_before = world_streams(0)
    used = run_streams(0, 2, 0)
    fresh = run_streams(0, 2, 0)
    getattr(used, extra).random(1000)
    for f in RUN_FIELDS:
        x = getattr(used, f).random(10)
        y = getattr(fresh, f).random(10)
        if f == extra:
            assert not np.array_equal(x, y)
        else:
            np.testing.assert_array_equal(x, y)
            assert x[0] == RUN_0_2_0_FIRST[f]
    # The world streams of the same seed, built before and after the extra
    # draws, still give their pinned first numbers.
    world_after = world_streams(0)
    for f in FIELDS:
        assert getattr(world_before, f).random() == SEED_0_FIRST[f]
        assert getattr(world_after, f).random() == SEED_0_FIRST[f]


def test_draws_from_the_world_streams_leave_the_run_streams_as_they_are():
    run_before = run_streams(0, 2, 0)
    for g in world_streams(0):
        g.random(1000)
    run_after = run_streams(0, 2, 0)
    for f in RUN_FIELDS:
        assert getattr(run_before, f).random() == RUN_0_2_0_FIRST[f]
        assert getattr(run_after, f).random() == RUN_0_2_0_FIRST[f]


def test_pinned_first_numbers_for_seed_0_regime_2_condition_0():
    s = run_streams(0, 2, 0)
    for f in RUN_FIELDS:
        assert getattr(s, f).random() == RUN_0_2_0_FIRST[f]


def test_numpy_integer_inputs_give_the_same_run_streams():
    a = run_streams(np.int64(7), np.int8(2), np.uint16(3))
    b = run_streams(7, 2, 3)
    for f in RUN_FIELDS:
        np.testing.assert_array_equal(getattr(a, f).random(10), getattr(b, f).random(10))
    seq = a.noise.bit_generator.seed_seq
    assert type(seq.entropy) is int
    assert all(type(k) is int for k in seq.spawn_key)


def test_every_regime_id_of_regimes_is_accepted_and_no_other():
    for name in REGIMES:
        r = regime_id(name)
        assert run_streams(0, r, 0).noise.bit_generator.seed_seq.spawn_key == (1, r, 0, 0)
    with pytest.raises(ValueError, match=r"^regime_id "):
        run_streams(0, len(REGIMES), 0)


@pytest.mark.parametrize("bad", BAD_SEED_TYPES)
def test_run_streams_bad_seed_type_raises_type_error(bad):
    with pytest.raises(TypeError, match=r"^seed "):
        run_streams(bad, 2, 0)


@pytest.mark.parametrize("bad", NEGATIVE_SEEDS)
def test_run_streams_negative_seed_raises_value_error(bad):
    with pytest.raises(ValueError, match=r"^seed "):
        run_streams(bad, 2, 0)


@pytest.mark.parametrize("bad, error", BAD_REGIME_IDS)
def test_bad_regime_id_raises(bad, error):
    with pytest.raises(error, match=r"^regime_id "):
        run_streams(0, bad, 0)


@pytest.mark.parametrize("bad, error", BAD_CONDITION_IDS)
def test_bad_condition_id_raises(bad, error):
    with pytest.raises(error, match=r"^condition_id "):
        run_streams(0, 2, bad)
