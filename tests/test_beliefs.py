"""Tests for the belief tracker (SPEC.md A5, A8.3).

Apart from test_the_increments_of_every_cell, every tracker here is in the
flat regime: no table and no learned edge comes from a run in a high-noise
regime before the gates are written.
"""

import functools
import hashlib
import math
import sys

import numpy as np
import pytest

from repro_wu.beliefs import (
    BLIND_NOISE,
    KNOWLEDGE,
    START_BELIEFS,
    VARIANTS,
    Tracker,
    Variant,
    variant_name,
)
from repro_wu.levels import LEVELS
from repro_wu.rates import CELLS, rate_d, rate_f
from repro_wu.readings import NOISE_MODELS
from repro_wu.regimes import REGIMES, noise_sd
from repro_wu.run import run
from repro_wu.step import StepRecord
from repro_wu.tasks import EPISODES_PER_TASK, STEPS_PER_EPISODE, visible_pairs
from repro_wu.world import make_world

# True where p and q belong to one variable. A pair is 3 * variable + property.
ONE_VARIABLE = (np.arange(30)[:, None] // 3) == (np.arange(30)[None, :] // 3)

V123 = visible_pairs((0, 1, 2))  # V1, V2, V3: pairs 0 to 8
V345 = visible_pairs((2, 3, 4))  # V3, V4, V5: pairs 6 to 14

# Hand-made records. A: V2.s (3) was set, the bins of V1.s (0), V2.w (4) and
# V3.w (7) change, and V2.w belongs to the variable of the set pair. B: the
# weak pair V3.w (7) was set, the bins of 1 and 5 change. C: V4.s (9) was
# set on V3 to V5, the bins of 7, 12 and 13 change.
RECORD_A = StepRecord("coarse", 3, 5, (1, 1, 2, 1, 2, 1, 1, 1, 2), (2, 1, 2, 1, 1, 1, 1, 2, 2))
RECORD_B = StepRecord("fine", 7, 9, (3,) * 9, (3, 4, 3, 3, 3, 5, 3, 3, 3))
RECORD_C = StepRecord("medium", 9, 2, (1,) * 9, (1, 2, 1, 1, 1, 1, 2, 2, 1))
HAND = ((RECORD_A, V123), (RECORD_B, V123), (RECORD_C, V345))

# Learned edges among the visible pairs at the end of each of the ten tasks,
# and the sha256 of the final table, for seed 0, flat, "observation",
# fixed-medium, by start belief. The table digest is taken over float64
# little-endian bytes in row order, with nan written as 0.0. These pins were
# made with this package itself, so they only guard against a later change
# of the code.
PINNED = {
    0.5: (
        (3, 2, 5, 6, 8, 3, 0, 2, 2, 2),
        "f48bc8163d9a4318ec1bc72460fffd27153e4a4b911c06d085722d9413640d1a",
    ),
    0.125: (
        (3, 2, 5, 5, 7, 3, 0, 2, 2, 2),
        "bf0f49226d2c52c476868ee3fc4fc40fec36cc6e99058837083be880e1e39a36",
    ),
    0.019: (
        (3, 1, 5, 5, 7, 3, 0, 2, 2, 2),
        "b1195217532fe11b49cd70464bce9e313481986949cb78a17355a1979a066ad7",
    ),
}


def bits(table):
    """The bytes of a table, to compare two tables bit for bit."""
    return np.ascontiguousarray(table, dtype="<f8").tobytes()


def table_digest(table):
    t = np.array(table, dtype="<f8")
    t[np.isnan(t)] = 0.0
    return hashlib.sha256(t.tobytes(order="C")).hexdigest()


def increments(model, level, noise):
    """The two increments of A5.3, computed here from rate_d and rate_f."""
    d, f = rate_d(model, level, noise), rate_f(model, level, noise)
    return math.log(d / f), math.log((1 - d) / (1 - f))


def by_hand(table, record, visible, model):
    """The table after one flat-regime update, computed here without the tracker."""
    changed, unchanged = increments(model, record.level, 0.5)
    out = table.copy()
    for k, q in enumerate(visible):
        if q // 3 != record.pair // 3:
            step = changed if record.before[k] != record.after[k] else unchanged
            out[record.pair, q] = out[record.pair, q] + step
    return out


# Variants


def test_the_six_variants():
    assert START_BELIEFS == (0.5, 0.125, 0.019)
    assert KNOWLEDGE == ("noise-aware", "noise-blind")
    assert BLIND_NOISE == 0.5
    assert VARIANTS == (
        Variant(0.5, "noise-aware"),
        Variant(0.5, "noise-blind"),
        Variant(0.125, "noise-aware"),
        Variant(0.125, "noise-blind"),
        Variant(0.019, "noise-aware"),
        Variant(0.019, "noise-blind"),
    )
    # The place in VARIANTS is the variant id.
    assert [VARIANTS.index(v) for v in VARIANTS] == [0, 1, 2, 3, 4, 5]
    names = [variant_name(v) for v in VARIANTS]
    assert names == [
        "0.5-aware", "0.5-blind", "0.125-aware", "0.125-blind", "0.019-aware", "0.019-blind",
    ]
    assert variant_name((0.019, "noise-blind")) == "0.019-blind"


@pytest.mark.parametrize(
    "bad",
    [Variant(0.25, "noise-aware"), (0.5, "aware"), ("0.5", "noise-aware"), (0.5,),
     (1, "noise-aware"), None, 0, "0.5-aware"],
)
def test_unknown_variants_are_refused(bad):
    with pytest.raises(ValueError):
        variant_name(bad)
    with pytest.raises(ValueError):
        Tracker(bad, "flat", "observation")


def test_tracker_refuses_an_unknown_regime_or_model():
    with pytest.raises(ValueError):
        Tracker(VARIANTS[0], "R-none", "observation")
    with pytest.raises(ValueError):
        Tracker(VARIANTS[0], "flat", "both")
    tracker = Tracker((0.125, "noise-blind"), "flat", "mechanism")
    assert tracker.variant is VARIANTS[3]
    assert (tracker.regime, tracker.model) == ("flat", "mechanism")


# The start table


@pytest.mark.parametrize("variant", VARIANTS)
def test_the_start_table(variant):
    table = Tracker(variant, "flat", "observation").log_odds
    assert table.shape == (30, 30) and table.dtype == np.float64
    assert np.isnan(table[ONE_VARIABLE]).all()
    candidates = table[~ONE_VARIABLE]
    assert candidates.size == 810
    b = variant.start_belief
    assert (candidates == math.log(b / (1 - b))).all()


def test_log_odds_is_a_copy():
    tracker = Tracker(VARIANTS[0], "flat", "observation")
    table = tracker.log_odds
    table[:] = 7.0
    assert (tracker.log_odds[~ONE_VARIABLE] == 0.0).all()


# Update


@pytest.mark.parametrize("model", NOISE_MODELS)
def test_update_adds_the_increments_to_row_p_only(model):
    tracker = Tracker(Variant(0.125, "noise-aware"), "flat", model)
    start = tracker.log_odds
    tracker.update(RECORD_A, V123)
    changed, unchanged = increments(model, "coarse", 0.5)
    expected = start.copy()
    # Changed bins of other variables: V1.s and V3.w. V2.w changed too, but it
    # belongs to the variable of the set pair.
    expected[3, 0] = start[3, 0] + changed
    expected[3, 7] = start[3, 7] + changed
    # Unchanged bins of other variables.
    for q in (1, 2, 6, 8):
        expected[3, q] = start[3, q] + unchanged
    got = tracker.log_odds
    assert bits(got) == bits(expected)
    # Spelled out: only row 3 changed, only in visible columns of other
    # variables. The pairs that are not visible and the pairs of V2 stay.
    assert bits(np.delete(got, 3, axis=0)) == bits(np.delete(start, 3, axis=0))
    assert bits(got[3, 9:]) == bits(start[3, 9:])
    assert np.isnan(got[3, 3:6]).all()
    # Two more records add up on top, each on its own row.
    for record, visible in HAND[1:]:
        expected = by_hand(expected, record, visible, model)
        tracker.update(record, visible)
    assert bits(tracker.log_odds) == bits(expected)


def test_update_refuses_wrong_inputs_before_anything_changes():
    tracker = Tracker(VARIANTS[2], "flat", "observation")
    start = bits(tracker.log_odds)
    for record, visible, error in [
        ((3, (1,) * 9, (2,) * 9), V123, TypeError),  # not a StepRecord
        (StepRecord("coarse", 9, 5, (1,) * 9, (2,) * 9), V123, ValueError),  # not visible
        (StepRecord("coarse", 30, 5, (1,) * 9, (2,) * 9), V123, ValueError),
        (StepRecord("coarse", 3, 5, (1,) * 8, (2,) * 9), V123, ValueError),  # short reading
        (StepRecord("coarse", 3, 5, (1,) * 9, (2,) * 10), V123, ValueError),  # long reading
        (StepRecord("rough", 3, 5, (1,) * 9, (2,) * 9), V123, ValueError),  # unknown level
        (RECORD_A, (0, 1, 2, 3, 3), ValueError),  # a pair twice in visible
    ]:
        with pytest.raises(error):
            tracker.update(record, visible)
        assert bits(tracker.log_odds) == start


# The increments (A5.3, A5.6). The only test with other regimes than flat:
# it computes no table.


def test_the_increments_of_every_cell():
    used = set()
    for model in NOISE_MODELS:
        for regime in REGIMES:
            for knowledge in KNOWLEDGE:
                tracker = Tracker(Variant(0.5, knowledge), regime, model)
                for level in LEVELS:
                    noise = noise_sd(regime, level) if knowledge == "noise-aware" else 0.5
                    assert tracker.increments(level) == increments(model, level, noise), (
                        model, regime, knowledge, level)
                    used.add((model, level, noise))
    # Together they use all six cells of both noise models.
    assert used == {(model, level, noise) for model in NOISE_MODELS for (level, noise) in CELLS}


def test_the_two_increments_have_opposite_signs():
    # d > f in every cell (A5.8), so a change raises the log-odds and no
    # change lowers it.
    for model in NOISE_MODELS:
        for level, noise in CELLS:
            changed, unchanged = increments(model, level, noise)
            assert changed > 0 > unchanged, (model, level, noise)


@pytest.mark.parametrize("model", NOISE_MODELS)
def test_in_the_flat_regime_both_versions_give_the_same_table(model):
    for b in START_BELIEFS:
        aware = Tracker(Variant(b, "noise-aware"), "flat", model)
        blind = Tracker(Variant(b, "noise-blind"), "flat", model)
        for level in LEVELS:
            assert aware.increments(level) == blind.increments(level)
        for record, visible in HAND * 3:
            aware.update(record, visible)
            blind.update(record, visible)
        assert bits(aware.log_odds) == bits(blind.log_odds), b


# Learned edges and beliefs


def test_learned_strict_limit_order_and_one_variable():
    # Start belief .5: every log-odds starts at exactly 0, which is not learned.
    tracker = Tracker(Variant(0.5, "noise-aware"), "flat", "observation")
    assert not tracker.learned(V123).any()
    tracker.update(RECORD_A, V123)
    learned = tracker.learned(V123)
    assert learned.shape == (9, 9) and learned.dtype == bool
    # V123 is pairs 0 to 8, so entry [i, j] is the candidate (i, j). The
    # changes made (3, 0) and (3, 7) positive. No change made (3, 1), (3, 2),
    # (3, 6) and (3, 8) negative, and every other candidate is still 0.
    assert {(int(i), int(j)) for i, j in zip(*np.nonzero(learned))} == {(3, 0), (3, 7)}
    # The order of visible.
    backwards = tuple(reversed(V123))
    assert np.array_equal(tracker.learned(backwards), learned[::-1, ::-1])
    # Row 1 of (7, 3, 0) is V2.s: learned to 7 and 0, never to itself.
    assert tracker.learned((7, 3, 0))[1].tolist() == [True, False, True]
    # No pair of one variable, also where the bin changed (V2.s and V2.w).
    assert not learned[ONE_VARIABLE[np.ix_(V123, V123)]].any()
    assert tracker.learned(()).shape == (0, 0)


def test_belief():
    for b in START_BELIEFS:
        tracker = Tracker(Variant(b, "noise-aware"), "flat", "observation")
        x = math.log(b / (1 - b))
        assert tracker.belief(0, 3) == 1 / (1 + math.exp(-x))
        assert tracker.belief(0, 3) == pytest.approx(b, rel=1e-12)
    tracker = Tracker(VARIANTS[0], "flat", "observation")
    assert tracker.belief(0, 3) == 0.5
    tracker.update(RECORD_A, V123)
    x = float(tracker.log_odds[3, 0])
    assert tracker.belief(3, 0) == 1 / (1 + math.exp(-x)) > 0.5
    for p, q in [(0, 1), (3, 5), (29, 27), (4, 4)]:
        with pytest.raises(ValueError, match="no candidate"):
            tracker.belief(p, q)
    for p, q in [(-1, 3), (0, 30)]:
        with pytest.raises(ValueError):
            tracker.belief(p, q)
    for p, q in [(0.0, 3), (None, 3), (0, "3")]:
        with pytest.raises(TypeError):
            tracker.belief(p, q)


def test_belief_of_a_very_negative_log_odds_is_0():
    tracker = Tracker(VARIANTS[0], "flat", "observation")
    no_change = StepRecord("fine", 0, 1, (1,) * 9, (1,) * 9)
    for _ in range(1000):
        tracker.update(no_change, V123)
    # exp(-log-odds) is too large for a float here.
    assert tracker.log_odds[0, 3] < -710
    assert tracker.belief(0, 3) == 0.0
    assert not tracker.learned(V123).any()


# What the rules read (A6.7, A13.6)


def test_noise_is_what_the_tracker_takes():
    for regime in REGIMES:
        aware = Tracker(Variant(0.5, "noise-aware"), regime, "observation")
        blind = Tracker(Variant(0.5, "noise-blind"), regime, "observation")
        assert [aware.noise(level) for level in LEVELS] == [noise_sd(regime, v) for v in LEVELS]
        assert [blind.noise(level) for level in LEVELS] == [0.5, 0.5, 0.5]
    with pytest.raises(ValueError, match="unknown level"):
        aware.noise("rough")


def check_belief_rows(tracker, visible):
    """belief_rows gives exactly the numbers of belief."""
    assert tracker.belief_rows(visible) == [
        tuple(tracker.belief(p, q) for q in visible if q // 3 != p // 3) for p in visible
    ]


def test_belief_rows_are_the_beliefs_after_every_update():
    tracker = Tracker(Variant(0.125, "noise-aware"), "flat", "observation")
    check_belief_rows(tracker, V123)
    for record, visible in HAND * 2:
        # The same visible pairs again, so that kept rows are used.
        check_belief_rows(tracker, visible)
        tracker.update(record, visible)
        check_belief_rows(tracker, visible)
    # Other visible pairs, another order, and back.
    for visible in (V123, V345, (7, 3, 0), V123, ()):
        check_belief_rows(tracker, visible)
    # An update on other visible pairs changes a row that was kept for V123.
    tracker.belief_rows(V123)
    tracker.update(StepRecord("fine", 6, 4, (1,) * 9, (2,) * 9), V345)
    check_belief_rows(tracker, V123)
    with pytest.raises(ValueError):
        tracker.belief_rows((0, 3, 3))


def test_belief_rows_where_exp_is_too_large():
    limit = math.log(sys.float_info.max)
    for x in (limit - 1, limit, math.nextafter(limit, 1000), 710.0, 5000.0):
        tracker = Tracker(VARIANTS[0], "flat", "observation")
        tracker._table[0, 3] = -x
        check_belief_rows(tracker, V123)
        assert (tracker.belief_rows(V123)[0][0] == 0.0) is (x > limit), x


# Memory (A5.7)


def test_memory_across_visible_sets():
    tracker = Tracker(Variant(0.5, "noise-aware"), "flat", "observation")
    tracker.update(RECORD_A, V123)
    kept = tracker.log_odds
    assert tracker.learned(V123).sum() == 2
    # V1 and V2 are hidden now. V3.s (6) is set and every bin changes.
    tracker.update(StepRecord("medium", 6, 4, (1,) * 9, (2,) * 9), V345)
    now = tracker.log_odds
    # Every candidate with a pair outside V3 to V5 keeps its log-odds, also
    # (V3.s, V1.s) and (V3.s, V2.s), although V3.s was set.
    outside = [p for p in range(30) if p not in V345]
    assert bits(now[outside, :]) == bits(kept[outside, :])
    assert bits(now[:, outside]) == bits(kept[:, outside])
    assert tracker.learned(V345).sum() == 6  # V3.s to the six pairs of V4 and V5
    # V1 to V3 are visible again: the two old edges count again, and the new
    # edges of V3.s to V4 and V5 are not among these pairs.
    learned = tracker.learned(V123)
    assert {(int(i), int(j)) for i, j in zip(*np.nonzero(learned))} == {(3, 0), (3, 7)}


# One full run in the flat regime


@functools.cache
def full_run():
    """Seed 0, flat, "observation", fixed-medium, with all six trackers fed by on_step.

    Returns the six trackers after the run and, for each, the learned edges
    among the visible pairs at the end of each of the ten tasks.
    """
    world = make_world(0)
    trackers = tuple(Tracker(v, "flat", "observation") for v in VARIANTS)
    visible = [visible_pairs(task) for task in world.tasks]
    ends = [[] for _ in VARIANTS]

    def on_step(task, episode, step, record):
        for tracker in trackers:
            tracker.update(record, visible[task])
        if episode == EPISODES_PER_TASK - 1 and step == STEPS_PER_EPISODE - 1:
            for k, tracker in enumerate(trackers):
                ends[k].append(int(tracker.learned(visible[task]).sum()))

    run(world, "flat", "observation", "fixed-medium", on_step)
    return trackers, tuple(tuple(e) for e in ends)


def test_full_run_both_versions_agree():
    trackers, ends = full_run()
    for b in START_BELIEFS:
        aware = VARIANTS.index(Variant(b, "noise-aware"))
        blind = VARIANTS.index(Variant(b, "noise-blind"))
        assert bits(trackers[aware].log_odds) == bits(trackers[blind].log_odds), b
        assert ends[aware] == ends[blind], b


def test_full_run_pinned():
    trackers, ends = full_run()
    for k, variant in enumerate(VARIANTS):
        learned, digest = PINNED[variant.start_belief]
        assert ends[k] == learned, variant
        assert table_digest(trackers[k].log_odds) == digest, variant
