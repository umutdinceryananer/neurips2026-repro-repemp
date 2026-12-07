"""Tests for the loop of a run (SPEC.md A4.1, A4.6, A2.7, A10.4 to A10.7, P8)."""

import dataclasses
import functools
import hashlib
import itertools

import numpy as np
import pytest

import repro_wu.run as run_module
from repro_wu.beliefs import VARIANTS, Tracker, Variant
from repro_wu.conditions import Condition, fixed_level, random_pair
from repro_wu.levels import LEVELS
from repro_wu.readings import NOISE_MODELS
from repro_wu.regimes import REGIMES
from repro_wu.run import run
from repro_wu.state import State
from repro_wu.step import draw_value, take_step, uniform_level, uniform_pair
from repro_wu.streams import run_streams
from repro_wu.tasks import visible_pairs
from repro_wu.world import make_world

# The conditions, written by hand: name, id and fixed level.
FIXED = (("fixed-coarse", 0, "coarse"), ("fixed-medium", 1, "medium"), ("fixed-fine", 2, "fine"))
LEVEL_OF = {name: level for name, _, level in FIXED}

# sha256 hex digests of three whole runs with the default budget, for seed 0
# and the regime "R-medium". The digest is taken over one ASCII line per
# step, "<task> <episode> <step> <level> <pair> <value> <before> <after>\n",
# with task, episode and step counted from 0 and the bins of before and
# after joined by commas. These pins were made with this package itself, so
# they only guard against a later change of the code. They will be compared
# with numbers computed outside this repo.
DIGESTS = {
    ("fixed-coarse", "mechanism"):
        "f8825897046f05b6bdf8d0d4ac1fb5a5df109c73c2b75b8945dfe66d853853be",
    ("fixed-medium", "mechanism"):
        "e84a03f2c555a1f6a3a8f2160f9946ba821afed8bb788ff55fc22a1f5573def7",
    ("fixed-fine", "observation"):
        "0c2f5b7c471d747ea21416a8a3f74f2b588339e8863408f0d9da13aae0fd56f2",
}
# The first line of the "fixed-medium" run above, made in the same way.
FIRST_LINE_FIXED_MEDIUM = (
    "0 0 0 medium 6 3 1,2,2,4,1,2,1,4,1,3,4,2,3,4,3,1,3,3 1,2,2,4,1,2,1,4,1,3,4,2,3,4,3,1,3,3\n"
)

# Nine short runs: seeds 0 to 2 and the three conditions. Run k gets regime
# k % 4 and noise model k % 2, so every regime and both models occur.
NINE_RUNS = [
    (seed, name, condition_id, level, REGIMES[k % 4], NOISE_MODELS[k % 2])
    for k, (seed, (name, condition_id, level)) in enumerate(itertools.product(range(3), FIXED))
]


@functools.cache
def world_of(seed):
    return make_world(seed)


def collect(world, regime, model, name, **budget):
    """Every call of on_step in a run, as (task, episode, step, record)."""
    calls = []
    assert run(world, regime, model, name, lambda *call: calls.append(call), **budget) is None
    return calls


def rebuild(world, regime, model, condition_id, level, episodes, steps):
    """The loop of the module docstring, written out by hand."""
    calls = []
    level_rule, pair_rule = fixed_level(level), random_pair
    streams = run_streams(world.seed, REGIMES.index(regime), condition_id)
    for task in range(10):
        visible = visible_pairs(world.tasks[task])
        for episode in range(episodes):
            # A2.7: every episode starts from the initial state of the task.
            state = State(world.graph, world.initial_states[task])
            for step in range(steps):
                chosen = level_rule(streams.choices, visible, None)
                pair = pair_rule(streams.choices, visible, chosen, None)
                value = draw_value(streams.values)
                record = take_step(state, visible, chosen, pair, value, regime, model,
                                   streams.noise)
                calls.append((task, episode, step, record))
    return calls


def line(task, episode, step, record):
    before = ",".join(map(str, record.before))
    after = ",".join(map(str, record.after))
    return (f"{task} {episode} {step} {record.level} {record.pair} {record.value} "
            f"{before} {after}\n")


