"""Tests for the state and its propagation (SPEC.md A2)."""

import math

import numpy as np
import pytest

from repro_wu.graph import Edge, Graph, make_graph
from repro_wu.state import State, round_clip
from repro_wu.streams import world_streams

TOL = 1e-9


def close(a, b):
    return abs(a - b) <= TOL


def child_pair(edge):
    """Pair index of the child end of an edge (layout 3 * variable + property)."""
    return 3 * edge.child + (0 if edge.child_property == "strong" else 1)


def run_inputs(seed):
    """Graph of the seed, and x0, pairs and values from default_rng(1000 + seed)."""
    graph = make_graph(world_streams(seed).graph)
    rng = np.random.default_rng(1000 + seed)
    x0 = rng.integers(1, 17, size=30)
    pairs = rng.integers(0, 30, size=1000)
    values = rng.integers(1, 17, size=1000)
    return graph, x0, pairs, values


def downstream_from_edges(graph):
    """For each pair, the set of pairs downstream of it, found from graph.edges."""
    children = {p: set() for p in range(30)}
    for edge in graph.edges:
        children[3 * edge.parent].add(child_pair(edge))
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


# round_clip


@pytest.mark.parametrize(
    ("v", "expected"),
    [(2.5, 3), (3.5, 4), (2.4999, 2), (16.5, 16), (16.6, 16), (0.2, 1), (0.5, 1), (-3.7, 1)],
)
def test_round_clip(v, expected):
    assert round_clip(v) == expected
    assert type(round_clip(v)) is int
    assert round_clip(np.float64(v)) == expected
    assert type(round_clip(np.float64(v))) is int


# The hand-made example

V1S, V2S, V3S, V3W, V3N, V4S, V5W = 0, 3, 6, 7, 8, 9, 13
X_COLUMNS = [V1S, V2S, V3S, V3W, V3N, V4S, V5W]
E_COLUMNS = [V2S, V3W, V4S]

EXAMPLE_GRAPH = Graph(
    order=tuple(range(10)),
    edges=(
        Edge(0, 1, "strong", 0.5),  # V1.strong -> V2.strong
        Edge(0, 2, "strong", 0.75),  # V1.strong -> V3.strong
        Edge(1, 2, "weak", -0.8),  # V2.strong -> V3.weak
        Edge(1, 3, "strong", 0.6),  # V2.strong -> V4.strong
        Edge(3, 4, "weak", 0.5),  # V4.strong -> V5.weak
    ),
)

# x after the step: V1.s V2.s V3.s V3.w V3.n V4.s V5.w
# e after the step: V2.s V3.w V4.s
START = ((8, 8, 8, 8, 8, 8, 8), (4.0, 14.4, 3.2))
STEPS = [
    # (set pair, value), x after the step, e after the step
    ((V1S, 13), (13, 11, 12, 6, 8, 10, 9), (4.0, 14.4, 3.2)),
    ((V1S, 16), (16, 12, 14, 5, 8, 10, 9), (4.0, 14.4, 3.2)),
    ((V2S, 2), (16, 2, 14, 13, 8, 4, 6), (-6.0, 14.4, 3.2)),
    ((V1S, 1), (1, 1, 3, 14, 8, 4, 6), (-6.0, 14.4, 3.2)),
    ((V4S, 16), (1, 1, 3, 14, 8, 16, 12), (-6.0, 14.4, 15.4)),
    ((V2S, 16), (1, 16, 3, 2, 8, 16, 12), (15.5, 14.4, 15.4)),
    ((V3N, 3), (1, 16, 3, 2, 3, 16, 12), (15.5, 14.4, 15.4)),
    ((V3W, 9), (1, 16, 3, 9, 3, 16, 12), (15.5, 21.8, 15.4)),
    ((V2S, 4), (1, 4, 3, 16, 3, 16, 12), (3.5, 21.8, 15.4)),
    ((V1S, 16), (16, 12, 14, 12, 3, 16, 12), (3.5, 21.8, 15.4)),
]


