"""The belief tracker of Experiment 2 (SPEC.md A5).

Candidates (A5.1). A candidate is an ordered pair (p, q) of two pairs of
different variables, 30 * 27 = 810 of them. The tracker keeps one float64
for each, its log-odds. It stands for the belief that setting p changes q.
The table is a 30 x 30 array, row p and column q, with nan where p and q
belong to one variable.

Start (A5.2). Every log-odds starts at math.log(b / (1 - b)), where b is the
start belief of the variant.

Update (A5.3). After every step, for every visible pair q of another
variable than the set pair p: if the bin of q differs between the reading
before and the reading after, math.log(d / f) is added to the log-odds of
(p, q), otherwise math.log((1 - d) / (1 - f)). d = rate_d(model, level,
noise) and f = rate_f(model, level, noise), with the level of the step and
the noise of A5.6. No other candidate changes.

Arithmetic. The two increments of a level are computed once per tracker,
with math.log, exactly as written above. Every update adds its increment to
the stored float64, one addition per candidate. The log-odds is never
computed again from counts. A second implementation that does the same
gets the same table, bit for bit.

Noise knowledge (A5.6). "noise-aware" takes the noise of the level in the
regime of the run (P7). "noise-blind" always takes 0.5. In the flat regime
both give the same table.

Memory (A5.7). One table lives for the whole run. Nothing is set back at the
start of an episode or of a task. A candidate with a pair that the task
does not show keeps its log-odds and is not updated.

Learned edges (A5.4, A8.3). A candidate is a learned edge while its
log-odds is above 0. Exactly 0 is not learned.

Variants (A5.8). The three start beliefs and the two versions of A5.6 give
six variants. The place of a variant in VARIANTS is its id.

Draws. Nothing here draws.
"""

import math
import sys
from typing import NamedTuple

import numpy as np

from repro_wu.checks import known_name, whole_number
from repro_wu.graph import N_PAIRS, PROPERTIES
from repro_wu.levels import LEVELS
from repro_wu.rates import rate_d, rate_f
from repro_wu.readings import NOISE_MODELS, check_visible
from repro_wu.regimes import REGIMES, noise_sd
from repro_wu.step import StepRecord

# The start beliefs (A5.2, A5.8).
START_BELIEFS = (0.5, 0.125, 0.019)

# The two versions of noise knowledge (A5.6), and the noise value that
# "noise-blind" takes at every level.
KNOWLEDGE = ("noise-aware", "noise-blind")
BLIND_NOISE = 0.5


class Variant(NamedTuple):
    """A tracker variant: a start belief and a noise knowledge (A5.8)."""

    start_belief: float
    knowledge: str


# The six variants. The place in the tuple is the variant id.
VARIANTS = tuple(Variant(b, k) for b in START_BELIEFS for k in KNOWLEDGE)

# True where (p, q) is a candidate: p and q belong to different variables.
# A pair is 3 * variable + property (graph.py).
_VARIABLE = np.arange(N_PAIRS) // len(PROPERTIES)
_CANDIDATE = _VARIABLE[:, None] != _VARIABLE[None, :]

# math.exp is finite up to this number and raises OverflowError above it.
_EXP_LIMIT = math.log(sys.float_info.max)


def variant_name(variant) -> str:
    """A short name of a variant for tables and logs, for example "0.125-aware"."""
    variant = _check_variant(variant)
    return f"{variant.start_belief}-{variant.knowledge.removeprefix('noise-')}"


