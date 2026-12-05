"""The noise regimes of SPEC.md P7 (paper page 21) and their ids (A10.5).

A regime is a set of three noise values: the standard deviation of the
observation noise at each level (P7). How the noise enters a reading is A9.
The regime id of a run is part of the spawn key of its run streams (A10.4).
"""

from repro_wu.levels import LEVELS

# The regime names. The place of a name in this tuple is its regime id
# (A10.5): flat 0, R-coarse 1, R-medium 2, R-fine 3.
REGIMES = ("flat", "R-coarse", "R-medium", "R-fine")

# Standard deviation of the noise for each regime, one value per level in
# the order of LEVELS, (coarse, medium, fine), as P7 writes them.
NOISE_SD = {
    "flat": (0.5, 0.5, 0.5),
    "R-coarse": (0.5, 2.0, 3.0),
    "R-medium": (2.0, 0.5, 3.0),
    "R-fine": (2.0, 2.0, 0.5),
}


def regime_id(name: str) -> int:
    """Regime id of a regime name: its place in REGIMES (A10.5).

    Raises ValueError if name is not one of REGIMES.
    """
    _check_name(name, REGIMES, "regime")
    return REGIMES.index(name)


def noise_sd(regime: str, level: str) -> float:
    """Standard deviation of the noise at a level in a regime (P7).

    regime is one of REGIMES and level one of LEVELS. Returns a plain float.
    Raises ValueError for any other name.
    """
    _check_name(regime, REGIMES, "regime")
    _check_name(level, LEVELS, "level")
    return float(NOISE_SD[regime][LEVELS.index(level)])


def _check_name(name, names: tuple[str, ...], what: str) -> None:
    """ValueError unless name is one of names.

    Only text can be a name. A value that is not text, such as None, 2 or a
    numpy array, is an unknown name too, and is never compared with the names.
    """
    if not isinstance(name, str) or name not in names:
        raise ValueError(f"unknown {what} {name!r}, expected one of {names}")
