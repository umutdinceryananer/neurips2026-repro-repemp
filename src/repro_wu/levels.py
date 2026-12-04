"""The three observation levels of SPEC.md P5 (paper page 17).

A level maps a state value x to a bin number. State values are whole
numbers from 1 to 16 (P2, A2.1).
"""

import numpy as np
from numpy.typing import ArrayLike

# Level names, from coarse to fine.
LEVELS = ("coarse", "medium", "fine")

# Number of bins of each level (P5).
N_BINS = {"coarse": 2, "medium": 4, "fine": 8}

# Range of the state values (P2, A2.1).
X_MIN = 1
X_MAX = 16


def _as_states(x: ArrayLike) -> tuple[np.ndarray, bool]:
    """Check x against A2.1 and return it as int64 values.

    Returns the values and whether x was a single value. Raises TypeError if
    x is not numeric, and ValueError if a value is not a whole number from
    1 to 16.
    """
    a = np.asarray(x)
    if a.dtype.kind not in "iuf":
        raise TypeError(f"state values must be numbers, got dtype {a.dtype}")
    if np.any((a < X_MIN) | (a > X_MAX)):
        raise ValueError(f"state values must lie in {X_MIN}..{X_MAX} (SPEC.md A2.1)")
    if a.dtype.kind == "f" and not np.all(a == np.floor(a)):
        raise ValueError("state values must be whole numbers (SPEC.md A2.1)")
    return a.astype(np.int64), a.ndim == 0


def _ceil_div(v: np.ndarray, d: int) -> np.ndarray:
    """ceil(v / d) for positive whole numbers v, in exact integer arithmetic."""
    return (v + d - 1) // d


def _out(bins: np.ndarray, single: bool) -> int | np.ndarray:
    """Return a Python int for a single value, else the int64 array."""
    return int(bins) if single else bins


def coarse(x: ArrayLike) -> int | np.ndarray:
    """Coarse level of P5: Low if x <= 8, otherwise High. Returns 1 or 2."""
    v, single = _as_states(x)
    # P5 names the two coarse bins Low and High. The numbers 1 (Low) and
    # 2 (High) are only a way to store these two labels.
    return _out(np.where(v <= 8, 1, 2).astype(np.int64), single)


def medium(x: ArrayLike) -> int | np.ndarray:
    """Medium level of P5: ceil(x / 4). Returns a bin from 1 to 4."""
    v, single = _as_states(x)
    return _out(_ceil_div(v, 4), single)


def fine(x: ArrayLike) -> int | np.ndarray:
    """Fine level of P5: ceil(x / 2). Returns a bin from 1 to 8."""
    v, single = _as_states(x)
    return _out(_ceil_div(v, 2), single)


_BY_NAME = {"coarse": coarse, "medium": medium, "fine": fine}


def level_bin(level: str, x: ArrayLike) -> int | np.ndarray:
    """Bin of x at the level with the given name, one of LEVELS."""
    if level not in _BY_NAME:
        raise ValueError(f"unknown level {level!r}, expected one of {LEVELS}")
    return _BY_NAME[level](x)