class Tracker:
    """The log-odds table of one run (A5).

    variant is one of VARIANTS, regime one of REGIMES and model one of
    NOISE_MODELS, otherwise ValueError. One tracker lives for a whole run
    (A5.7).
    """

    def __init__(self, variant, regime: str, model: str) -> None:
        variant = _check_variant(variant)
        regime = known_name(regime, REGIMES, "regime")
        model = known_name(model, NOISE_MODELS, "noise model")
        self._variant = variant
        self._regime = regime
        self._model = model
        # The noise of each level as the tracker takes it (A5.6), and the two
        # increments of a step at each level (A5.3).
        self._noise = {}
        self._increments = {}
        for level in LEVELS:
            noise = noise_sd(regime, level) if variant.knowledge == "noise-aware" else BLIND_NOISE
            self._noise[level] = noise
            d = rate_d(model, level, noise)
            f = rate_f(model, level, noise)
            self._increments[level] = (math.log(d / f), math.log((1 - d) / (1 - f)))
        b = variant.start_belief
        self._table = np.full((N_PAIRS, N_PAIRS), np.nan)
        self._table[_CANDIDATE] = math.log(b / (1 - b))
        # The rows that belief_rows has computed for the visible pairs
        # _rows_visible, by p. update drops the row that it changes.
        self._rows_visible = None
        self._rows = {}

    @property
    def variant(self) -> Variant:
        return self._variant

    @property
    def regime(self) -> str:
        return self._regime

    @property
    def model(self) -> str:
        return self._model

    @property
    def log_odds(self) -> np.ndarray:
        """A copy of the table: 30 x 30 float64, row p and column q, nan within a variable."""
        return self._table.copy()

    def noise(self, level: str) -> float:
        """The noise of level as the tracker takes it (A5.6).

        noise_sd(regime, level) for "noise-aware" and 0.5 for "noise-blind".
        The RepEmp level rules use it too (A6.7). level is one of LEVELS,
        otherwise ValueError.
        """
        return self._noise[known_name(level, LEVELS, "level")]

    def increments(self, level: str) -> tuple[float, float]:
        """The two increments of a step at level (A5.3).

        (math.log(d / f), math.log((1 - d) / (1 - f))): the first is added
        when the bin of q changes, the second when it does not. The noise is
        noise_sd(regime, level) for "noise-aware" and 0.5 for "noise-blind"
        (A5.6). level is one of LEVELS, otherwise ValueError.
        """
        return self._increments[known_name(level, LEVELS, "level")]

    def update(self, record: StepRecord, visible) -> None:
        """Add the increments of one step (A5.3).

        record is the StepRecord of the step and visible the visible pairs
        of the task, in the order of record.before and record.after. For
        every visible q of another variable than the set pair p, the
        increment for a changed bin or for an unchanged bin is added to the
        log-odds of (p, q). Nothing else changes.

        Refused before anything changes: a record that is not a StepRecord
        (TypeError), an unknown level, a set pair that is not visible, and
        readings whose length is not the number of visible pairs
        (ValueError). visible is checked as a reading checks it.
        """
        if not isinstance(record, StepRecord):
            raise TypeError(f"record must be a StepRecord, got {type(record).__name__}")
        visible = check_visible(visible)
        level = known_name(record.level, LEVELS, "level")
        p = whole_number(record.pair, "set pair", lo=0, hi=N_PAIRS - 1)
        if p not in visible:
            raise ValueError(f"the set pair {p} is not visible, visible is {visible}")
        before, after = record.before, record.after
        if len(before) != len(visible) or len(after) != len(visible):
            raise ValueError(
                f"the readings must hold {len(visible)} bins, one per visible pair, "
                f"got {len(before)} and {len(after)}"
            )
        self._rows.pop(p, None)
        changed, unchanged = self._increments[level]
        row = self._table[p]
        variable = p // len(PROPERTIES)
        for k, q in enumerate(visible):
            if q // len(PROPERTIES) != variable:
                row[q] += changed if before[k] != after[k] else unchanged

    def belief(self, p: int, q: int) -> float:
        """The belief that setting p changes q: 1 / (1 + exp(-log-odds)) (A5.1).

        (p, q) must be a candidate, otherwise ValueError. Where exp(-log-odds)
        is too large for a float, the belief is 0.0, the value the formula
        has in floats there.
        """
        p = whole_number(p, "p", lo=0, hi=N_PAIRS - 1)
        q = whole_number(q, "q", lo=0, hi=N_PAIRS - 1)
        if not _CANDIDATE[p, q]:
            raise ValueError(f"({p}, {q}) is no candidate: both pairs belong to one variable (A5.1)")
        x = float(self._table[p, q])
        try:
            return 1.0 / (1.0 + math.exp(-x))
        except OverflowError:
            return 0.0

    def belief_rows(self, visible) -> list[tuple[float, ...]]:
        """The beliefs of the candidates among the visible pairs (A5.1, A13.6).

        One tuple for every visible pair p, in the order of visible. It holds
        belief(p, q) for the visible pairs q of the other variables, also in
        the order of visible. The numbers are exactly those of belief. visible
        is checked as a reading checks it.

        An update changes the beliefs of one p only, so the other rows are
        kept for the next call. This is for speed and changes no number.
        """
        visible = check_visible(visible)
        if visible != self._rows_visible:
            self._rows_visible, self._rows = visible, {}
        rows = self._rows
        for p in visible:
            if p not in rows:
                odds = self._table[p].tolist()
                variable = p // len(PROPERTIES)
                rows[p] = tuple(
                    1.0 / (1.0 + math.exp(-odds[q])) if odds[q] >= -_EXP_LIMIT else 0.0
                    for q in visible
                    if q // len(PROPERTIES) != variable
                )
        return [rows[p] for p in visible]

    def learned(self, visible) -> np.ndarray:
        """The learned edges among the visible pairs (A5.4, A8.3).

        A boolean array of shape (n, n), with n the number of visible pairs,
        in the order of visible. Entry [i, j] is True when (visible[i],
        visible[j]) is a candidate whose log-odds is above 0. Exactly 0 is
        not learned, and a pair of one variable never is. visible is checked
        as a reading checks it.
        """
        visible = check_visible(visible)
        index = np.array(visible, dtype=np.intp)
        block = np.ix_(index, index)
        out = np.zeros((len(visible), len(visible)), dtype=bool)
        candidate = _CANDIDATE[block]
        out[candidate] = self._table[block][candidate] > 0.0
        return out


def _check_variant(variant) -> Variant:
    """The variant of VARIANTS that variant equals. ValueError for anything else."""
    if (
        isinstance(variant, tuple)
        and len(variant) == 2
        and isinstance(variant[0], (float, np.floating))
        and isinstance(variant[1], str)
    ):
        for known in VARIANTS:
            if variant[0] == known.start_belief and variant[1] == known.knowledge:
                return known
    raise ValueError(f"unknown variant {variant!r}, expected one of {VARIANTS}")
