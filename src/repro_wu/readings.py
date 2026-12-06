"""Noisy readings of the state (SPEC.md A9, A10.7).

A step gives the learner two readings of every visible pair at the chosen
level: one just before the intervention and one after propagation (A9.1).
Each reading has fresh noise (A9.3), with the standard deviation of the
chosen level in the regime of the run (P7). The learner sees the level bin
(P5) of the noisy value of each visible pair (A9.4). A reading never changes
the stored state (A9.3).

One setting chooses between two noise models (A9.6). The default is
"observation" (A9.5), kept in DEFAULT_NOISE_MODEL. Until 5 December 2026 it
was "mechanism" (A9.8). No function takes the model as a default argument:
every caller names it.

- "mechanism" (A9.2). A noisy copy of the whole state is computed in graph
  order, hidden pairs included, with the noise inside the mechanisms of P4.
  A pair without parents keeps its stored value, and so does the pair that
  was set, in the reading after the intervention.
- "observation" (A9.5), the default. The mechanisms add no noise. Every
  visible pair gets its own noise, also a pair without parents and the pair
  that was set.

mechanism_values and observation_values draw nothing. They take the noise
values eps as an argument. noisy_values draws eps, and reading turns the
noisy values into level bins. Both check all their inputs before the draw,
so a call that raises draws nothing.

Draws. noisy_values takes the noise stream of run_streams (A10.4). For every
reading it makes this one draw, in one call (A10.7):

a. eps = sd * rng.standard_normal(n).
   In the "mechanism" model n is the number of pairs with parents, and
   eps[k] belongs to the k-th pair with parents in graph order, hidden pairs
   included. The pair that was set uses up its eps too, although its value
   is kept.
   In the "observation" model n is the number of visible pairs, and eps[k]
   belongs to visible[k].

A change of this draw changes the runs.
"""

import math

import numpy as np

from repro_wu.checks import known_name, numpy_generator, whole_number
from repro_wu.graph import N_PAIRS
from repro_wu.levels import LEVELS, X_MAX, X_MIN, level_bin
from repro_wu.regimes import noise_sd
from repro_wu.state import State, round_clip

# The noise models (A9.2, A9.5, A9.6). The order is kept as it was when
# "mechanism" was the default, because tests that go through the models in
# order depend on it. It does not say which model is the default.
NOISE_MODELS = ("mechanism", "observation")

# The default noise model (A9.5, A9.8).
DEFAULT_NOISE_MODEL = "observation"

# The level bin (P5) of every state value from 1 to 16, for each level,
# taken once from level_bin. A reading looks its bins up here, which is much
# faster than a call of level_bin for a few values.
_BIN_OF = {
    level: dict(
        zip(range(X_MIN, X_MAX + 1), level_bin(level, range(X_MIN, X_MAX + 1)).tolist())
    )
    for level in LEVELS
}


def mechanism_values(state: State, eps, set_pair: int | None = None) -> np.ndarray:
    """Noisy values of all 30 pairs in the "mechanism" model (A9.2). Draws nothing.

    eps holds one noise value for every pair with parents, in graph order,
    hidden pairs included: eps[k] belongs to state.pairs_with_parents[k]
    (A10.7). Starting from a copy v of the stored values, the pairs with
    parents are walked in graph order, and each one gets

        v[pair] = round_clip((e + state.parent_sum(pair, v)) + eps[k])

    with the stored e of the pair (A2.3, A2.4). The sum uses v, so a noisy
    parent passes its noise on to its children. e + parent_sum is the sum of
    the propagation (A2.5), so with eps all 0 every pair gets back its
    stored value, with or without a set pair. Pairs without parents keep
    their stored values.

    set_pair is the pair that was set, in the reading after an intervention
    (A9.1, A9.2). It keeps its stored value, and its eps is not used. None
    means that no pair was set.

    Returns all 30 values as a new int64 array, by pair index. The state is
    not changed (A9.3).
    """
    state = check_state(state)
    eps = _check_eps(eps, len(state.pairs_with_parents), "pair with parents")
    set_pair = _check_set_pair(set_pair)
    return np.array(_mechanism(state, eps, set_pair), dtype=np.int64)


