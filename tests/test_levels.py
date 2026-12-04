"""Tests for the three observation levels (SPEC.md P5)."""

import numpy as np
import pytest

from repro_wu import levels

# Written by hand from P5. For coarse, 1 is Low (x <= 8) and 2 is High.
#             x = 1  2  3  4  5  6  7  8  9 10 11 12 13 14 15 16
TABLE = {
    "coarse": [1, 1, 1, 1, 1, 1, 1, 1, 2, 2, 2, 2, 2, 2, 2, 2],
    "medium": [1, 1, 1, 1, 2, 2, 2, 2, 3, 3, 3, 3, 4, 4, 4, 4],
    "fine":   [1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 7, 7, 8, 8],
}

FUNCTIONS = {"coarse": levels.coarse, "medium": levels.medium, "fine": levels.fine}
NAMES = ["coarse", "medium", "fine"]


def test_level_names_and_bin_counts():
    assert levels.LEVELS == ("coarse", "medium", "fine")
    assert levels.N_BINS == {"coarse": 2, "medium": 4, "fine": 8}


@pytest.mark.parametrize("name", NAMES)
@pytest.mark.parametrize("x", range(1, 17))
def test_every_value_against_the_table(name, x):
    assert FUNCTIONS[name](x) == TABLE[name][x - 1]
    assert levels.level_bin(name, x) == TABLE[name][x - 1]


@pytest.mark.parametrize(
    ("x", "coarse", "medium", "fine"),
    [
        (1, 1, 1, 1),
        (2, 1, 1, 1),
        (4, 1, 1, 2),
        (8, 1, 2, 4),
        (9, 2, 3, 5),
        (16, 2, 4, 8),
    ],
)
def test_edges(x, coarse, medium, fine):
    assert levels.coarse(x) == coarse
    assert levels.medium(x) == medium
    assert levels.fine(x) == fine


@pytest.mark.parametrize("name", NAMES)
def test_bins_run_from_1_to_the_number_of_bins(name):
    bins = FUNCTIONS[name](np.arange(1, 17))
    assert sorted(set(bins.tolist())) == list(range(1, levels.N_BINS[name] + 1))


@pytest.mark.parametrize("name", NAMES)
def test_array_form(name):
    x = np.arange(1, 17)
    out = FUNCTIONS[name](x)
    assert isinstance(out, np.ndarray)
    assert out.dtype == np.int64
    np.testing.assert_array_equal(out, TABLE[name])
    np.testing.assert_array_equal(levels.level_bin(name, x), TABLE[name])
    grid = FUNCTIONS[name](x.reshape(4, 4))
    np.testing.assert_array_equal(grid, np.reshape(TABLE[name], (4, 4)))


@pytest.mark.parametrize("name", NAMES)
def test_single_value_gives_int(name):
    assert type(FUNCTIONS[name](5)) is int
    assert type(FUNCTIONS[name](np.int64(5))) is int


@pytest.mark.parametrize("name", NAMES)
@pytest.mark.parametrize("bad", [0, 17])
def test_out_of_range_raises(name, bad):
    with pytest.raises(ValueError):
        FUNCTIONS[name](bad)
    with pytest.raises(ValueError):
        FUNCTIONS[name](np.array([1, bad, 16]))
    with pytest.raises(ValueError):
        levels.level_bin(name, bad)


@pytest.mark.parametrize("name", NAMES)
def test_whole_numbers_only(name):
    assert FUNCTIONS[name](3.0) == TABLE[name][2]
    for bad in (2.5, np.nan, np.array([1.0, 2.5])):
        with pytest.raises(ValueError):
            FUNCTIONS[name](bad)
    for bad in (True, "5"):
        with pytest.raises(TypeError):
            FUNCTIONS[name](bad)


def test_unknown_level_name_raises():
    with pytest.raises(ValueError):
        levels.level_bin("ultrafine", 5)
