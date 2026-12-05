"""Tests for the noise regimes and their ids (SPEC.md P7, A10.5)."""

import numpy as np
import pytest

from repro_wu.levels import LEVELS
from repro_wu.regimes import NOISE_SD, REGIMES, noise_sd, regime_id

# P7 written by hand: the standard deviation of the noise for each regime,
# in the order (coarse, medium, fine).
P7_LEVEL_ORDER = ("coarse", "medium", "fine")
P7 = {
    "flat": (0.5, 0.5, 0.5),
    "R-coarse": (0.5, 2.0, 3.0),
    "R-medium": (2.0, 0.5, 3.0),
    "R-fine": (2.0, 2.0, 0.5),
}

# The regime ids of A10.5, written by hand.
A10_5_IDS = {"flat": 0, "R-coarse": 1, "R-medium": 2, "R-fine": 3}

# Text that is not a regime name: other case, other spelling, spaces, a
# level name, a name made up.
UNKNOWN_REGIMES = [
    "R-Medium", "r-medium", "R_medium", "Rmedium", "R medium", "R-medium ",
    " flat", "Flat", "FLAT", "", "medium", "R-mid", "R-flat", "mechanism",
]

# Text that is not a level name, including a regime name and the properties.
UNKNOWN_LEVELS = [
    "Medium", "MEDIUM", "med", "medium ", " fine", "", "ultrafine",
    "strong", "weak", "noise", "flat", "R-medium",
]


def not_text(name):
    """Values that are not text, built from a good name where they can be."""
    return [None, 0, 2, True, np.True_, 2.0, np.int64(2), name.encode(),
            [name], (name,), {name}, np.array(name), np.array([name])]


def test_regime_names_in_the_order_of_the_ids():
    assert REGIMES == ("flat", "R-coarse", "R-medium", "R-fine")


def test_regime_ids_are_0_1_2_3_in_this_order():
    assert [regime_id(name) for name in REGIMES] == [0, 1, 2, 3]
    for name, expected in A10_5_IDS.items():
        got = regime_id(name)
        assert got == expected and type(got) is int, name
        assert REGIMES[got] == name


def test_noise_table_against_p7_by_hand():
    # Same regimes in the same order, the levels in the order of P7, and the
    # same values as the table written by hand.
    assert tuple(NOISE_SD) == REGIMES == tuple(P7)
    assert LEVELS == P7_LEVEL_ORDER
    assert NOISE_SD == P7
    for regime, sds in P7.items():
        for level, sd in zip(P7_LEVEL_ORDER, sds, strict=True):
            got = noise_sd(regime, level)
            assert type(got) is float, (regime, level)
            assert got == sd, (regime, level)


def test_every_value_of_the_table_is_a_positive_plain_float():
    values = [noise_sd(r, lv) for r in REGIMES for lv in LEVELS]
    assert len(values) == 12
    assert all(type(v) is float and v > 0 for v in values)
    for sds in NOISE_SD.values():
        assert type(sds) is tuple and len(sds) == len(LEVELS)
        assert all(type(v) is float for v in sds)


def test_numpy_text_works_like_text():
    assert regime_id(np.str_("R-fine")) == 3
    got = noise_sd(np.str_("R-medium"), np.str_("medium"))
    assert got == 0.5 and type(got) is float


@pytest.mark.parametrize("bad", UNKNOWN_REGIMES)
def test_unknown_regime_name_raises_value_error(bad):
    with pytest.raises(ValueError, match=r"^unknown regime "):
        regime_id(bad)
    with pytest.raises(ValueError, match=r"^unknown regime "):
        noise_sd(bad, "medium")


@pytest.mark.parametrize("bad", UNKNOWN_LEVELS)
def test_unknown_level_name_raises_value_error(bad):
    with pytest.raises(ValueError, match=r"^unknown level "):
        noise_sd("R-medium", bad)


def test_regime_and_level_cannot_be_swapped():
    with pytest.raises(ValueError, match=r"^unknown regime "):
        noise_sd("medium", "R-medium")


@pytest.mark.parametrize("bad", not_text("R-medium"))
def test_a_regime_that_is_not_text_is_an_unknown_name(bad):
    with pytest.raises(ValueError, match=r"^unknown regime "):
        regime_id(bad)
    with pytest.raises(ValueError, match=r"^unknown regime "):
        noise_sd(bad, "medium")


@pytest.mark.parametrize("bad", not_text("medium"))
def test_a_level_that_is_not_text_is_an_unknown_name(bad):
    with pytest.raises(ValueError, match=r"^unknown level "):
        noise_sd("R-medium", bad)