def observation_values(state: State, eps, visible: tuple[int, ...]) -> np.ndarray:
    """Noisy values of all 30 pairs in the "observation" model (A9.5). Draws nothing.

    visible holds the visible pairs, as visible_pairs(task) returns them, and
    eps one noise value for every pair in visible, in the order of visible.
    Each visible pair gets round_clip(x + eps), with x its stored value
    (A2.5). All other pairs keep their stored values. This model has no set
    pair: the pair that was set gets noise like every other visible pair.

    Returns all 30 values as a new int64 array, by pair index. The state is
    not changed (A9.3).
    """
    state = check_state(state)
    visible = check_visible(visible)
    eps = _check_eps(eps, len(visible), "visible pair")
    return np.array(_observation(state, eps, visible), dtype=np.int64)


def noisy_values(
    state: State,
    model: str,
    sd: float,
    rng: np.random.Generator,
    visible: tuple[int, ...],
    set_pair: int | None = None,
) -> np.ndarray:
    """Draw the noise of one reading and return the noisy values (A9, A10.7).

    model is one of NOISE_MODELS, and sd is the standard deviation of the
    noise, a number, 0 or larger. rng is the noise stream of run_streams
    (A10.4). The one draw is written in the module docstring:
    eps = sd * rng.standard_normal(n).

    In the "mechanism" model n is the number of pairs with parents, and the
    values are mechanism_values(state, eps, set_pair). In the "observation"
    model n is the number of visible pairs, the values are
    observation_values(state, eps, visible), and set_pair is not used.
    set_pair is checked in both models.

    All inputs are checked before the draw, so a call that raises draws
    nothing. Returns all 30 values as a new int64 array, by pair index.
    """
    state, model, sd, rng, visible, set_pair = _check_inputs(
        state, model, sd, rng, visible, set_pair
    )
    return np.array(_noisy(state, model, sd, rng, visible, set_pair), dtype=np.int64)


def reading(
    state: State,
    visible: tuple[int, ...],
    level: str,
    regime: str,
    model: str,
    rng: np.random.Generator,
    set_pair: int | None = None,
) -> np.ndarray:
    """What the learner sees in one reading (A9.4).

    The noise has the standard deviation noise_sd(regime, level) of P7, and
    the noisy values are those of noisy_values. Returns the level bin (P5) of
    the noisy value of each visible pair, in the order of visible, as an
    int64 array.

    visible is the tuple that visible_pairs(task) returns. The reading just
    before an intervention has set_pair None, and the reading after it has
    set_pair = the pair that was set (A9.1, A9.2). All inputs are checked
    before the draw, so a call that raises draws nothing.
    """
    # noise_sd checks regime and level (P7).
    sd = noise_sd(regime, level)
    state, model, sd, rng, visible, set_pair = _check_inputs(
        state, model, sd, rng, visible, set_pair
    )
    values = _noisy(state, model, sd, rng, visible, set_pair)
    bin_of = _BIN_OF[level]
    return np.array([bin_of[values[pair]] for pair in visible], dtype=np.int64)


# The work of one reading. The inputs are checked already. The values are
# kept in lists of plain ints and floats, which are much faster than numpy
# scalars. Plain floats give the same sums as the numpy floats of the
# propagation (A2.5).


def _mechanism(state: State, eps: list[float], set_pair: int | None) -> list[int]:
    v = state.x.tolist()
    e = state.e.tolist()
    for pair, d in zip(state.pairs_with_parents, eps):
        if pair != set_pair:
            v[pair] = round_clip((e[pair] + state.parent_sum(pair, v)) + d)
    return v


