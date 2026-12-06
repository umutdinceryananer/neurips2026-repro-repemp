"""Tests for the change rates and the check count (SPEC.md A5.5, A5.8, A10.9)."""

import math

import numpy as np
import pytest

import repro_wu.rates as rates_module
from repro_wu.conditions import condition, random_pair
from repro_wu.graph import Edge, Graph
from repro_wu.levels import LEVELS
from repro_wu.rates import (
    CELLS,
    COUNTS,
    Counts,
    EffectCount,
    Groups,
    count_effects,
    effect_count,
    measure_cell,
    pair_groups,
    rate_d,
    rate_f,
)
from repro_wu.readings import NOISE_MODELS
from repro_wu.regimes import noise_sd
from repro_wu.run import run
from repro_wu.state import State
from repro_wu.tasks import visible_pairs
from repro_wu.world import make_world

# The seeds of these tests. Never a measurement world, 1000 to 1039 (A10.9).
SEED_A, SEED_B = 2000, 2001


@pytest.fixture(autouse=True)
def no_measurement_worlds(monkeypatch):
    """Every world that rates.py builds in these tests is checked: none of
    the seeds 1000 to 1039, which only the measuring script uses (A10.9)."""
    real = rates_module.make_world

    def guarded(seed):
        assert not 1000 <= seed <= 1039, f"seed {seed} is a measurement world (A10.9)"
        return real(seed)

    monkeypatch.setattr(rates_module, "make_world", guarded)


# A hand-made graph with a chain and a pair with two parents. A pair is
# 3 * variable + property, with strong 0, weak 1 and noise 2.
#   V1.s -> V2.s -> V4.s -> V5.w      the chain
#   V1.s -> V3.s <- V2.s              V3.s has two parents
V1S, V1W, V1N = 0, 1, 2
V2S, V2W, V2N = 3, 4, 5
V3S, V3W, V3N = 6, 7, 8
V4S, V4W, V4N = 9, 10, 11
V5S, V5W, V5N = 12, 13, 14
HAND_GRAPH = Graph(
    order=tuple(range(10)),
    edges=(
        Edge(0, 1, "strong", 0.5),  # V1.s -> V2.s
        Edge(0, 2, "strong", 0.75),  # V1.s -> V3.s
        Edge(1, 2, "strong", -0.8),  # V2.s -> V3.s
        Edge(1, 3, "strong", 0.6),  # V2.s -> V4.s
        Edge(3, 4, "weak", 0.5),  # V4.s -> V5.w
    ),
)
FIVE = (0, 1, 2, 3, 4)  # the task V1 to V5
NO_V2 = (0, 2, 3, 4)  # the same without V2


def hand_state():
    return State(HAND_GRAPH, [8] * 30)


# A second way to find children and downstream pairs, from graph.edges only.


def edge_children(graph):
    """For each pair, its direct children, found from graph.edges."""
    children = {p: set() for p in range(30)}
    for edge in graph.edges:
        children[3 * edge.parent].add(3 * edge.child + (0 if edge.child_property == "strong" else 1))
    return children


def edge_downstream(graph):
    """For each pair, the pairs downstream of it, by a walk along edge_children."""
    children = edge_children(graph)
    downstream = {}
    for p in range(30):
        seen, stack = set(), list(children[p])
        while stack:
            q = stack.pop()
            if q not in seen:
                seen.add(q)
                stack.extend(children[q])
        downstream[p] = seen
    return downstream


def second_count(world, regime, model, level, episodes, steps):
    """The four numbers of A5.5, counted a second way on one run."""
    children, downstream = edge_children(world.graph), edge_downstream(world.graph)
    totals = [0, 0, 0, 0]

    def on_step(task, episode, step, record):
        visible = visible_pairs(world.tasks[task])
        p = record.pair
        for k, q in enumerate(visible):
            if q // 3 == p // 3:
                continue
            changed = int(record.before[k] != record.after[k])
            if q in children[p]:
                totals[0] += changed
                totals[1] += 1
            elif q not in downstream[p]:
                totals[2] += changed
                totals[3] += 1

    run(world, regime, model, f"fixed-{level}", on_step, episodes=episodes, steps=steps)
    return tuple(totals)


