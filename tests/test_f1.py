"""Tests for F1, the tracked runs and scripts/fixed_levels.py (SPEC.md A8, A5.9)."""

import functools
import importlib.util
import math
from pathlib import Path

import numpy as np
import pytest

import repro_wu.conditions as conditions_module
from repro_wu.beliefs import START_BELIEFS, VARIANTS, Tracker, Variant, variant_name
from repro_wu.conditions import CONDITIONS, Condition
from repro_wu.f1 import (
    TableValue,
    TaskValues,
    f1_values,
    table_values,
    tracked_run,
    true_edges,
    variant_run,
)
from repro_wu.graph import Edge, Graph
from repro_wu.levels import LEVELS
from repro_wu.run import run
from repro_wu.state import State
from repro_wu.step import uniform_pair
from repro_wu.tasks import visible_pairs
from repro_wu.world import make_world

REPO = Path(__file__).resolve().parent.parent

# The mean of F1 over the steps of each of the ten tasks, for seed 0, flat,
# "observation", fixed-medium, the full budget and the variant "0.5-aware".
# Made with this package itself. Rounded to six digits they are the reference
# line of exploration 9 (logs/2026-12-05_tracker_tries_outside_repo.md),
# which comes from a prototype outside this repo.
PINNED_MEAN_F1 = (
    0.4117899779390688,
    0.38577667914283914,
    0.755561556891205,
    0.653116568448258,
    0.7953740198913521,
    0.9685714285714289,
    1.0,
    1.0,
    1.0,
    1.0,
)
EXPLORATION_9 = "0.411790 0.385777 0.755562 0.653117 0.795374 0.968571 1.000000 1.000000 1.000000 1.000000"

# Short runs in the flat regime: seed, noise model and condition.
EPISODES, STEPS = 2, 15
SHORT_RUNS = [
    (0, "observation", "fixed-medium"),
    (1, "observation", "fixed-coarse"),
    (2, "mechanism", "fixed-fine"),
]


@functools.cache
def short_run(seed, model, name):
    return tracked_run(make_world(seed), "flat", model, name, EPISODES, STEPS)


# f1_values (A8.5)


def edges(*places):
    """A 4 x 4 boolean array that is True at the given places."""
    out = np.zeros((4, 4), dtype=bool)
    for place in places:
        out[place] = True
    return out


@pytest.mark.parametrize(
    ("true", "learned", "expected"),
    [
        pytest.param(edges(), edges(), (1.0, 0.0), id="both empty"),
        pytest.param(edges((0, 1)), edges(), (0.0, 0.0), id="nothing learned"),
        pytest.param(edges(), edges((0, 1), (2, 3)), (0.0, 0.0), id="no true edge"),
        # (1, 0) is not (0, 1): the direction counts.
        pytest.param(edges((0, 1), (0, 2)), edges((1, 0), (2, 3)), (0.0, 0.0), id="no overlap"),
        # 2 * 1 / (3 + 2)
        pytest.param(
            edges((0, 1), (0, 2), (2, 3)), edges((0, 1), (1, 3)), (0.4, 0.4), id="1 of 3 and 2"
        ),
        # 2 * 2 / (3 + 4)
        pytest.param(
            edges((0, 1), (0, 2), (2, 3)),
            edges((0, 1), (0, 2), (1, 0), (3, 0)),
            (4 / 7, 4 / 7),
            id="2 of 3 and 4",
        ),
        pytest.param(edges((0, 1), (2, 3)), edges((0, 1), (2, 3)), (1.0, 1.0), id="perfect"),
    ],
)
def test_f1_values(true, learned, expected):
    got = f1_values(true, learned)
    assert got == expected
    assert type(got) is tuple and [type(x) for x in got] == [float, float]