def check_row(state, xs, es, label):
    # A pair that is not in the table stays at 8.
    expected_x = np.full(30, 8)
    expected_x[X_COLUMNS] = xs
    np.testing.assert_array_equal(state.x, expected_x, err_msg=label)
    e = state.e
    for p, value in zip(E_COLUMNS, es):
        assert close(e[p], value), (label, p, e[p], value)
    assert close(e[V3S], 2.0), label
    assert close(e[V5W], 4.0), label
    without_parents = [p for p in range(30) if p not in (V2S, V3S, V3W, V4S, V5W)]
    assert np.isnan(e[without_parents]).all(), label


def test_hand_made_example():
    state = State(EXAMPLE_GRAPH, [8] * 30)
    check_row(state, *START, "start")
    for step, ((pair, value), xs, es) in enumerate(STEPS, start=1):
        state.intervene(pair, value)
        check_row(state, xs, es, f"step {step}")
    state.reset()
    check_row(state, *START, "reset")


def test_parents_of_the_example():
    state = State(EXAMPLE_GRAPH, [8] * 30)
    assert state.pairs_with_parents == (V2S, V3S, V3W, V4S, V5W)
    expected = {
        V2S: ((V1S, 0.5),),
        V3S: ((V1S, 0.75),),
        V3W: ((V2S, -0.8),),
        V4S: ((V2S, 0.6),),
        V5W: ((V4S, 0.5),),
    }
    assert len(state.parents) == 30
    for p in range(30):
        assert state.parents[p] == expected.get(p, ()), p


def test_parent_sum_of_the_example():
    state = State(EXAMPLE_GRAPH, [8] * 30)
    x = state.x
    assert state.parent_sum(V1S, x) == 0.0  # no parents
    assert type(state.parent_sum(V1S, x)) is float
    assert state.parent_sum(V3W, x) == -0.8 * 8
    assert type(state.parent_sum(V3W, x)) is float
    assert state.parent_sum(V4S, list(range(30))) == 0.6 * 3  # values as a list
    assert state.parent_sum(V5W, np.full(30, 2.5)) == 0.5 * 2.5  # float values


# Graphs of the seeds


@pytest.mark.parametrize("seed", range(30))
def test_parents_in_graph_order(seed):
    graph = make_graph(world_streams(seed).graph)
    state = State(graph, [8] * 30)
    place = {p: i for i, p in enumerate(graph.pair_order())}
    expected = {p: set() for p in range(30)}
    for edge in graph.edges:
        expected[child_pair(edge)].add((3 * edge.parent, edge.weight))
    for p in range(30):
        parents = state.parents[p]
        assert set(parents) == expected[p], p
        places = [place[q] for q, _ in parents]
        assert places == sorted(places), p
    assert state.pairs_with_parents == tuple(p for p in graph.pair_order() if expected[p])


@pytest.mark.parametrize("seed", range(30))
def test_downstream_in_graph_order(seed):
    graph = make_graph(world_streams(seed).graph)
    state = State(graph, [8] * 30)
    place = {p: i for i, p in enumerate(graph.pair_order())}
    expected = downstream_from_edges(graph)
    for p in range(30):
        below = state.downstream[p]
        assert set(below) == expected[p], p
        assert len(below) == len(set(below)), p
        assert [place[q] for q in below] == sorted(place[q] for q in below), p
        assert p not in below, p


def test_downstream_of_the_hand_made_example():
    state = State(EXAMPLE_GRAPH, [8] * 30)
    # The chain V1.s -> V2.s -> V4.s -> V5.w and the two children of V1.s.
    assert state.downstream[V1S] == (V2S, V3S, V3W, V4S, V5W)
    assert state.downstream[V2S] == (V3W, V4S, V5W)
    assert state.downstream[V4S] == (V5W,)
    # V3.s has no child in this graph, weak and noise pairs never have one
    # (A1.2), and V5.w ends the chain. Pairs 1 and 2 are V1.w and V1.n.
    for p in (V3S, V3W, V3N, V5W, 1, 2):
        assert state.downstream[p] == (), p


