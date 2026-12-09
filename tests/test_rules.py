"""Tests for the rules of the main comparison and scripts/level_rules.py
(SPEC.md A6, A7, A12, A13, A14, A16).

No test steps a condition of A16 through R-medium, and no test computes the
RepEmp scores with the noise values of R-medium. A run of such a condition
there is the first run that produces a group 3 number (NOTES.md).
"""

import importlib.util
import itertools
import math
import statistics
from pathlib import Path

import numpy as np
import pytest

from repro_wu.beliefs import VARIANTS, Tracker, Variant, variant_name
from repro_wu.f1 import TaskValues
from repro_wu.rules import (
    BIN_WIDTH,
    EPS,
    READINGS,
    TIE_MARGIN,
    capacity,
    envemp_pair,
    envemp_scores,
    infogain_level,
    information,
    random_level,
    reliability,
    repemp_level,
    repemp_scores,
    select,
)
from repro_wu.run import run
from repro_wu.state import State
from repro_wu.step import StepRecord, draw_value, take_step, uniform_level
from repro_wu.streams import run_streams
from repro_wu.tasks import visible_pairs
from repro_wu.world import make_world

REPO = Path(__file__).resolve().parent.parent
LEVELS = ("coarse", "medium", "fine")
REGIMES = ("flat", "R-coarse", "R-medium", "R-fine")

# The noise of the three levels (P7), without R-medium.
NOISE = {"flat": (0.5, 0.5, 0.5), "R-coarse": (0.5, 2.0, 3.0), "R-fine": (2.0, 2.0, 0.5)}

# s(l) for coarse, medium and fine, from NOTES.md, tries of 7 December, the rules.
S = {
    ("width", "flat"): (2.000, 6.000, 13.996),
    ("width", "R-coarse"): (2.000, 5.467, 7.043),
    ("width", "R-fine"): (1.999, 5.467, 13.996),
    ("half", "flat"): (2.000, 5.998, 12.933),
    ("half", "R-coarse"): (2.000, 3.677, 3.767),
    ("half", "R-fine"): (1.734, 3.677, 12.933),
}

# The conditions of A16: name and id.
A16 = (
    ("repemp-width+envemp", 3),
    ("repemp-half+envemp", 4),
    ("infogain+envemp", 5),
    ("random+envemp", 6),
)

V123 = visible_pairs((0, 1, 2))  # V1, V2, V3: pairs 0 to 8
V345 = visible_pairs((2, 3, 4))  # V3, V4, V5: pairs 6 to 14


class Scripted(np.random.Generator):
    """A Generator that gives x and k and records how it is called."""

    def __init__(self, x, k):
        super().__init__(np.random.PCG64(0))
        self.x, self.k, self.calls = x, k, []

    def random(self, *args):
        self.calls.append(("random", *args))
        return self.x

    def integers(self, *args):
        self.calls.append(("integers", *args))
        return self.k


def changed(pair, *places, visible=V123):
    """A record at the level fine: pair was set, and the bins at these places changed."""
    after = [1] * len(visible)
    for place in places:
        after[place] = 2
    return StepRecord("fine", pair, 1, (1,) * len(visible), tuple(after))


# The selection (A7)


def test_select_candidates_and_draws():
    options, scores = ("a", "b", "c", "d"), (1.0, 3.0, 2.0, 3.0)
    below = math.nextafter(0.05, 0)
    assert EPS == 0.05
    for x, candidates in ((0.0, "abcd"), (below, "abcd"), (0.05, "bd"), (0.5, "bd"), (0.999, "bd")):
        for k, expected in enumerate(candidates):
            rng = Scripted(x, k)
            assert select(rng, options, scores) == expected, x
            # Exactly two draws, in this order.
            assert rng.calls == [("random",), ("integers", 0, len(candidates))], x


def candidates(scores):
    """The candidates of select when x is not below EPS, found from the draw of k."""
    rng = Scripted(0.5, 0)
    select(rng, tuple(range(len(scores))), scores)
    return rng.calls[1][2]