def test_f1_values_refuses_shapes_that_differ():
    # Some of these would broadcast.
    for shape in [(3, 3), (4, 5), (1, 4), (4,), (16,), (1, 4, 4), (0, 0), ()]:
        other = np.zeros(shape, dtype=bool)
        with pytest.raises(ValueError, match="same shape"):
            f1_values(edges(), other)
        with pytest.raises(ValueError, match="same shape"):
            f1_values(other, edges())


def test_f1_values_refuses_what_is_not_a_boolean_array():
    for bad in (edges().astype(int), edges().astype(float), edges().tolist(), None):
        with pytest.raises(TypeError, match="^learned must be a boolean array"):
            f1_values(edges(), bad)
        with pytest.raises(TypeError, match="^true must be a boolean array"):
            f1_values(bad, edges())


# true_edges (A8.2)

# A hand-made graph. A pair is 3 * variable + property, strong 0, weak 1 and
# noise 2.
#   V1.s (0) -> V2.s (3) -> V4.s (9) -> V5.w (13)
#   V1.s (0) -> V3.s (6) <- V2.s (3)
HAND_GRAPH = Graph(
    order=tuple(range(10)),
    edges=(
        Edge(0, 1, "strong", 0.5),
        Edge(0, 2, "strong", 0.75),
        Edge(1, 2, "strong", -0.8),
        Edge(1, 3, "strong", 0.6),
        Edge(3, 4, "weak", 0.5),
    ),
)


@pytest.mark.parametrize(
    ("visible", "expected"),
    [
        (visible_pairs((0, 1, 2, 3, 4)), {(0, 3), (0, 6), (3, 6), (3, 9), (9, 13)}),
        # V2 hidden: V1.s still changes V4.s, but that is not a true edge.
        (visible_pairs((0, 2, 3, 4)), {(0, 6), (9, 13)}),
        (visible_pairs((5, 6, 7, 8)), set()),
        # Another order of visible.
        ((13, 9, 6, 3, 0), {(0, 3), (0, 6), (3, 6), (3, 9), (9, 13)}),
        ((), set()),
    ],
)
def test_true_edges_of_a_hand_made_graph(visible, expected):
    got = true_edges(State(HAND_GRAPH, [8] * 30), visible)
    assert got.shape == (len(visible), len(visible)) and got.dtype == bool
    # Entry [i, j] is the edge from visible[i] to visible[j].
    for i, p in enumerate(visible):
        for j, q in enumerate(visible):
            assert got[i, j] == ((p, q) in expected), (p, q)


def test_true_edges_checks_its_inputs():
    with pytest.raises(TypeError):
        true_edges(HAND_GRAPH, (0, 3))
    with pytest.raises(ValueError):
        true_edges(State(HAND_GRAPH, [8] * 30), (0, 3, 3))


def test_true_edges_against_a_walk_over_the_edges():
    total = without = 0
    for seed in range(30):
        world = make_world(seed)
        for task, x0 in zip(world.tasks, world.initial_states, strict=True):
            visible = visible_pairs(task)
            expected = np.zeros((len(visible), len(visible)), dtype=bool)
            for edge in world.graph.edges:
                if edge.parent in task and edge.child in task:
                    child = 3 * edge.child + {"strong": 0, "weak": 1}[edge.child_property]
                    expected[visible.index(3 * edge.parent), visible.index(child)] = True
            got = true_edges(State(world.graph, x0), visible)
            assert np.array_equal(got, expected), (seed, task)
            total += int(got.sum())
            without += not got.any()
    # Two counts of the prototype: 1032 true edges in the 300 tasks
    # (exploration 9) and 19 tasks without one (explorations 1 and 2).
    assert (total, without) == (1032, 19)


# tracked_run (A5.9, A8.6, A8.7)


