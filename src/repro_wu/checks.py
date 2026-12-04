"""Input checks shared by the modules of this package.

These checks hold no paper facts. The caller names the value and gives the
limits, and the caller's code says which SPEC.md entry the limits come from.

A whole number here is a Python int or a numpy integer. bool is refused,
although Python counts it as an int, and so is every float, even a whole one
such as 3.0. levels.py follows a different rule: it checks whole arrays and
accepts whole floats, so it keeps its own check.
"""

import numpy as np


def whole_number(value, what: str, lo: int | None = None, hi: int | None = None) -> int:
    """Return value as a plain Python int, after checking it.

    what names the value in the error messages. lo is the smallest and hi
    the largest allowed value. Both belong to the range, and None means no
    limit.

    Raises TypeError if value is a bool or is neither a Python int nor a
    numpy integer, and ValueError if it is below lo or above hi. The type is
    checked first, so True never counts as 1 and 5.0 never counts as 5.
    """
    # bool is a subclass of int, so it must be refused by name.
    if isinstance(value, bool) or not isinstance(value, (int, np.integer)):
        raise TypeError(f"{what} must be a whole number, got {type(value).__name__}")
    # Convert before comparing, so that the limits are compared exactly as
    # Python ints, whatever the numpy type of value.
    value = int(value)
    if (lo is not None and value < lo) or (hi is not None and value > hi):
        if hi is None:
            limits = f"be {lo} or larger"
        elif lo is None:
            limits = f"be {hi} or smaller"
        else:
            limits = f"lie in {lo}..{hi}"
        raise ValueError(f"{what} must {limits}, got {value}")
    return value


def numpy_generator(rng, what: str = "rng") -> np.random.Generator:
    """Return rng, after checking that it is a numpy.random.Generator.

    Code that draws takes its stream as a Generator made from an explicit
    seed (CLAUDE.md rule 6). The module np.random and the legacy RandomState
    could draw from a state that no explicit seed fixes, so they raise
    TypeError, like anything else that is not a Generator. what names rng in
    the error message. The check draws nothing from rng.
    """
    if not isinstance(rng, np.random.Generator):
        raise TypeError(f"{what} must be a numpy Generator, got {type(rng).__name__}")
    return rng