def second_effect_count(world):
    """The check count of A5.8 for one world, counted a second way."""
    downstream = edge_downstream(world.graph)
    effects = candidates = 0
    for task in world.tasks:
        visible = visible_pairs(task)
        for p in visible:
            for q in visible:
                if p // 3 != q // 3:
                    candidates += 1
                    effects += int(q in downstream[p])
    return effects, candidates


# Cells


def test_the_six_cells_and_their_regimes():
    # Written by hand from A5.5.
    assert CELLS == {
        ("coarse", 0.5): "flat",
        ("medium", 0.5): "flat",
        ("fine", 0.5): "flat",
        ("coarse", 2.0): "R-medium",
        ("medium", 2.0): "R-fine",
        ("fine", 3.0): "R-medium",
    }
    # The regime gives the level the noise of the cell (P7).
    for (level, noise), regime in CELLS.items():
        assert noise_sd(regime, level) == noise, (level, noise)


def test_the_fixed_level_conditions_set_uniform_random_pairs():
    # measure_cell runs the condition "fixed-<level>" (A5.5, A12).
    for level in LEVELS:
        c = condition(f"fixed-{level}")
        assert c.level_rule(None, (), None) == level
        assert c.pair_rule is random_pair


# Sorting of q (A5.5)


@pytest.mark.parametrize(
    ("pair", "task", "expected"),
    [
        # V1.s: children V2.s and V3.s, then V4.s and V5.w along the chain.
        (V1S, FIVE, Groups((V2S, V3S), (V4S, V5W), (V2W, V2N, V3W, V3N, V4W, V4N, V5S, V5N))),
        # V2.s: children V3.s and V4.s, then V5.w. Its parent V1.s is not
        # downstream of it.
        (V2S, FIVE, Groups((V3S, V4S), (V5W,), (V1S, V1W, V1N, V3W, V3N, V4W, V4N, V5S, V5N))),
        # V3.s has two parents and no child.
        (V3S, FIVE, Groups((), (), (V1S, V1W, V1N, V2S, V2W, V2N, V4S, V4W, V4N, V5S, V5W, V5N))),
        # V4.s: one child, V5.w, the end of the chain.
        (V4S, FIVE, Groups((V5W,), (), (V1S, V1W, V1N, V2S, V2W, V2N, V3S, V3W, V3N, V5S, V5N))),
        # A weak pair never has a child (A1.2).
        (V2W, FIVE, Groups((), (), (V1S, V1W, V1N, V3S, V3W, V3N, V4S, V4W, V4N, V5S, V5W, V5N))),
        # V2 hidden: V4.s and V5.w are still downstream of V1.s, through V2.s.
        (V1S, NO_V2, Groups((V3S,), (V4S, V5W), (V3W, V3N, V4W, V4N, V5S, V5N))),
        # The set pair need not be visible.
        (V2S, NO_V2, Groups((V3S, V4S), (V5W,), (V1S, V1W, V1N, V3W, V3N, V4W, V4N, V5S, V5N))),
    ],
)
def test_pair_groups_on_the_hand_made_graph(pair, task, expected):
    assert pair_groups(hand_state(), pair, visible_pairs(task)) == expected