def second_computation(seed, model, name, episodes, steps):
    """The numbers of tracked_run, computed here a second way.

    The records come from on_step. Each variant then goes through them alone,
    and F1 comes from sets of pairs and not from f1_values.
    """
    world = make_world(seed)
    records = [[] for _ in range(10)]
    run(world, "flat", model, name, lambda task, episode, step, record: records[task].append(record),
        episodes, steps)
    result = [[] for _ in range(10)]
    for variant in VARIANTS:
        tracker = Tracker(variant, "flat", model)
        for task in range(10):
            visible = visible_pairs(world.tasks[task])
            matrix = true_edges(State(world.graph, world.initial_states[task]), visible)
            true = {(visible[i], visible[j]) for i, j in zip(*np.nonzero(matrix))}
            f1_steps, f1z_steps = [], []
            for record in records[task]:
                tracker.update(record, visible)
                odds = tracker.log_odds.tolist()
                learned = {(p, q) for p in visible for q in visible if odds[p][q] > 0}
                if true or learned:
                    f1 = f1z = 2 * len(true & learned) / (len(true) + len(learned))
                else:
                    f1, f1z = 1.0, 0.0
                f1_steps.append(f1)
                f1z_steps.append(f1z)
            means = []
            for values in (f1_steps, f1z_steps):
                assert len(values) == episodes * steps
                # A plain sum in step order. Python's sum() would correct the rounding.
                total = 0.0
                for value in values:
                    total = total + value
                means.append(total / len(values))
            result[task].append((*means, f1_steps[-1], f1z_steps[-1]))
    return result


@pytest.mark.parametrize(("seed", "model", "name"), SHORT_RUNS)
def test_tracked_run_shape_and_a_second_call(seed, model, name):
    result = short_run(seed, model, name)
    assert type(result) is tuple and len(result) == 10
    for task in result:
        assert type(task) is tuple and len(task) == len(VARIANTS) == 6
        for values in task:
            assert type(values) is TaskValues and len(values) == 4
            assert all(type(x) is float and 0 <= x <= 1 for x in values)
            assert values.mean_f1z <= values.mean_f1 and values.last_f1z <= values.last_f1
    assert tracked_run(make_world(seed), "flat", model, name, EPISODES, STEPS) == result


@pytest.mark.parametrize(("seed", "model", "name"), SHORT_RUNS)
def test_tracked_run_against_a_second_computation(seed, model, name):
    got = [[tuple(values) for values in task] for task in short_run(seed, model, name)]
    # Equal in every digit.
    assert got == second_computation(seed, model, name, EPISODES, STEPS)


@pytest.mark.parametrize(("seed", "model", "name"), SHORT_RUNS)
def test_tracked_run_in_flat_both_versions_agree(seed, model, name):
    for task in short_run(seed, model, name):
        for b in START_BELIEFS:
            aware = VARIANTS.index(Variant(b, "noise-aware"))
            blind = VARIANTS.index(Variant(b, "noise-blind"))
            assert task[aware] == task[blind], b


def test_tracked_run_pinned_task_values():
    assert variant_name(VARIANTS[0]) == "0.5-aware"
    result = tracked_run(make_world(0), "flat", "observation", "fixed-medium")
    assert tuple(task[0].mean_f1 for task in result) == PINNED_MEAN_F1
    assert " ".join(f"{x:.6f}" for x in PINNED_MEAN_F1) == EXPLORATION_9


def test_a_condition_that_reads_the_beliefs_is_refused(monkeypatch):
    def rule(*args):
        raise AssertionError("a rule was called")

    reader = Condition(7, "reader", rule, rule)  # no mark, so reads_beliefs is True
    other = Condition(8, "other", rule, rule, reads_beliefs=False)
    monkeypatch.setattr(conditions_module, "CONDITIONS", (*CONDITIONS, reader, other))
    with pytest.raises(ValueError, match="'reader' read the beliefs"):
        tracked_run(make_world(0), "flat", "observation", "reader", 1, 1)
    # The same rules with the mark False get as far as the first step.
    with pytest.raises(AssertionError, match="a rule was called"):
        tracked_run(make_world(0), "flat", "observation", "other", 1, 1)