def test_near_ties_are_ties():
    # A7.4, A7.6. With m the highest score, every score of at least
    # m - 1e-9 * max(1, |m|) ties with it.
    assert TIE_MARGIN == 1e-9
    almost = math.nextafter(3.0, 0)
    rng = Scripted(0.5, 2)
    assert select(rng, (10, 20, 30), [almost, 3.0, almost]) == 30
    assert rng.calls == [("random",), ("integers", 0, 3)]
    assert candidates([1.0, math.nextafter(1.0, 2)]) == 2
    assert candidates([1.0 - 2e-9, 1.0]) == 1
    assert candidates([0.0, 0.0, 0.0]) == 3
    assert candidates([0.0, 1e-9, 0.0]) == 3
    assert candidates([0.0, 2e-9, 0.0]) == 1


@pytest.mark.parametrize("m", [1.0, 0.5, 0.0, 5.0, 37.25, -3.0, 1e6])
def test_near_ties_at_the_limit(m):
    limit = m - 1e-9 * max(1, abs(m))
    assert candidates([limit, m]) == 2
    assert candidates([m, math.nextafter(limit, -math.inf)]) == 1


def test_select_always_draws_k():
    rng = Scripted(0.5, 0)
    assert select(rng, (10,), [0.0]) == 10
    assert rng.calls == [("random",), ("integers", 0, 1)]


def test_select_on_a_real_stream():
    rng, again = run_streams(0, 0, 3).choices, run_streams(0, 0, 3).choices
    n = 60_000
    picks = []
    for _ in range(n):
        picks.append(select(rng, LEVELS, (0.0, 1.0, 5.0)))
        x = again.random()
        k = int(again.integers(0, 3 if x < 0.05 else 1))
        assert picks[-1] == (LEVELS[k] if x < 0.05 else "fine")
    assert rng.random() == again.random()
    # .05 / 3 for a level that is never the best, .95 + .05 / 3 for the best (A7).
    for level, share in (("coarse", 0.05 / 3), ("medium", 0.05 / 3), ("fine", 0.95 + 0.05 / 3)):
        assert abs(picks.count(level) / n - share) < 0.003, level


def test_select_refuses_wrong_inputs_and_draws_nothing():
    for options, scores in (((), ()), ((1, 2), (1.0,)), ((1,), (1.0, 2.0))):
        rng = Scripted(0.5, 0)
        with pytest.raises(ValueError):
            select(rng, options, scores)
        assert rng.calls == []
    with pytest.raises(TypeError):
        select(np.random, (1,), (1.0,))


# RepEmp (A6)


def test_bin_widths_and_expressible_goals():
    assert BIN_WIDTH == {"coarse": 8, "medium": 4, "fine": 2}
    assert READINGS == ("width", "half")
    # Without noise every goal counts 1 bit: 2, 6 and 14 goals (A6.3).
    for reading in READINGS:
        assert [information(reading, level, 1e-6) for level in LEVELS] == [2.0, 6.0, 14.0]


def test_reliability_is_the_chance_of_a_small_error():
    for sigma in (0.5, 2.0, 3.0):
        error = statistics.NormalDist(0, sigma)
        for width in (2, 4, 8):
            inside = error.cdf(width) - error.cdf(-width)
            assert reliability("width", width, sigma) == pytest.approx(inside, abs=1e-12)
            inside = error.cdf(width / 2) - error.cdf(-width / 2)
            assert reliability("half", width, sigma) == pytest.approx(inside, abs=1e-12)
    with pytest.raises(ValueError, match="unknown reading"):
        reliability("full", 2, 0.5)


def test_capacity_is_the_largest_information_of_a_z_channel():
    def entropy(p):
        return 0.0 if p in (0.0, 1.0) else -p * math.log2(p) - (1 - p) * math.log2(1 - p)

    # a is the chance that the learner goes for the goal.
    for r in (0.05, 0.26, 0.5, 0.9, 0.9999):
        best = max(entropy(a * r) - a * entropy(r) for a in np.linspace(0, 1, 5001).tolist())
        assert capacity(r) == pytest.approx(best, abs=1e-6), r
    assert capacity(1.0) == 1.0
    assert capacity(math.nextafter(1.0, 0)) == pytest.approx(1.0, abs=1e-12)


@pytest.mark.parametrize(("reading", "regime"), list(S))
def test_information_against_the_table_of_the_notes(reading, regime):
    got = [information(reading, level, sigma) for level, sigma in zip(LEVELS, NOISE[regime])]
    assert [f"{x:.3f}" for x in got] == [f"{x:.3f}" for x in S[(reading, regime)]]


