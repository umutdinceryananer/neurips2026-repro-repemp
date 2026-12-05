"""Tests for the shared input checks."""

from decimal import Decimal
from fractions import Fraction

import numpy as np
import pytest

from repro_wu.checks import known_name, numpy_generator, whole_number

NUMPY_INTEGER_TYPES = (
    np.int8, np.int16, np.int32, np.int64,
    np.uint8, np.uint16, np.uint32, np.uint64,
)


class Count(int):
    """A subclass of int other than bool."""


@pytest.mark.parametrize("value", [0, 1, -1, 7, 2**70, -(2**70)])
def test_whole_number_gives_back_a_python_int(value):
    out = whole_number(value, "x")
    assert out == value and type(out) is int


@pytest.mark.parametrize("numpy_type", NUMPY_INTEGER_TYPES)
def test_whole_number_takes_every_numpy_integer_type(numpy_type):
    out = whole_number(numpy_type(7), "x", lo=0, hi=9)
    assert out == 7 and type(out) is int


def test_whole_number_gives_back_a_plain_int_for_a_subclass_of_int():
    out = whole_number(Count(3), "x", lo=0, hi=9)
    assert out == 3 and type(out) is int


def test_whole_number_limits_belong_to_the_range():
    assert whole_number(4, "x", lo=4, hi=7) == 4
    assert whole_number(7, "x", lo=4, hi=7) == 7
    assert whole_number(5, "x", lo=5, hi=5) == 5
    assert whole_number(np.int64(4), "x", lo=4, hi=7) == 4
    for bad in (3, 8, -4, 2**70, np.int64(3), np.uint8(8)):
        with pytest.raises(ValueError):
            whole_number(bad, "x", lo=4, hi=7)


def test_whole_number_none_means_no_limit():
    assert whole_number(-(2**70), "x") == -(2**70)
    assert whole_number(2**70, "x") == 2**70
    assert whole_number(2**70, "x", lo=0) == 2**70
    assert whole_number(-(2**70), "x", hi=7) == -(2**70)
    assert whole_number(0, "x", lo=0) == 0
    assert whole_number(7, "x", hi=7) == 7
    with pytest.raises(ValueError):
        whole_number(-1, "x", lo=0)
    with pytest.raises(ValueError):
        whole_number(8, "x", hi=7)


def test_whole_number_compares_numpy_integers_exactly():
    largest = np.uint64(2**64 - 1)
    assert whole_number(largest, "x", lo=0) == 2**64 - 1
    with pytest.raises(ValueError):
        whole_number(largest, "x", hi=2**64 - 2)
    smallest = np.int64(-(2**63))
    assert whole_number(smallest, "x", hi=0) == -(2**63)
    with pytest.raises(ValueError):
        whole_number(smallest, "x", lo=-(2**63) + 1)
    # Limits outside the range of the numpy type of value.
    assert whole_number(np.uint8(200), "x", lo=-5, hi=300) == 200
    with pytest.raises(ValueError):
        whole_number(np.uint8(200), "x", lo=-5, hi=100)
    with pytest.raises(ValueError):
        whole_number(np.int8(-3), "x", lo=0, hi=1000)


@pytest.mark.parametrize(
    "bad",
    [
        True, False, np.True_, np.False_, None,
        0.0, 3.0, 2.5, np.float64(3.0), np.float32(3.0),
        "3", b"3", [3], (3,), np.array(3), np.array([3]),
        3 + 0j, Fraction(3), Decimal(3),
    ],
)
def test_whole_number_type_errors(bad):
    with pytest.raises(TypeError):
        whole_number(bad, "x")


@pytest.mark.parametrize("bad", [True, False, 2.0, np.float64(9.0)])
def test_whole_number_checks_the_type_before_the_range(bad):
    # As numbers, these all lie outside 5..6, so a range check that came
    # first would raise ValueError.
    with pytest.raises(TypeError):
        whole_number(bad, "x", lo=5, hi=6)