def test_tracked_run_checks_its_inputs_before_the_first_step(monkeypatch):
    def rule(*args):
        raise AssertionError("a rule was called")

    monkeypatch.setattr(
        conditions_module, "CONDITIONS", (Condition(0, "c", rule, rule, reads_beliefs=False),)
    )
    good = dict(world=make_world(0), regime="flat", model="observation", condition_name="c",
                episodes=1, steps=1)
    for bad, error in [
        (dict(world=None), TypeError),
        (dict(world=make_world(0).graph), TypeError),
        (dict(regime="Flat"), ValueError),
        (dict(model="both"), ValueError),
        (dict(condition_name="fixed"), ValueError),
        (dict(episodes=0), ValueError),
        (dict(steps=1.0), TypeError),
    ]:
        with pytest.raises(error):
            tracked_run(**{**good, **bad})


# variant_run (A5.9)


@pytest.mark.parametrize(
    ("regime", "model", "name", "different"),
    [
        # In flat the two versions of a start belief give the same numbers.
        ("flat", "observation", "fixed-fine", 3),
        ("R-coarse", "observation", "fixed-medium", 6),
        ("R-fine", "mechanism", "fixed-coarse", 6),
    ],
)
def test_variant_run_gives_the_values_of_tracked_run(regime, model, name, different):
    world = make_world(1)
    shared = tracked_run(world, regime, model, name, 2, 50)
    of_variant = [tuple(task[k] for task in shared) for k in range(6)]
    # The numbers tell the variants apart.
    assert len(set(of_variant)) == different
    for variant, expected in zip(VARIANTS, of_variant, strict=True):
        got = variant_run(world, regime, model, name, variant, 2, 50)
        assert type(got) is tuple and len(got) == 10
        assert all(type(values) is TaskValues for values in got)
        assert got == expected, variant


def test_variant_run_takes_a_condition_that_reads_the_beliefs(monkeypatch):
    seen = []

    def level_rule(rng, visible, beliefs):
        seen.append(beliefs)
        return "fine" if beliefs.learned(visible).any() else "coarse"

    def pair_rule(rng, visible, level, beliefs):
        seen.append(beliefs)
        return uniform_pair(rng, visible)

    reader = Condition(7, "reader", level_rule, pair_rule, reads_beliefs=True)
    monkeypatch.setattr(conditions_module, "CONDITIONS", (*CONDITIONS, reader))
    world = make_world(0)
    visible = visible_pairs(world.tasks[9])
    true = true_edges(State(world.graph, world.initial_states[9]), visible)
    trackers = []
    for variant in (VARIANTS[0], VARIANTS[5]):
        seen.clear()
        got = variant_run(world, "flat", "observation", "reader", variant, 2, 10)
        # Both rules get the one tracker of the run at every step.
        assert len(seen) == 2 * 10 * 2 * 10 and all(t is seen[0] for t in seen)
        assert seen[0].variant == variant
        # The last value comes from this tracker, after its last update.
        assert (got[9].last_f1, got[9].last_f1z) == f1_values(true, seen[0].learned(visible))
        trackers.append(seen[0])
    assert trackers[0] is not trackers[1]


def test_variant_run_calls_on_step_after_every_step():
    args = (make_world(2), "flat", "observation", "fixed-medium")
    expected, calls = [], []
    run(*args, lambda *call: expected.append(call), 2, 10)
    values = variant_run(*args, VARIANTS[0], 2, 10, lambda *call: calls.append(call))
    assert calls == expected and len(calls) == 10 * 2 * 10
    # It changes no number.
    assert values == variant_run(*args, VARIANTS[0], 2, 10)