def check_records(world, name, calls):
    """Level of the condition, a pair visible in its task, a value from 1 to 16."""
    visible = [visible_pairs(task) for task in world.tasks]
    for task, _, _, record in calls:
        assert record.level == LEVEL_OF[name]
        assert record.pair in visible[task]
        assert 1 <= record.value <= 16


def test_order_of_the_calls_with_the_default_budget():
    calls = collect(world_of(0), "R-medium", "observation", "fixed-coarse")
    assert len(calls) == 10_000
    assert [call[:3] for call in calls] == list(
        itertools.product(range(10), range(10), range(100))
    )


def test_the_nine_runs_cover_every_regime_and_both_models():
    assert {r[4] for r in NINE_RUNS} == set(REGIMES)
    assert {r[5] for r in NINE_RUNS} == set(NOISE_MODELS)


@pytest.mark.parametrize(("seed", "name", "condition_id", "level", "regime", "model"), NINE_RUNS)
def test_run_against_a_rebuild(seed, name, condition_id, level, regime, model):
    world = world_of(seed)
    got = collect(world, regime, model, name, episodes=3, steps=20)
    assert len(got) == 10 * 3 * 20
    assert got == rebuild(world, regime, model, condition_id, level, episodes=3, steps=20)
    check_records(world, name, got)


def test_the_level_is_drawn_before_the_pair(monkeypatch):
    # The fixed levels draw nothing, so this test swaps in a condition whose
    # level rule draws from the choices stream, with an id that is not in
    # the table. P8 and A10.7: the level comes first on that stream.
    drawing = Condition(7, "drawing-level", lambda rng, visible, beliefs: uniform_level(rng),
                        random_pair, reads_beliefs=False)
    monkeypatch.setattr(run_module, "condition", lambda name: drawing)
    world = world_of(0)
    got = collect(world, "R-medium", "mechanism", "drawing-level", episodes=2, steps=10)
    streams = run_streams(0, 2, 7)
    expected = []
    for task in range(10):
        visible = visible_pairs(world.tasks[task])
        for episode in range(2):
            state = State(world.graph, world.initial_states[task])
            for step in range(10):
                level = uniform_level(streams.choices)
                pair = uniform_pair(streams.choices, visible)
                value = draw_value(streams.values)
                expected.append((task, episode, step, take_step(
                    state, visible, level, pair, value, "R-medium", "mechanism", streams.noise)))
    assert got == expected
    assert len({call[3].level for call in got}) == 3


@pytest.mark.parametrize("model", NOISE_MODELS)
def test_the_state_is_reset_at_the_start_of_every_episode(model):
    world = world_of(1)
    two = collect(world, "R-fine", model, "fixed-fine", episodes=2, steps=50)
    one = collect(world, "R-fine", model, "fixed-fine", episodes=1, steps=100)
    for task in range(10):
        a = [call[3] for call in two if call[0] == task]
        b = [call[3] for call in one if call[0] == task]
        assert len(a) == len(b) == 100
        assert a[:50] == b[:50], task
        # The same choices and values, but not the same state.
        assert [(r.pair, r.value) for r in a[50:]] == [(r.pair, r.value) for r in b[50:]], task
        assert any((x.before, x.after) != (y.before, y.after)
                   for x, y in zip(a[50:], b[50:], strict=True)), task


def test_a_run_does_not_depend_on_what_ran_before():
    # A10.6. The same run before and after other runs.
    world = world_of(2)
    alone = collect(world, "flat", "mechanism", "fixed-medium", episodes=2, steps=10)
    collect(world, "flat", "mechanism", "fixed-coarse", episodes=2, steps=10)
    collect(world_of(0), "R-coarse", "observation", "fixed-fine", episodes=1, steps=5)
    assert collect(world, "flat", "mechanism", "fixed-medium", episodes=2, steps=10) == alone


def test_two_conditions_give_different_records():
    world = world_of(0)
    coarse = [c[3] for c in collect(world, "R-medium", "mechanism", "fixed-coarse",
                                    episodes=1, steps=20)]
    medium = [c[3] for c in collect(world, "R-medium", "mechanism", "fixed-medium",
                                    episodes=1, steps=20)]
    assert coarse != medium
    # Not only the level: the condition id gives other streams (A10.4).
    assert [r.pair for r in coarse] != [r.pair for r in medium]
    assert [r.value for r in coarse] != [r.value for r in medium]