def test_parents_follow_graph_order_not_pair_index():
    # Seed 0: V3.strong (pair 6) has the parents V2.strong, V10.strong and
    # V6.strong (pairs 3, 27, 15), which come in this order in its graph order.
    state = State(make_graph(world_streams(0).graph), [8] * 30)
    assert [q for q, _ in state.parents[6]] == [3, 27, 15]


@pytest.mark.parametrize("seed", range(30))
def test_parent_sum_adds_in_graph_order(seed):
    graph, x0, _, _ = run_inputs(seed)
    state = State(graph, x0)
    place = {p: i for i, p in enumerate(graph.pair_order())}
    by_child = {p: [] for p in range(30)}
    for edge in graph.edges:
        by_child[child_pair(edge)].append((place[3 * edge.parent], 3 * edge.parent, edge.weight))
    for values in (x0, x0 / 3):
        for p in range(30):
            s = 0.0
            for _, q, w in sorted(by_child[p]):
                s += w * values[q]
            assert state.parent_sum(p, values) == s, p


@pytest.mark.parametrize("seed", range(30))
def test_start(seed):
    graph, x0, _, _ = run_inputs(seed)
    state = State(graph, x0)
    np.testing.assert_array_equal(state.x, x0)
    sums = {}
    for edge in graph.edges:
        p = child_pair(edge)
        sums[p] = sums.get(p, 0.0) + edge.weight * x0[3 * edge.parent]
    e = state.e
    for p in range(30):
        if p in sums:
            assert close(e[p], x0[p] - sums[p]), p
        else:
            assert math.isnan(e[p]), p


@pytest.mark.parametrize("seed", range(30))
def test_random_runs(seed):
    graph, x0, pairs, values = run_inputs(seed)
    downstream = downstream_from_edges(graph)
    with_parents = sorted({child_pair(edge) for edge in graph.edges})
    state = State(graph, x0)
    for step, (pair, value) in enumerate(zip(pairs, values)):
        before = state.x
        state.intervene(pair, value)
        x, e = state.x, state.e
        assert x[pair] == value, step
        assert x.dtype == np.int64 and x.min() >= 1 and x.max() <= 16, step
        for p in with_parents:
            assert x[p] == round_clip(e[p] + state.parent_sum(p, x)), (step, p)
        changed = set(np.flatnonzero(x != before).tolist())
        assert changed <= {int(pair)} | downstream[int(pair)], step


@pytest.mark.parametrize("seed", range(30))
def test_setting_a_pair_to_its_own_value_changes_no_value(seed):
    graph, x0, pairs, values = run_inputs(seed)
    state = State(graph, x0)
    # At the start, the e terms stay the same as well.
    for p in range(30):
        x, e = state.x, state.e
        state.intervene(p, x[p])
        np.testing.assert_array_equal(state.x, x, err_msg=f"start, pair {p}")
        np.testing.assert_array_equal(state.e, e, err_msg=f"start, pair {p}")
    for pair, value in zip(pairs, values):
        state.intervene(pair, value)
    for p in range(30):
        x = state.x
        state.intervene(p, x[p])
        np.testing.assert_array_equal(state.x, x, err_msg=f"after the run, pair {p}")


@pytest.mark.parametrize("seed", range(30))
def test_reset_and_repeat(seed):
    graph, x0, pairs, values = run_inputs(seed)
    state = State(graph, x0)
    x_start, e_start = state.x, state.e
    for pair, value in zip(pairs, values):
        state.intervene(pair, value)
    x_end, e_end = state.x, state.e
    assert not np.array_equal(x_end, x_start)
    state.reset()
    np.testing.assert_array_equal(state.x, x_start)
    np.testing.assert_array_equal(state.e, e_start)
    for pair, value in zip(pairs, values):
        state.intervene(pair, value)
    np.testing.assert_array_equal(state.x, x_end)
    np.testing.assert_array_equal(state.e, e_end)
    again = State(graph, x0)
    for pair, value in zip(pairs, values):
        again.intervene(pair, value)
    np.testing.assert_array_equal(again.x, x_end)
    np.testing.assert_array_equal(again.e, e_end)