def test_variant_run_checks_its_inputs_before_the_first_step(monkeypatch):
    def rule(*args):
        raise AssertionError("a rule was called")

    monkeypatch.setattr(conditions_module, "CONDITIONS", (Condition(0, "c", rule, rule),))
    good = dict(world=make_world(0), regime="flat", model="observation", condition_name="c",
                variant=VARIANTS[0], episodes=1, steps=1)
    for bad, error in [
        (dict(world=None), TypeError),
        (dict(regime="Flat"), ValueError),
        (dict(model="both"), ValueError),
        (dict(condition_name="fixed"), ValueError),
        (dict(variant="0.5-aware"), ValueError),
        (dict(variant=(0.25, "noise-aware")), ValueError),
        (dict(on_step="print"), TypeError),
        (dict(episodes=0), ValueError),
        (dict(steps=1.0), TypeError),
    ]:
        with pytest.raises(error):
            variant_run(**{**good, **bad})


# table_values (A8.8, A8.9)


def test_table_values_of_hand_made_lists():
    # Deviations -.3, -.1, .1 and .3 from the mean .5: squares 0.2, divided by
    # 3, root, divided by 2. Seed means .3 and .7: squares 0.08, root, divided
    # by the root of 2.
    values = [(0, 0.2), (0, 0.4), (1, 0.6), (1, 0.8)]
    got = table_values(values)
    assert type(got) is TableValue and all(type(x) is float for x in got)
    assert got == pytest.approx((0.5, math.sqrt(0.2 / 3) / 2, 0.2), rel=1e-12)
    # The order of the list does not matter.
    assert table_values([values[k] for k in (2, 0, 3, 1)]) == got
    # The same four values, paired another way: both seed means are .5.
    crossed = table_values([(0, 0.2), (0, 0.8), (1, 0.4), (1, 0.6)])
    assert crossed[:2] == got[:2]
    assert crossed.seed_sem == pytest.approx(0, abs=1e-12)
    # One value per seed: both standard errors are the same.
    assert table_values([(3, 0.0), (5, 1.0), (9, 0.5)]) == pytest.approx(
        (0.5, 0.5 / math.sqrt(3), 0.5 / math.sqrt(3)), rel=1e-12
    )
    assert table_values([(0, 1.0), (1, 1.0)]) == (1.0, 0.0, 0.0)


def test_table_values_refuses_groups_without_a_standard_error():
    for bad in ([], [(0, 0.5)], [(0, 0.5), (0, 0.6)]):
        with pytest.raises(ValueError, match="at least two seeds"):
            table_values(bad)
    with pytest.raises(ValueError, match="same number of task values"):
        table_values([(0, 0.5), (0, 0.6), (1, 0.7)])
    with pytest.raises(TypeError):
        table_values([(0.0, 0.5), (1.0, 0.6)])


# scripts/fixed_levels.py


