"""Input checks shared by the modules of this package.

These checks hold no paper facts. The caller names the value and gives the
limits, and the caller's code says which SPEC.md entry the limits come from.

A whole number here is a Python int or a numpy integer. bool is refused,
although Python counts it as an int, and so is every float, even a whole one
such as 3.0. levels.py follows a different rule: it checks whole arrays and
accepts whole floats, so it keeps its own check.

A name here is text that is one of a given tuple of names. levels.py and
graph.py keep their own name checks: known_name would raise ValueError where
level_bin now raises TypeError, for a name that cannot be hashed, and it
would refuse a numpy array that pair_index now takes as a property name.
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


def known_name(name, names: tuple[str, ...], what: str) -> str:
    """Return name as a plain str, after checking that it is one of names.

    names is the tuple of the allowed names, and what names the kind of name
    in the error message. A name must be text and match exactly: case and
    spaces count. numpy text (numpy.str_) is text.

    Raises ValueError for any other value. A value that is not text, such as
    None, 2 or a numpy array, is an unknown name too, and it is refused
    before it is compared with the names: a numpy array would otherwise
    compare equal to a name element by element.
    """
    if not isinstance(name, str) or name not in names:
        raise ValueError(f"unknown {what} {name!r}, expected one of {names}")
    return str(name)