def test_x_and_e_are_copies():
    x0 = np.full(30, 8)
    state = State(EXAMPLE_GRAPH, x0)
    x0[:] = 1  # the array of the caller is not the state
    x = state.x
    x[:] = 2
    e = state.e
    e[:] = 0.0
    assert state.x is not state.x
    np.testing.assert_array_equal(state.x, np.full(30, 8))
    assert close(state.e[V2S], 4.0)
    state.reset()
    np.testing.assert_array_equal(state.x, np.full(30, 8))


# Errors


@pytest.mark.parametrize("bad", [[8] * 29, [8] * 31, np.full(29, 8), np.full((30, 1), 8)])
def test_x0_with_the_wrong_length(bad):
    with pytest.raises(ValueError):
        State(EXAMPLE_GRAPH, bad)


@pytest.mark.parametrize("v", [0, 17])
def test_x0_out_of_range(v):
    with pytest.raises(ValueError):
        State(EXAMPLE_GRAPH, [8] * 29 + [v])
    with pytest.raises(ValueError):
        State(EXAMPLE_GRAPH, np.array([8] * 29 + [v]))


@pytest.mark.parametrize("v", [2.5, True])
def test_x0_with_a_value_that_is_not_a_whole_number(v):
    with pytest.raises(TypeError):
        State(EXAMPLE_GRAPH, [8] * 29 + [v])


def test_x0_arrays_of_floats_or_bools():
    for bad in (np.array([8.0] * 29 + [2.5]), np.full(30, 8.0), np.ones(30, dtype=bool)):
        with pytest.raises(TypeError):
            State(EXAMPLE_GRAPH, bad)


@pytest.mark.parametrize("bad", [-1, 30])
def test_pair_out_of_range(bad):
    state = State(EXAMPLE_GRAPH, [8] * 30)
    with pytest.raises(ValueError):
        state.intervene(bad, 5)
    with pytest.raises(ValueError):
        state.parent_sum(bad, state.x)
    np.testing.assert_array_equal(state.x, np.full(30, 8))


@pytest.mark.parametrize("bad", [0, 17])
def test_value_out_of_range(bad):
    state = State(EXAMPLE_GRAPH, [8] * 30)
    with pytest.raises(ValueError):
        state.intervene(V1S, bad)
    np.testing.assert_array_equal(state.x, np.full(30, 8))


@pytest.mark.parametrize("bad", [2.5, True])
def test_value_or_pair_not_a_whole_number(bad):
    state = State(EXAMPLE_GRAPH, [8] * 30)
    with pytest.raises(TypeError):
        state.intervene(V1S, bad)
    with pytest.raises(TypeError):
        state.intervene(bad, 5)
    np.testing.assert_array_equal(state.x, np.full(30, 8))


def test_graph_with_an_edge_against_its_order():
    order = (1, 0, 2, 3, 4, 5, 6, 7, 8, 9)
    State(Graph(order=order, edges=(Edge(1, 0, "strong", 0.5),)), [8] * 30)  # forward: fine
    backwards = Graph(order=order, edges=(Edge(0, 1, "strong", 0.5),))
    self_loop = Graph(order=tuple(range(10)), edges=(Edge(2, 2, "weak", 0.5),))
    unknown_child = Graph(order=tuple(range(10)), edges=(Edge(0, 10, "strong", 0.5),))
    for graph in (backwards, self_loop, unknown_child):
        with pytest.raises(ValueError):
            State(graph, [8] * 30)


def test_graph_order_must_hold_each_variable_once():
    for order in ((0, 0, 2, 3, 4, 5, 6, 7, 8, 9), tuple(range(9)), tuple(range(11))):
        with pytest.raises(ValueError):
            State(Graph(order=order, edges=()), [8] * 30)
