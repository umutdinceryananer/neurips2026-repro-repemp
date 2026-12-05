"""One step of the experiment and the uniform random rules (SPEC.md P8, A3, A9.1, A12).

A step has two choices (P8). The learner first picks a level, then one
visible pair to set. The pair gets a new value, and the learner is told the
value (A3). The change travels downstream (A2.4, A2.5). The learner gets two
readings of every visible pair at the chosen level, one just before the
intervention and one after it (A9.1). take_step makes one step and returns
what the learner knows after it, as a StepRecord.

The uniform random rules of A12 are here too. uniform_level picks one of the
three levels and uniform_pair one of the visible pairs, each with equal
probability. Noise pairs take part, because they are visible (A4.5, A12).
The rule that picks the pair does not pick the value: draw_value does (A3).

Draws (A10.7). Each of the three functions below makes exactly one draw, in
one call:

a. draw_value(rng), on the values stream of run_streams (A10.4):
   int(rng.integers(1, 17)), a whole number from 1 to 16 (A3).
b. uniform_level(rng), on the choices stream:
   LEVELS[int(rng.integers(0, 3))] (A12).
c. uniform_pair(rng, visible), on the choices stream:
   visible[int(rng.integers(0, len(visible)))] (A12).

When one step needs both choices, the level is drawn before the pair,
because the learner picks the level first (P8). take_step draws only from
the noise stream: one draw for each of its two readings (readings.py).
"""

from dataclasses import dataclass

import numpy as np

from repro_wu.checks import known_name, numpy_generator, whole_number
from repro_wu.graph import N_PAIRS
from repro_wu.levels import LEVELS, X_MAX, X_MIN
from repro_wu.readings import NOISE_MODELS, check_state, check_visible, reading
from repro_wu.regimes import REGIMES
from repro_wu.state import State


@dataclass(frozen=True)
class StepRecord:
    """What the learner knows after one step (P8, A3, A9.1).

    level is the name of the chosen level and pair the index of the pair that
    was set (P8). value is the new value, which the learner is told (A3).
    before and after are the two readings of A9.1: the level bins of the
    visible pairs, in the order of visible, just before the intervention and
    after it. Every field is a plain str, int or tuple of ints, so a record
    cannot be changed.
    """

    level: str
    pair: int
    value: int
    before: tuple[int, ...]
    after: tuple[int, ...]


def take_step(
    state: State,
    visible: tuple[int, ...],
    level: str,
    pair: int,
    value: int,
    regime: str,
    model: str,
    noise_rng: np.random.Generator,
) -> StepRecord:
    """Make one step and return its StepRecord (P8, A9.1).

    a. before = reading(state, visible, level, regime, model, noise_rng)
    b. state.intervene(pair, value) (A2.4, A2.5)
    c. after = reading(state, visible, level, regime, model, noise_rng,
       set_pair=pair)

    visible is the tuple that visible_pairs(task) returns, and pair must be
    one of them (P8), otherwise ValueError. value is a whole number from 1
    to 16 (A3). level is one of LEVELS, regime one of REGIMES and model one
    of NOISE_MODELS. noise_rng is the noise stream of the run (A10.4).

    All inputs are checked first, with the checks that a reading uses. A
    call that raises changes nothing in the state and draws nothing. Step b
    changes the state, as every intervention does.
    """
    pair = whole_number(pair, "pair", lo=0, hi=N_PAIRS - 1)
    value = whole_number(value, "value", lo=X_MIN, hi=X_MAX)
    level = known_name(level, LEVELS, "level")
    regime = known_name(regime, REGIMES, "regime")
    model = known_name(model, NOISE_MODELS, "noise model")
    noise_rng = numpy_generator(noise_rng, "noise_rng")
    state = check_state(state)
    visible = check_visible(visible)
    if pair not in visible:
        raise ValueError(f"pair {pair} is not visible (P8), visible is {visible}")

    before = reading(state, visible, level, regime, model, noise_rng)  # a
    state.intervene(pair, value)  # b
    after = reading(state, visible, level, regime, model, noise_rng, set_pair=pair)  # c
    return StepRecord(
        level=level,
        pair=pair,
        value=value,
        before=tuple(before.tolist()),
        after=tuple(after.tolist()),
    )


def draw_value(rng: np.random.Generator) -> int:
    """Draw the new value of an intervention (A3). Draw a of the module docstring.

    rng is the values stream of run_streams (A10.4). Returns a plain int
    from 1 to 16, each with equal probability.
    """
    rng = numpy_generator(rng)
    # a. int(rng.integers(1, 17))
    return int(rng.integers(X_MIN, X_MAX + 1))


def uniform_level(rng: np.random.Generator) -> str:
    """The uniform random level rule (A12). Draw b of the module docstring.

    rng is the choices stream of run_streams (A10.4). Returns one of LEVELS,
    each with equal probability.
    """
    rng = numpy_generator(rng)
    # b. LEVELS[int(rng.integers(0, 3))]
    return LEVELS[int(rng.integers(0, len(LEVELS)))]


def uniform_pair(rng: np.random.Generator, visible: tuple[int, ...]) -> int:
    """The uniform random intervention rule (A12). Draw c of the module docstring.

    rng is the choices stream of run_streams (A10.4), and visible is the
    tuple that visible_pairs(task) returns. Returns one of the visible
    pairs, each with equal probability, noise pairs included. visible is
    checked as a reading checks it, and an empty visible raises ValueError.
    A call that raises draws nothing.
    """
    rng = numpy_generator(rng)
    visible = check_visible(visible)
    if not visible:
        raise ValueError("visible holds no pair, so no pair can be picked")
    # c. visible[int(rng.integers(0, len(visible)))]
    return visible[int(rng.integers(0, len(visible)))]