def test_whole_number_messages_name_the_value():
    with pytest.raises(TypeError, match=r"^previous_size "):
        whole_number(2.0, "previous_size")
    with pytest.raises(ValueError, match=r"^previous_size "):
        whole_number(3, "previous_size", lo=4, hi=7)
    with pytest.raises(ValueError, match=r"^seed "):
        whole_number(-1, "seed", lo=0)
    with pytest.raises(ValueError, match=r"^pair "):
        whole_number(30, "pair", hi=29)


def test_numpy_generator_gives_back_the_same_object():
    for rng in (
        np.random.default_rng(0),
        np.random.Generator(np.random.PCG64(1)),
        np.random.Generator(np.random.MT19937(2)),
    ):
        assert numpy_generator(rng) is rng
        assert numpy_generator(rng, "tasks stream") is rng


def test_numpy_generator_draws_nothing():
    rng = np.random.default_rng(5)
    before = rng.bit_generator.state
    numpy_generator(rng)
    assert rng.bit_generator.state == before
    assert (rng.random(3) == np.random.default_rng(5).random(3)).all()


@pytest.mark.parametrize(
    "bad",
    [
        np.random,
        np.random.RandomState(0),
        np.random.PCG64(0),
        np.random.SeedSequence(0),
        np.random.default_rng,
        0,
        None,
        "rng",
    ],
)
def test_numpy_generator_type_errors(bad):
    with pytest.raises(TypeError):
        numpy_generator(bad)


def test_numpy_generator_messages_name_the_value():
    with pytest.raises(TypeError, match=r"^rng "):
        numpy_generator(None)
    with pytest.raises(TypeError, match=r"^tasks stream "):
        numpy_generator(None, "tasks stream")


# known_name. The names hold no paper facts, so these tests use colours.

COLOURS = ("red", "green", "blue")


class Label(str):
    """A subclass of str."""


class EqualsRed:
    """Not text, but equal to "red", and it counts its comparisons."""

    def __init__(self):
        self.compared = 0

    def __eq__(self, other):
        self.compared += 1
        return other == "red"

    def __hash__(self):
        return hash("red")


def test_known_name_gives_back_a_plain_str():
    for name in COLOURS:
        out = known_name(name, COLOURS, "colour")
        assert out == name and type(out) is str
    for text in (np.str_("green"), Label("blue")):
        out = known_name(text, COLOURS, "colour")
        assert out == text and type(out) is str


@pytest.mark.parametrize(
    "bad", ["Red", "RED", " red", "red ", "r ed", "", "re", "redd", "purple", "red,green"]
)
def test_known_name_unknown_text(bad):
    with pytest.raises(ValueError, match=r"^unknown colour "):
        known_name(bad, COLOURS, "colour")


@pytest.mark.parametrize(
    "bad",
    [
        None, 0, 2, True, np.True_, 2.0, np.int64(1), b"red", bytearray(b"red"),
        ["red"], ("red",), {"red"}, {"red": 1},
        np.array("red"), np.array(["red"]), np.array(["red", "green"]),
    ],
)
def test_known_name_refuses_what_is_not_text(bad):
    with pytest.raises(ValueError, match=r"^unknown colour "):
        known_name(bad, COLOURS, "colour")


def test_known_name_compares_nothing_that_is_not_text():
    # Equal to "red", but not text: refused before any comparison.
    spy = EqualsRed()
    assert spy == "red" and spy.compared == 1
    with pytest.raises(ValueError, match=r"^unknown colour "):
        known_name(spy, COLOURS, "colour")
    assert spy.compared == 1
    # A numpy array of "red" compares equal to "red" too, and is refused.
    assert np.array("red") == "red"
    with pytest.raises(ValueError):
        known_name(np.array("red"), COLOURS, "colour")


def test_known_name_message():
    with pytest.raises(ValueError) as info:
        known_name("purple", COLOURS, "colour")
    assert str(info.value) == "unknown colour 'purple', expected one of ('red', 'green', 'blue')"
    with pytest.raises(ValueError, match=r"^unknown noise model None, expected one of "):
        known_name(None, ("mechanism",), "noise model")


def test_known_name_without_names_knows_no_name():
    with pytest.raises(ValueError):
        known_name("red", (), "colour")