@pytest.mark.parametrize("seed", [SEED_A, SEED_B])
def test_pair_groups_against_the_edges(seed):
    world = make_world(seed)
    state = State(world.graph, world.initial_states[0])
    children, downstream = edge_children(world.graph), edge_downstream(world.graph)
    for task in world.tasks:
        visible = visible_pairs(task)
        for p in visible:
            groups = pair_groups(state, p, visible)
            others = [q for q in visible if q // 3 != p // 3]
            assert groups.direct == tuple(q for q in others if q in children[p])
            assert groups.indirect == tuple(
                q for q in others if q in downstream[p] and q not in children[p]
            )
            assert groups.not_downstream == tuple(q for q in others if q not in downstream[p])


def test_pair_groups_checks_its_inputs():
    state, visible = hand_state(), visible_pairs(FIVE)
    for bad in (-1, 30):
        with pytest.raises(ValueError):
            pair_groups(state, bad, visible)
    for bad in (None, 1.0, "0", True):
        with pytest.raises(TypeError):
            pair_groups(state, bad, visible)
    with pytest.raises(ValueError):
        pair_groups(state, V1S, (0, 3, 3))
    with pytest.raises(TypeError):
        pair_groups(HAND_GRAPH, V1S, visible)


# Counting (A5.5)


@pytest.mark.parametrize(
    ("model", "level", "noise", "regime"),
    [
        ("observation", "fine", 0.5, "flat"),
        ("mechanism", "coarse", 2.0, "R-medium"),
        ("observation", "medium", 2.0, "R-fine"),
        ("mechanism", "fine", 3.0, "R-medium"),
    ],
)
def test_measure_cell_against_a_second_count(model, level, noise, regime):
    # The regime is written here by hand, so this also checks that
    # measure_cell runs the cell in the regime of A5.5.
    got = measure_cell(model, level, noise, [SEED_A], episodes=2, steps=25)
    assert isinstance(got, Counts)
    assert all(type(n) is int for n in got)
    assert got == second_count(make_world(SEED_A), regime, model, level, 2, 25)
    assert 0 < got.changes_d <= got.cases_d
    assert 0 < got.changes_f <= got.cases_f


def test_same_seeds_same_counts_and_counts_add_up_over_seeds():
    cell = ("mechanism", "medium", 0.5)
    a = measure_cell(*cell, [SEED_A], episodes=1, steps=20)
    b = measure_cell(*cell, [SEED_B], episodes=1, steps=20)
    both = measure_cell(*cell, [SEED_A, SEED_B], episodes=1, steps=20)
    assert measure_cell(*cell, [SEED_A], episodes=1, steps=20) == a
    assert a != b
    assert both == Counts(*(x + y for x, y in zip(a, b, strict=True)))
    assert measure_cell(*cell, (SEED_B, SEED_A), episodes=1, steps=20) == both
    assert measure_cell(*cell, range(SEED_A, SEED_B + 1), episodes=1, steps=20) == both
    assert measure_cell(*cell, [], episodes=1, steps=20) == Counts(0, 0, 0, 0)


def test_measure_cell_checks_all_inputs_before_the_first_run(monkeypatch):
    def no_run(*args, **kwargs):
        raise AssertionError("a run was started")

    monkeypatch.setattr(rates_module, "run", no_run)
    for bad, error in [
        (("Observation", "coarse", 0.5, [SEED_A]), ValueError),
        (("observation", "rough", 0.5, [SEED_A]), ValueError),
        (("observation", "fine", 2.0, [SEED_A]), ValueError),  # no cell
        (("observation", "medium", 3.0, [SEED_A]), ValueError),  # no cell
        (("observation", "coarse", math.nan, [SEED_A]), ValueError),
        (("observation", "coarse", "0.5", [SEED_A]), TypeError),
        (("observation", "coarse", True, [SEED_A]), TypeError),
        (("observation", "coarse", 0.5, SEED_A), TypeError),
        (("observation", "coarse", 0.5, [SEED_A, -1]), ValueError),
        (("observation", "coarse", 0.5, [SEED_A, 2001.0]), TypeError),
    ]:
        with pytest.raises(error):
            measure_cell(*bad, episodes=1, steps=1)
    good = ("observation", "coarse", 0.5, [SEED_A])
    for episodes, steps, error in [(0, 1, ValueError), (1, 0, ValueError),
                                   (1.0, 1, TypeError), (1, None, TypeError)]:
        with pytest.raises(error):
            measure_cell(*good, episodes=episodes, steps=steps)


def test_measure_cell_takes_numpy_numbers():
    plain = measure_cell("mechanism", "fine", 3.0, [SEED_B], episodes=1, steps=5)
    with_numpy = measure_cell("mechanism", "fine", np.float64(3), [np.int64(SEED_B)],
                              episodes=np.int64(1), steps=np.int64(5))
    assert with_numpy == plain
    assert measure_cell("mechanism", "fine", 3, [SEED_B], episodes=1, steps=5) == plain


# The check count of A5.8


def test_count_effects_on_the_hand_made_graph():
    state = hand_state()
    # V1 to V5: 15 visible pairs and 15 * 12 = 180 candidates. Effects:
    # V1.s reaches V2.s, V3.s, V4.s and V5.w, V2.s reaches V3.s, V4.s and
    # V5.w, and V4.s reaches V5.w. 4 + 3 + 1 = 8.
    assert count_effects(state, [FIVE]) == EffectCount(8, 180)
    # V2 hidden: 12 visible pairs and 12 * 9 = 108 candidates. Effects:
    # V1.s reaches V3.s, V4.s and V5.w, and V4.s reaches V5.w. 3 + 1 = 4.
    assert count_effects(state, [NO_V2]) == EffectCount(4, 108)
    # A candidate that two tasks show counts twice (A5.8).
    assert count_effects(state, [FIVE, NO_V2]) == EffectCount(12, 288)
    # Variables without edges: candidates, but no effect.
    assert count_effects(state, [(5, 6, 7, 8)]) == EffectCount(0, 108)
    assert count_effects(state, []) == EffectCount(0, 0)


def test_effect_count_over_seeds():
    a = effect_count([SEED_A])
    b = effect_count([SEED_B])
    for seed, got in ((SEED_A, a), (SEED_B, b)):
        assert tuple(got) == second_effect_count(make_world(seed)), seed
        assert all(type(n) is int for n in got)
        assert 0 < got.effects < got.candidates
    assert effect_count([SEED_A, SEED_B]) == EffectCount(
        a.effects + b.effects, a.candidates + b.candidates
    )
    assert effect_count([SEED_A]) == a
    for bad, error in [(SEED_A, TypeError), ([-1], ValueError), ([2000.0], TypeError)]:
        with pytest.raises(error):
            effect_count(bad)


def test_count_effects_checks_its_inputs():
    with pytest.raises(TypeError):
        count_effects(HAND_GRAPH, [FIVE])
    with pytest.raises(ValueError):
        count_effects(hand_state(), [(0, 0, 1)])


def test_no_test_uses_a_measurement_world():
    # The guard of this module stops measure_cell and effect_count before
    # any world of the seeds 1000 to 1039 is built (A10.9).
    with pytest.raises(AssertionError, match="measurement world"):
        effect_count([1000])
    with pytest.raises(AssertionError, match="measurement world"):
        measure_cell("observation", "coarse", 0.5, [1039], episodes=1, steps=1)


# COUNTS and the rates


def test_counts_hold_the_twelve_cells():
    assert set(COUNTS) == {
        (model, level, noise) for model in NOISE_MODELS for (level, noise) in CELLS
    }
    for cell, counts in COUNTS.items():
        assert len(counts) == 4, cell
        assert all(type(n) is int for n in counts), cell
        changes_d, cases_d, changes_f, cases_f = counts
        assert 0 < changes_d <= cases_d, cell
        assert 0 < changes_f <= cases_f, cell
        # Start belief .5 needs log(d / f) > 0 (A5.8).
        assert changes_d / cases_d > changes_f / cases_f, cell


def test_rates_from_counts():
    assert len(COUNTS) == 12
    for (model, level, noise), (changes_d, cases_d, changes_f, cases_f) in COUNTS.items():
        assert rate_d(model, level, noise) == changes_d / cases_d
        assert rate_f(model, level, noise) == changes_f / cases_f


def test_rates_on_made_up_counts(monkeypatch):
    monkeypatch.setattr(rates_module, "COUNTS", {("mechanism", "medium", 2.0): (1, 4, 3, 8)})
    assert rate_d("mechanism", "medium", 2.0) == 0.25
    assert rate_f("mechanism", "medium", 2.0) == 0.375
    assert rate_d("mechanism", "medium", 2) == 0.25
    assert rate_f("mechanism", "medium", np.float64(2.0)) == 0.375
    # A cell that COUNTS does not hold.
    for rate in (rate_d, rate_f):
        with pytest.raises(ValueError, match="no counts"):
            rate("observation", "medium", 2.0)


@pytest.mark.parametrize("rate", [rate_d, rate_f])
def test_rates_refuse_unknown_names_and_cells(rate):
    for model, level, noise in [
        ("Mechanism", "coarse", 0.5),
        ("both", "coarse", 0.5),
        (None, "coarse", 0.5),
        ("mechanism", "Coarse", 0.5),
        ("mechanism", "rough", 0.5),
        ("mechanism", "coarse", 3.0),
        ("mechanism", "medium", 3.0),
        ("mechanism", "fine", 2.0),
        ("mechanism", "fine", 1.0),
        ("mechanism", "fine", math.nan),
    ]:
        with pytest.raises(ValueError):
            rate(model, level, noise)
    for noise in ("0.5", None, True, [0.5]):
        with pytest.raises(TypeError):
            rate("mechanism", "coarse", noise)