def load_script():
    path = REPO / "scripts" / "fixed_levels.py"
    spec = importlib.util.spec_from_file_location("fixed_levels", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_fixed_levels_script_takes_one_known_regime():
    script = load_script()
    for regime in ("flat", "R-coarse", "R-medium", "R-fine"):
        assert script.regime_from([regime]) == regime
    for argv in ([], ["flat", "flat"], ["Flat"], ["R-none"], ["medium"], [""]):
        with pytest.raises(SystemExit, match="^usage: .* one of flat, R-coarse, R-medium, R-fine$"):
            script.regime_from(argv)


@pytest.mark.parametrize("regime", ["R-coarse", "R-medium", "R-fine"])
def test_fixed_levels_script_runs_the_regime_it_is_given(tmp_path, monkeypatch, regime):
    # No run is made here: a made-up result stands in for tracked_run.
    script = load_script()
    calls = []

    def made_up(world, *args):
        calls.append((world.seed, *args))
        return ((TaskValues(0.5, 0.25, 1.0, 0.0),) * 6,) * 10

    monkeypatch.setattr(script, "tracked_run", made_up)
    monkeypatch.setattr(script, "REPO", tmp_path)
    monkeypatch.setattr(script, "SEEDS", range(2))
    script.main(regime)
    assert calls == [(s, regime, "observation", f"fixed-{v}") for v in LEVELS for s in range(2)]
    csv_file = tmp_path / "results" / f"fixed_levels_{regime}.csv"
    assert csv_file.read_text().splitlines()[1] == f"{regime},coarse,0,1,0.5-aware,0.5,0.25,1.0,0.0"
    md_file = tmp_path / "results" / f"fixed_levels_{regime}.md"
    assert md_file.read_text().splitlines()[0] == f"# Fixed levels in the {regime} regime"


def test_fixed_levels_script_files_and_output(tmp_path, monkeypatch, capsys):
    # The whole script on two seeds with a short budget, into tmp_path.
    script = load_script()
    calls = []

    def short(world, regime, model, name):
        calls.append((world.seed, regime, model, name))
        return tracked_run(world, regime, model, name, 1, 10)

    monkeypatch.setattr(script, "tracked_run", short)
    monkeypatch.setattr(script, "REPO", tmp_path)
    monkeypatch.setattr(script, "SEEDS", range(2))
    values = script.main("flat")
    assert calls == [(s, "flat", "observation", f"fixed-{v}") for v in LEVELS for s in range(2)]
    results = tmp_path / "results"
    assert sorted(p.name for p in results.iterdir()) == ["fixed_levels_flat.csv", "fixed_levels_flat.md"]

    # The .csv file: every number comes back exactly.
    written = (results / "fixed_levels_flat.csv").read_bytes().decode("ascii")
    assert "\r" not in written and written.endswith("\n")
    header, *lines = written.splitlines()
    assert header == "regime,level,seed,task,variant,mean_f1,mean_f1z,last_f1,last_f1z"
    rows = [line.split(",") for line in lines]
    assert [row[:5] for row in rows] == [
        ["flat", level, str(seed), str(task), variant_name(variant)]
        for level in LEVELS for seed in range(2) for task in range(1, 11) for variant in VARIANTS
    ]
    numbers = {tuple(row[1:5]): tuple(map(float, row[5:])) for row in rows}
    for row in rows:
        k = [variant_name(v) for v in VARIANTS].index(row[4])
        assert numbers[tuple(row[1:5])] == values[(row[1], int(row[2]))][int(row[3]) - 1][k]
        assert all(repr(float(x)) == x for x in row[5:])

    # The .md file: the same text is printed, after one line per level.
    text = (results / "fixed_levels_flat.md").read_bytes().decode("ascii")
    assert "\r" not in text
    out = capsys.readouterr().out
    assert out.endswith(text)
    assert [line.split(":")[0] for line in out.removesuffix(text).splitlines()] == [
        "fixed-coarse", "fixed-medium", "fixed-fine",
    ]
    # Every cell, computed again from the .csv file with numpy.
    blocks = text.split("\n## ")[1:]
    assert [block.splitlines()[0] for block in blocks] == [
        "F1, mean over the steps of a task",
        "F1z, mean over the steps of a task",
        "F1 after the last step of a task",
        "F1z after the last step of a task",
    ]
    for field, block in enumerate(blocks):
        table = [[c.strip() for c in line.strip("|").split("|")] for line in block.splitlines()[2:]]
        assert table[0] == ["variant", "level", "training", "held-out", "all ten"]
        assert [row[:2] for row in table[2:]] == [
            [variant_name(variant), level] for variant in VARIANTS for level in LEVELS
        ]
        for variant, level, *cells in table[2:]:
            for shown, tasks in zip(cells, (range(1, 6), range(6, 11), range(1, 11)), strict=True):
                x = np.array([[numbers[(level, str(seed), str(task), variant)][field]
                               for task in tasks] for seed in range(2)])
                sem = x.std(ddof=1) / math.sqrt(x.size)
                seed_sem = x.mean(axis=1).std(ddof=1) / math.sqrt(2)
                again = (x.mean(), sem, seed_sem)
                parts = [float(part) for part in shown.replace("(", "").replace(")", "")
                         .replace(",", "").split()]
                assert parts == pytest.approx(again, abs=0.5001e-4), (variant, level, tasks)
