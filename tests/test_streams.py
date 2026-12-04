"""Tests for the world random streams (SPEC.md A10.3)."""

import numpy as np
import pytest

from repro_wu.streams import WorldStreams, world_streams

FIELDS = ("graph", "tasks", "initial_states")

# First random() number of each stream for seed 0. Computed once from the
# recipe of A10.3 with numpy 2.5.5, without this package, and written with
# full precision (repr gives back exactly the same float). A change of the
# recipe, or of the numpy version (A10.8), makes the test below fail.
SEED_0_FIRST = {
    "graph": 0.5651317655614634,
    "tasks": 0.36480310130787075,
    "initial_states": 0.12537320607303704,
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


@pytest.mark.parametrize(
    "bad",
    [None, True, False, np.True_, 0.0, 1.0, 2.5, np.float64(3.0), "0", "seed", [0]],
)
def test_bad_seed_type_raises_type_error(bad):
    with pytest.raises(TypeError):
        world_streams(bad)


@pytest.mark.parametrize("bad", [-1, -(2**70), np.int64(-1)])
def test_negative_seed_raises_value_error(bad):
    with pytest.raises(ValueError):
        world_streams(bad)