def _observation(state: State, eps: list[float], visible: tuple[int, ...]) -> list[int]:
    v = state.x.tolist()
    for pair, d in zip(visible, eps):
        v[pair] = round_clip(v[pair] + d)
    return v


def _noisy(state, model, sd, rng, visible, set_pair) -> list[int]:
    if model == "mechanism":
        # a. one eps for every pair with parents, in graph order
        eps = sd * rng.standard_normal(len(state.pairs_with_parents))
        return _mechanism(state, eps.tolist(), set_pair)
    # a. one eps for every visible pair, in the order of visible
    eps = sd * rng.standard_normal(len(visible))
    return _observation(state, eps.tolist(), visible)


# Checks of the inputs. check_state and check_visible are public, because
# step.py checks its inputs with them.


def _check_inputs(state, model, sd, rng, visible, set_pair) -> tuple:
    """All inputs of noisy_values, checked, in the order of its arguments."""
    state = check_state(state)
    model = known_name(model, NOISE_MODELS, "noise model")
    sd = _check_sd(sd)
    rng = numpy_generator(rng)
    visible = check_visible(visible)
    set_pair = _check_set_pair(set_pair)
    return state, model, sd, rng, visible, set_pair


def check_state(state) -> State:
    """Return state, after checking that it is a State. TypeError otherwise.

    The check of the state argument of every function here. step.py uses it
    too, so that a step checks its state as a reading does.
    """
    if not isinstance(state, State):
        raise TypeError(f"state must be a State, got {type(state).__name__}")
    return state


def _check_sd(sd) -> float:
    """sd as a plain float. TypeError unless a number, ValueError unless finite and 0 or larger."""
    if isinstance(sd, (bool, np.bool_)) or not isinstance(
        sd, (int, float, np.integer, np.floating)
    ):
        raise TypeError(f"sd must be a number, got {type(sd).__name__}")
    sd = float(sd)
    if not (math.isfinite(sd) and sd >= 0):
        raise ValueError(f"sd must be a finite number, 0 or larger, got {sd}")
    return sd


def check_visible(visible) -> tuple[int, ...]:
    """visible as a tuple of plain ints: pair indices from 0 to 29, none twice.

    The check of the visible argument of every function here. step.py uses
    it too, so that a step and uniform_pair accept the same visible pairs as
    a reading. Raises TypeError for an entry that is not a whole number (or
    for a visible that is not iterable), and ValueError for an entry outside
    0 to 29 or a pair given twice. An empty visible is allowed here.
    """
    pairs = tuple(visible)
    # Plain ints in range are the usual case and are checked fast. Anything
    # else goes through whole_number, which converts numpy integers and
    # raises the error for a bad entry.
    if not all(type(p) is int and 0 <= p < N_PAIRS for p in pairs):
        pairs = tuple(whole_number(p, "visible pair", lo=0, hi=N_PAIRS - 1) for p in pairs)
    if len(set(pairs)) != len(pairs):
        raise ValueError(f"visible holds a pair twice: {pairs}")
    return pairs


def _check_set_pair(set_pair) -> int | None:
    if set_pair is None:
        return None
    return whole_number(set_pair, "set_pair", lo=0, hi=N_PAIRS - 1)


def _check_eps(eps, n: int, what: str) -> list[float]:
    """eps as a list of n plain floats.

    TypeError unless eps holds numbers. ValueError unless it holds exactly n
    values in one dimension, all of them finite.
    """
    a = np.asarray(eps)
    if a.dtype.kind not in "iuf":
        raise TypeError(f"eps must hold numbers, got dtype {a.dtype}")
    if a.shape != (n,):
        raise ValueError(f"eps must hold {n} values, one per {what}, got shape {a.shape}")
    values = a.astype(np.float64).tolist()
    if not all(map(math.isfinite, values)):
        raise ValueError("eps values must be finite")
    return values