def test_n_counts_the_visible_pairs_with_a_learned_edge_from_a_visible_pair():
    tracker = Tracker(Variant(0.5, "noise-aware"), "flat", "observation")

    def n(visible):
        # With this start belief one change makes a learned edge.
        scores = repemp_scores("width", visible, tracker)
        counts = [score / information("width", v, 0.5) for score, v in zip(scores, LEVELS)]
        assert counts == pytest.approx([counts[0]] * 3)
        return round(counts[0], 9)

    assert repemp_scores("width", V123, tracker) == [0.0, 0.0, 0.0]
    tracker.update(changed(3, 0, 7), V123)  # V2.s to V1.s and to V3.w
    assert n(V123) == 2
    # V3.w is visible here too, but its edge comes from a hidden pair.
    assert n(V345) == 0
    tracker.update(changed(0, 7), V123)  # V1.s to V3.w: a second edge to the same pair
    assert n(V123) == 2
    tracker.update(changed(6, 3, 4, 5), V123)  # V3.s to all pairs of V2
    assert n(V123) == 5


@pytest.mark.parametrize("reading", READINGS)
@pytest.mark.parametrize("regime", list(NOISE))
def test_the_repemp_rules_have_the_noise_knowledge_of_the_tracker(reading, regime):
    for knowledge, noise in (("noise-aware", NOISE[regime]), ("noise-blind", (0.5, 0.5, 0.5))):
        tracker = Tracker(Variant(0.5, knowledge), regime, "observation")
        tracker.update(changed(3, 0), V123)  # n is 1
        assert repemp_scores(reading, V123, tracker) == [
            information(reading, level, sigma) for level, sigma in zip(LEVELS, noise)
        ]


@pytest.mark.parametrize("reading", READINGS)
def test_repemp_level_takes_the_best_level_or_draws_on_a_tie(reading):
    rule = repemp_level(reading)
    tracker = Tracker(Variant(0.5, "noise-aware"), "R-coarse", "observation")
    for k, level in enumerate(LEVELS):  # n is 0, so the three scores tie
        rng = Scripted(0.5, k)
        assert rule(rng, V123, tracker) == level
        assert rng.calls == [("random",), ("integers", 0, 3)]
    tracker.update(changed(3, 0), V123)
    rng = Scripted(0.5, 0)
    assert rule(rng, V123, tracker) == "fine"
    assert rng.calls == [("random",), ("integers", 0, 1)]
    assert rule(Scripted(0.01, 1), V123, tracker) == "medium"  # exploration
    with pytest.raises(ValueError, match="unknown reading"):
        repemp_level("both")


# InfoGain and uniform random (A14, A12)


def test_infogain_level_is_a_tie_of_three():
    for x, (k, level) in itertools.product((0.01, 0.5), enumerate(LEVELS)):
        rng = Scripted(x, k)
        assert infogain_level(rng, V123, None) == level
        assert rng.calls == [("random",), ("integers", 0, 3)]


def test_random_level_makes_the_one_draw_of_uniform_level():
    rng, again = run_streams(1, 0, 6).choices, run_streams(1, 0, 6).choices
    for _ in range(50):
        assert random_level(rng, V123, None) == uniform_level(again)
    assert rng.random() == again.random()
    scripted = Scripted(0.5, 2)
    assert random_level(scripted, V123, None) == "fine"
    assert scripted.calls == [("integers", 0, 3)]


# EnvEmp (A13)