# A10.6. Runs that differ only in the tracker variant may choose other levels
# and pairs, but they get the same value at every step and the same draws
# behind every reading. No rule reads the beliefs yet, so rule pairs that
# choose differently stand in for the variants, all under the id of one
# condition. The four cases cover every regime, both noise models and all
# three ids.
A10_6_CASES = [
    (0, "flat", "mechanism", "fixed-coarse"),
    (1, "R-coarse", "observation", "fixed-medium"),
    (2, "R-medium", "mechanism", "fixed-fine"),
    (0, "R-fine", "observation", "fixed-medium"),
]


class RecordingNormals(np.random.Generator):
    """A numpy Generator that keeps a copy of every standard_normal draw.

    It draws from the bit generator it is given, so it gives the same
    numbers as the Generator it stands in for.
    """

    def __init__(self, bit_generator, draws):
        super().__init__(bit_generator)
        self.draws = draws

    def standard_normal(self, *args, **kwargs):
        z = super().standard_normal(*args, **kwargs)
        self.draws.append(np.copy(z))
        return z


def choosing_rules(level):
    """Four (level rule, pair rule) pairs that choose differently.

    "own" is the pair of the fixed-level condition of this level. The other
    three pick other levels and pairs, and they make other numbers of draws
    on the choices stream: two in every step, one to four, or none.
    """
    other = LEVELS[(LEVELS.index(level) + 1) % 3]
    count = [0]

    def counting_level(rng, visible, beliefs):
        count[0] += 1
        rng.random(int(rng.integers(0, 4)))
        return LEVELS[count[0] // 3 % 3]

    def counting_pair(rng, visible, level, beliefs):
        return visible[count[0] * 7 % len(visible)]

    return {
        "own": (fixed_level(level), random_pair),
        "uniform": (lambda rng, visible, beliefs: uniform_level(rng),
                    lambda rng, visible, level, beliefs: uniform_pair(rng, visible)),
        "counting": (counting_level, counting_pair),
        "silent": (lambda rng, visible, beliefs: other,
                   lambda rng, visible, level, beliefs: visible[0]),
    }


@pytest.mark.parametrize(("seed", "regime", "model", "name"), A10_6_CASES)
def test_rules_that_choose_differently_get_the_same_values_and_noise_draws(
    monkeypatch, seed, regime, model, name
):
    world = world_of(seed)
    condition_id = {n: c for n, c, _ in FIXED}[name]
    results = {}
    for label, (level_rule, pair_rule) in choosing_rules(LEVEL_OF[name]).items():
        swapped = Condition(condition_id, name, level_rule, pair_rule, reads_beliefs=False)
        draws = []

        def recording_streams(*key, draws=draws):
            streams = run_streams(*key)
            return streams._replace(noise=RecordingNormals(streams.noise.bit_generator, draws))

        monkeypatch.setattr(run_module, "condition", lambda _, swapped=swapped: swapped)
        monkeypatch.setattr(run_module, "run_streams", recording_streams)
        records = [c[3] for c in collect(world, regime, model, name, episodes=2, steps=20)]
        # One draw for each of the two readings of a step (A10.7).
        assert len(draws) == 2 * len(records) == 2 * 10 * 2 * 20, label
        results[label] = (records, draws)

    own_records, own_draws = results["own"]
    for label, (records, draws) in results.items():
        assert [r.value for r in records] == [r.value for r in own_records], label
        assert all(np.array_equal(a, b) for a, b in zip(draws, own_draws, strict=True)), label
        if label != "own":
            # The rules did choose differently.
            assert any(r.level != o.level for r, o in zip(records, own_records)), label
            assert any(r.pair != o.pair for r, o in zip(records, own_records)), label


# Runs with a tracker (A5.3, A5.9, A10.6). The rules of the stand-in condition
# read the beliefs. No run here is in R-medium, because NOTES.md counts the
# first run there in which a level rule chooses as the first run that
# produces a group 3 number.


def reading_level(rng, visible, beliefs):
    """A level that depends on the beliefs, after 0 to 2 draws that do too."""
    learned = int(beliefs.learned(visible).sum())
    rng.random(learned % 3)
    return LEVELS[learned % 3]


def reading_pair(rng, visible, level, beliefs):
    """A pair that depends on the beliefs and on one draw."""
    learned = int(beliefs.learned(visible).sum())
    return visible[(learned + int(rng.integers(0, len(visible)))) % len(visible)]


def bits(tracker):
    """The bytes of the table of a tracker, to compare tables bit for bit."""
    return tracker.log_odds.tobytes()


@pytest.mark.parametrize(
    ("regime", "variant"),
    [("flat", Variant(0.5, "noise-aware")), ("R-coarse", Variant(0.125, "noise-blind"))],
)
def test_the_rules_see_the_beliefs_after_the_step_before(monkeypatch, regime, variant):
    world = world_of(0)
    tracker = Tracker(variant, regime, "observation")
    # A second tracker, updated here from the records, always one step behind
    # until on_step brings it up to date.
    again = Tracker(variant, regime, "observation")
    calls = []

    def level_rule(rng, visible, beliefs):
        assert beliefs is tracker and bits(tracker) == bits(again)
        calls.append("level")
        return reading_level(rng, visible, beliefs)

    def pair_rule(rng, visible, level, beliefs):
        assert beliefs is tracker and bits(tracker) == bits(again)
        calls.append("pair")
        return reading_pair(rng, visible, level, beliefs)

    def on_step(task, episode, step, record):
        # The update of this step is done, and it changed the table. So an
        # update that came too early or too late would be seen.
        assert bits(tracker) != bits(again)
        again.update(record, visible_pairs(world.tasks[task]))
        assert bits(tracker) == bits(again)
        calls.append("on_step")

    reader = Condition(7, "reader", level_rule, pair_rule, reads_beliefs=True)
    monkeypatch.setattr(run_module, "condition", lambda name: reader)
    run(world, regime, "observation", "reader", on_step, episodes=2, steps=10, tracker=tracker)
    assert calls == ["level", "pair", "on_step"] * (10 * 2 * 10)


@pytest.mark.parametrize(
    ("seed", "regime", "variants"),
    [
        (0, "flat", (Variant(0.5, "noise-aware"), Variant(0.019, "noise-aware"))),
        (1, "R-coarse", (Variant(0.5, "noise-aware"), Variant(0.5, "noise-blind"))),
    ],
)
def test_two_variants_that_choose_differently_get_the_same_values_and_noise_draws(
    monkeypatch, seed, regime, variants
):
    # Both runs keep the id of the condition (A5.9).
    reader = Condition(7, "reader", reading_level, reading_pair, reads_beliefs=True)
    monkeypatch.setattr(run_module, "condition", lambda name: reader)
    results = []
    for variant in variants:
        draws = []

        def recording_streams(*key, draws=draws):
            streams = run_streams(*key)
            return streams._replace(noise=RecordingNormals(streams.noise.bit_generator, draws))

        monkeypatch.setattr(run_module, "run_streams", recording_streams)
        calls = collect(world_of(seed), regime, "observation", "reader", episodes=2, steps=20,
                        tracker=Tracker(variant, regime, "observation"))
        assert len(draws) == 2 * len(calls) == 2 * 10 * 2 * 20
        results.append(([c[3] for c in calls], draws))
    (one, one_draws), (two, two_draws) = results
    assert [r.value for r in one] == [r.value for r in two]
    assert all(np.array_equal(a, b) for a, b in zip(one_draws, two_draws, strict=True))
    # The two variants did choose differently.
    assert any(a.level != b.level for a, b in zip(one, two, strict=True))
    assert any(a.pair != b.pair for a, b in zip(one, two, strict=True))


def test_a_tracker_does_not_change_a_fixed_level_run():
    args = (world_of(1), "R-fine", "observation", "fixed-medium")
    tracker = Tracker(VARIANTS[2], "R-fine", "observation")
    start = bits(tracker)
    watched = collect(*args, episodes=2, steps=10, tracker=tracker)
    assert watched == collect(*args, episodes=2, steps=10)
    assert bits(tracker) != start


@pytest.mark.parametrize(("name", "model"), list(DIGESTS))
def test_pinned_digests_of_three_whole_runs(name, model):
    world = world_of(0)
    calls = collect(world, "R-medium", model, name)
    assert len(calls) == 10_000
    check_records(world, name, calls)
    text = "".join(line(*call) for call in calls)
    assert hashlib.sha256(text.encode("ascii")).hexdigest() == DIGESTS[(name, model)]
    if name == "fixed-medium":
        assert line(*calls[0]) == FIRST_LINE_FIXED_MEDIUM


# Errors. All inputs are checked before the first step.


def check_run_raises(error, match, **changes):
    calls = []
    args = dict(world=world_of(0), regime="R-medium", model="mechanism",
                condition_name="fixed-medium", on_step=lambda *call: calls.append(call),
                episodes=1, steps=1)
    args.update(changes)
    with pytest.raises(error, match=match):
        run(**args)
    assert calls == []


@pytest.mark.parametrize("bad", ["R-Medium", "", "medium", "fixed-medium", None, 2])
def test_unknown_regime(bad):
    check_run_raises(ValueError, r"^unknown regime ", regime=bad)


@pytest.mark.parametrize("bad", ["Mechanism", "", "R-medium", None, 0])
def test_unknown_model(bad):
    check_run_raises(ValueError, r"^unknown noise model ", model=bad)


@pytest.mark.parametrize("bad", ["fixed_medium", "Fixed-medium", "", "medium", None, 1])
def test_unknown_condition(bad):
    check_run_raises(ValueError, r"^unknown condition ", condition_name=bad)


@pytest.mark.parametrize("which", ["episodes", "steps"])
@pytest.mark.parametrize(
    ("bad", "error"),
    [(0, ValueError), (-1, ValueError), (2.5, TypeError), (True, TypeError),
     (1.0, TypeError), (None, TypeError), ("10", TypeError)],
)
def test_bad_budget(which, bad, error):
    check_run_raises(error, rf"^{which} ", **{which: bad})


@pytest.mark.parametrize("bad", [None, "world", make_world(0).graph, {"seed": 0}])
def test_world_that_is_not_a_world(bad):
    check_run_raises(TypeError, r"^world must be a World", world=bad)


def test_world_without_ten_tasks():
    world = world_of(0)
    for short in (dataclasses.replace(world, tasks=world.tasks[:9]),
                  dataclasses.replace(world, initial_states=world.initial_states[:9])):
        check_run_raises(ValueError, r"^a run needs a world with 10 tasks", world=short)


@pytest.mark.parametrize("bad", [5, "print", [len]])
def test_on_step_must_be_callable(bad):
    check_run_raises(TypeError, r"^on_step must be callable", on_step=bad)


def test_a_condition_that_reads_the_beliefs_needs_a_tracker(monkeypatch):
    def rule(*args):
        raise AssertionError("a rule was called")

    reader = Condition(7, "reader", rule, rule, reads_beliefs=True)
    monkeypatch.setattr(run_module, "condition", lambda name: reader)
    check_run_raises(ValueError, r"^the rules of the condition 'reader' .* needs a tracker")
    # With a tracker the run gets as far as the first rule.
    check_run_raises(AssertionError, "a rule was called",
                     tracker=Tracker(VARIANTS[0], "R-medium", "mechanism"))


@pytest.mark.parametrize(
    ("regime", "model"),
    [("flat", "mechanism"), ("R-fine", "mechanism"), ("R-medium", "observation"),
     ("flat", "observation")],
)
def test_a_tracker_for_another_regime_or_noise_model(regime, model):
    # check_run_raises runs in R-medium with "mechanism".
    tracker = Tracker(VARIANTS[0], regime, model)
    start = bits(tracker)
    check_run_raises(ValueError, r"^the tracker was made for the regime ", tracker=tracker)
    assert bits(tracker) == start


@pytest.mark.parametrize("bad", [VARIANTS[0], "0.5-aware", 0, False, Tracker])
def test_tracker_must_be_a_tracker(bad):
    check_run_raises(TypeError, r"^tracker must be a Tracker or None", tracker=bad)


def test_a_run_without_on_step():
    assert run(world_of(0), "flat", "observation", "fixed-fine", episodes=1, steps=3) is None


def test_numpy_inputs_work_like_plain_ones():
    world = world_of(0)
    plain = collect(world, "R-medium", "mechanism", "fixed-fine", episodes=2, steps=5)
    numpy_args = collect(world, np.str_("R-medium"), np.str_("mechanism"), np.str_("fixed-fine"),
                         episodes=np.int64(2), steps=np.int8(5))
    assert numpy_args == plain