def test_envemp_scores_are_sums_of_beliefs():
    tracker = Tracker(Variant(0.125, "noise-aware"), "flat", "observation")
    # Nothing tested: six candidates with the start belief each, an exact tie.
    b = tracker.belief(0, 3)
    assert envemp_scores(V123, tracker) == [math.fsum([b] * 6)] * 9
    for record in (changed(3, 0, 7), changed(3, 0), changed(8, 1)):
        tracker.update(record, V123)
    for visible in (V123, V345):
        odds = tracker.log_odds.tolist()
        assert envemp_scores(visible, tracker) == [
            math.fsum(1 / (1 + math.exp(-odds[p][q])) for q in visible if q // 3 != p // 3)
            for p in visible
        ]


def test_envemp_pair_takes_the_best_pair_at_every_level():
    tracker = Tracker(Variant(0.125, "noise-aware"), "flat", "observation")
    tracker.update(changed(4, 0, 1, 2, 6, 7, 8), V123)  # every bin changes when V2.w is set
    for level in LEVELS:
        rng = Scripted(0.5, 0)
        assert envemp_pair(rng, V123, level, tracker) == 4
        assert rng.calls == [("random",), ("integers", 0, 1)]
        assert envemp_pair(Scripted(0.01, 8), V123, level, tracker) == 8  # exploration
    # V2 is hidden: the nine pairs tie, and k counts in the order of visible.
    rng = Scripted(0.5, 5)
    assert envemp_pair(rng, V345, "fine", tracker) == V345[5]
    assert rng.calls == [("random",), ("integers", 0, 9)]


# Whole runs of the conditions of A16


def pick(rng, options, scores):
    """The selection of A7.4, written a second time."""
    if rng.random() < 0.05:
        best = list(options)
    else:
        top = max(scores)
        best = [o for o, s in zip(options, scores) if not s < top - 1e-9 * max(1.0, abs(top))]
    return best[int(rng.integers(0, len(best)))]


def rebuild(world, regime, name, condition_id, variant, episodes, steps):
    """The records of a run, with the rules written out here from SPEC.md."""
    streams = run_streams(world.seed, REGIMES.index(regime), condition_id)
    tracker = Tracker(variant, regime, "observation")
    known = NOISE[regime] if variant.knowledge == "noise-aware" else (0.5, 0.5, 0.5)
    part = 1 if "width" in name else 2
    s = []
    for level, sigma in enumerate(known):
        total = 0.0
        for goal in range(level + 1):  # coarse, then medium, then fine
            r = math.erf((8, 4, 2)[goal] / part / (sigma * math.sqrt(2)))
            c = 1.0 if r == 1 else math.log2(1 + r * (1 - r) ** ((1 - r) / r))
            total += (2, 4, 8)[goal] * c
        s.append(total)
    records = []
    for task in range(10):
        visible = visible_pairs(world.tasks[task])
        for _ in range(episodes):
            state = State(world.graph, world.initial_states[task])
            for _ in range(steps):
                odds = tracker.log_odds.tolist()
                if name.startswith("repemp"):
                    n = sum(any(odds[p][q] > 0 for p in visible) for q in visible)
                    level = pick(streams.choices, LEVELS, [n * x for x in s])
                elif name.startswith("infogain"):
                    level = pick(streams.choices, LEVELS, [1.0] * 3)
                else:
                    level = LEVELS[int(streams.choices.integers(0, 3))]
                reach = [
                    math.fsum(1 / (1 + math.exp(-odds[p][q])) for q in visible if q // 3 != p // 3)
                    for p in visible
                ]
                pair = pick(streams.choices, visible, reach)
                value = draw_value(streams.values)
                record = take_step(state, visible, level, pair, value, regime, "observation",
                                   streams.noise)
                tracker.update(record, visible)
                records.append(record)
    return records


@pytest.mark.parametrize(("name", "condition_id"), A16)
@pytest.mark.parametrize(
    ("seed", "regime", "variant"),
    [
        (0, "flat", Variant(0.5, "noise-aware")),
        (1, "R-coarse", Variant(0.125, "noise-aware")),
        (2, "R-fine", Variant(0.019, "noise-blind")),
        (3, "R-fine", Variant(0.5, "noise-aware")),
    ],
)
def test_runs_of_the_conditions_against_a_rebuild(name, condition_id, seed, regime, variant):
    world = make_world(seed)
    got = []
    run(world, regime, "observation", name, lambda task, episode, step, record: got.append(record),
        episodes=2, steps=15, tracker=Tracker(variant, regime, "observation"))
    assert len(got) == 10 * 2 * 15
    assert got == rebuild(world, regime, name, condition_id, variant, 2, 15)


# scripts/level_rules.py


def load_script():
    spec = importlib.util.spec_from_file_location("level_rules", REPO / "scripts" / "level_rules.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_level_rules_script_refuses_r_medium(tmp_path, monkeypatch):
    script = load_script()

    def no_run(*args, **kwargs):
        raise AssertionError("a run was started")

    monkeypatch.setattr(script, "variant_run", no_run)
    monkeypatch.setattr(script, "REPO", tmp_path)
    for regime in ("R-medium", "r-medium", "R-none", "medium", ""):
        with pytest.raises(SystemExit) as refused:
            script.regime_from([regime])
        assert "is refused" in refused.value.code and "verdict rule" in refused.value.code
        with pytest.raises(ValueError, match="is refused"):
            script.main(regime)
    assert list(tmp_path.iterdir()) == []
    assert script.ALLOWED_REGIMES == ("flat", "R-coarse", "R-fine")
    assert [script.regime_from([r]) for r in script.ALLOWED_REGIMES] == ["flat", "R-coarse", "R-fine"]
    for argv in ([], ["flat", "flat"]):
        with pytest.raises(SystemExit, match="^usage: "):
            script.regime_from(argv)


def test_level_rules_script_files_and_output(tmp_path, monkeypatch, capsys):
    # Two seeds, and made-up results in place of the runs.
    script = load_script()
    names = [name for name, _ in A16]
    calls = []

    def made_up(world, regime, model, name, variant, on_step):
        """Four choices per task: coarse, fine, fine, and medium or fine."""
        calls.append((name, variant, world.seed, regime, model))
        for task in range(10):
            for step, level in enumerate(("coarse", "fine", "fine", "medium" if task < 5 else "fine")):
                on_step(task, 0, step, StepRecord(level, 0, 1, (), ()))
        base = names.index(name) / 10 + VARIANTS.index(variant) / 100 + world.seed / 1000
        return tuple(TaskValues(base + (0.3 if t >= 5 else 0.0), 0.1, 1 / 3, 0.0) for t in range(10))

    monkeypatch.setattr(script, "variant_run", made_up)
    monkeypatch.setattr(script, "REPO", tmp_path)
    monkeypatch.setattr(script, "SEEDS", range(2))
    script.main("R-fine")
    assert calls == [(n, v, s, "R-fine", "observation") for n in names for v in VARIANTS for s in (0, 1)]
    results = tmp_path / "results"
    assert sorted(p.name for p in results.iterdir()) == ["level_rules_R-fine.csv", "level_rules_R-fine.md"]

    written = (results / "level_rules_R-fine.csv").read_bytes().decode("ascii")
    assert "\r" not in written and written.endswith("\n")
    header, *lines = written.splitlines()
    assert header == (
        "regime,condition,variant,seed,task,mean_f1,mean_f1z,last_f1,last_f1z,coarse,medium,fine"
    )
    rows = [line.split(",") for line in lines]
    assert [row[:5] for row in rows] == [
        ["R-fine", n, variant_name(v), str(s), str(t)]
        for n in names for v in VARIANTS for s in (0, 1) for t in range(1, 11)
    ]
    assert rows[0][5:] == ["0.0", "0.1", repr(1 / 3), "0.0", "1", "1", "2"]
    assert rows[9][5:] == ["0.3", "0.1", repr(1 / 3), "0.0", "1", "0", "3"]

    text = (results / "level_rules_R-fine.md").read_bytes().decode("ascii")
    assert "\r" not in text
    out = capsys.readouterr().out
    assert out.endswith(text) and len(out.removesuffix(text).splitlines()) == 4 * 6
    table = [[c.strip() for c in l.strip("|").split("|")] for l in text.splitlines() if l.startswith("| ")]
    assert table[0] == ["condition", "variant", *LEVELS, "F1, training", "F1, held-out"]
    assert [row[:2] for row in table[1:]] == [[n, variant_name(v)] for n in names for v in VARIANTS]
    # 80 choices: 20 coarse, 10 medium, 50 fine.
    assert all(row[2:5] == ["0.2500", "0.1250", "0.6250"] for row in table[1:])
    # Seeds 0 and 1 have .21 and .211 on all training tasks, and .3 more on held-out.
    row = table[1 + 2 * 6 + 1]
    assert row[:2] == ["infogain+envemp", "0.5-blind"]
    assert row[5:] == ["0.2105 (0.0002, 0.0005)", "0.5105 (0.0002, 0.0005)"]
