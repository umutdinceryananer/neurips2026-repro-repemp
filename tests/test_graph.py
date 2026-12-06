"""Tests for the graph generator (SPEC.md A1)."""

import dataclasses

import numpy as np
import pytest

from repro_wu import graph
from repro_wu.graph import make_graph, pair_index, pair_name
from repro_wu.streams import world_streams

# Graph of seed 0. Computed once from the recipe of A1 and A10.3 with numpy
# 2.5.5, without this package. Weights are written with full precision (repr
# gives back exactly the same float). An edge is (parent, child,
# child_property, weight).
SEED_0_ORDER = (1, 7, 9, 0, 6, 4, 5, 8, 2, 3)
SEED_0_EDGES = (
    (1, 9, "strong", 0.5542598449410631),
    (1, 6, "weak", 0.7522800506300825),
    (1, 2, "strong", 0.5669358594787345),
    (7, 0, "weak", 0.6746211859511619),
    (9, 0, "weak", -0.5503673935962712),
    (9, 2, "strong", 0.7989104408279499),
    (0, 6, "weak", 0.7604328079862839),
    (6, 5, "strong", 0.7799878952606552),
    (6, 8, "weak", 0.7112184538392404),
    (5, 2, "strong", -0.8008128853982828),
    (8, 2, "weak", 0.6682970850292899),
)


def make(seed):
    return make_graph(world_streams(seed).graph)


def as_tuples(g):
    return [(e.parent, e.child, e.child_property, e.weight) for e in g.edges]


@pytest.fixture(scope="module")
def graphs():
    """Graphs of the seeds 0 to 199. The list index is the seed."""
    return [make(seed) for seed in range(200)]


@pytest.fixture(scope="module")
def pooled_graphs():
    """Graphs of the seeds 2000 to 3999, for the tests that pool them.

    The pool leaves out the seeds 1000 to 1039. Their worlds are the
    measurement worlds, which only the measuring script uses (A10.9).
    """
    return [make(seed) for seed in range(2000, 4000)]


def test_constants():
    assert graph.N_VARIABLES == 10
    assert graph.EDGE_PROB == 0.25
    assert graph.PROPERTIES == ("strong", "weak", "noise")
    assert graph.N_PAIRS == 30
    assert graph.P_STRONG_CHILD == 2 / 3
    assert graph.SIZE_MIN == 0.50
    assert graph.SIZE_MAX == 0.85
    assert graph.P_NEGATIVE == 1 / 9


def test_possible_edges():
    edges = graph.POSSIBLE_EDGES
    assert len(edges) == 45
    assert len(set(edges)) == 45
    assert all(0 <= a < b <= 9 for a, b in edges)
    assert list(edges) == sorted(edges)


def test_pair_index_layout():
    assert pair_index(0, "strong") == 0
    assert pair_index(0, "noise") == 2
    assert pair_index(2, "strong") == 6
    assert pair_index(2, "weak") == 7
    assert pair_index(9, "noise") == 29
    indices = [pair_index(v, p) for v in range(10) for p in ("strong", "weak", "noise")]
    assert indices == list(range(30))


def test_pair_name():
    assert pair_name(0) == "V1.strong"
    assert pair_name(6) == "V3.strong"
    assert pair_name(7) == "V3.weak"
    assert pair_name(29) == "V10.noise"
    for v in range(10):
        for p in ("strong", "weak", "noise"):
            assert pair_name(pair_index(v, p)) == f"V{v + 1}.{p}"


def test_pair_index_and_name_take_numpy_integers():
    assert type(pair_index(np.int64(2), "weak")) is int
    assert pair_index(np.int64(2), "weak") == 7
    assert pair_name(np.int64(7)) == "V3.weak"


def test_pair_index_errors():
    for bad in (-1, 10):
        with pytest.raises(ValueError):
            pair_index(bad, "strong")
    for bad in (None, True, 2.0, "2"):
        with pytest.raises(TypeError):
            pair_index(bad, "strong")
    for bad in ("medium", "Strong", 0):
        with pytest.raises(ValueError):
            pair_index(2, bad)


def test_pair_name_errors():
    for bad in (-1, 30):
        with pytest.raises(ValueError):
            pair_name(bad)
    for bad in (None, True, 6.0, "6"):
        with pytest.raises(TypeError):
            pair_name(bad)


def test_same_seed_same_graph(graphs):
    for seed in range(30):
        assert make(seed) == graphs[seed], seed


def test_graphs_of_seeds_0_to_29_are_not_all_the_same(graphs):
    assert len(set(graphs[:30])) > 1


def test_structure_seeds_0_to_199(graphs):
    for seed, g in enumerate(graphs[:200]):
        assert isinstance(g.order, tuple) and isinstance(g.edges, tuple), seed
        assert all(type(v) is int for v in g.order), seed
        assert sorted(g.order) == list(range(10)), seed
        place = {v: k for k, v in enumerate(g.order)}
        for e in g.edges:
            assert type(e.parent) is int and type(e.child) is int, seed
            assert type(e.weight) is float, seed
            assert e.parent != e.child, seed
            assert place[e.parent] < place[e.child], seed
            assert e.child_property in ("strong", "weak"), seed
            assert 0.50 <= abs(e.weight) <= 0.85, seed
        joined = {frozenset((e.parent, e.child)) for e in g.edges}
        assert len(joined) == len(g.edges), seed
        places = [(place[e.parent], place[e.child]) for e in g.edges]
        assert places == sorted(places), seed


def test_pair_order_seeds_0_to_199(graphs):
    for seed, g in enumerate(graphs[:200]):
        order = g.pair_order()
        assert isinstance(order, tuple), seed
        assert sorted(order) == list(range(30)), seed
        # Block k holds the three pairs of the variable at place k, in the
        # order strong, weak, noise.
        for k, v in enumerate(g.order):
            assert order[3 * k : 3 * k + 3] == (3 * v, 3 * v + 1, 3 * v + 2), seed
        place = {p: i for i, p in enumerate(order)}
        for e in g.edges:
            parent_pair = 3 * e.parent
            child_pair = 3 * e.child + (0 if e.child_property == "strong" else 1)
            assert place[parent_pair] < place[child_pair], seed


def test_weight_matrix_seeds_0_to_199(graphs):
    for seed, g in enumerate(graphs[:200]):
        w = g.weight_matrix()
        assert w.shape == (30, 30) and w.dtype == np.float64, seed
        expected = {}
        for e in g.edges:
            child_pair = 3 * e.child + (0 if e.child_property == "strong" else 1)
            expected[(child_pair, 3 * e.parent)] = e.weight
        nonzero = {(int(r), int(c)) for r, c in zip(*np.nonzero(w))}
        assert nonzero == set(expected), seed
        for (r, c), weight in expected.items():
            assert w[r, c] == weight, seed
        assert not w[2::3, :].any(), seed  # rows of noise pairs
        assert not w[:, 1::3].any(), seed  # columns of weak pairs
        assert not w[:, 2::3].any(), seed  # columns of noise pairs


def test_weight_matrix_is_a_new_array_each_call():
    g = make(0)
    w = g.weight_matrix()
    w[:] = 9.0
    assert not (g.weight_matrix() == 9.0).any()


def test_draw_layout_seeds_0_to_29():
    places = [(a, b) for a in range(10) for b in range(a + 1, 10)]
    for seed in range(30):
        # The five draws of the module docstring, by hand.
        rng = world_streams(seed).graph
        order = rng.permutation(10)
        u_edge = rng.random(45)
        u_prop = rng.random(45)
        u_size = rng.random(45)
        u_sign = rng.random(45)
        expected = []
        for k, (a, b) in enumerate(places):
            if u_edge[k] < 0.25:
                prop = "strong" if u_prop[k] < 2 / 3 else "weak"
                size = 0.50 + (0.85 - 0.50) * u_size[k]
                weight = -size if u_sign[k] < 1 / 9 else size
                expected.append((int(order[a]), int(order[b]), prop, float(weight)))
        next_after_draws = rng.random()

        used = world_streams(seed).graph
        g = make_graph(used)
        assert g.order == tuple(int(v) for v in order), seed
        assert as_tuples(g) == expected, seed
        assert used.random() == next_after_draws, seed


def test_pinned_graph_of_seed_0():
    g = make(0)
    assert g.order == SEED_0_ORDER
    assert as_tuples(g) == list(SEED_0_EDGES)


def test_edge_rate_seeds_2000_to_3999(pooled_graphs):
    n_edges = sum(len(g.edges) for g in pooled_graphs)
    assert abs(n_edges / (2000 * 45) - 0.25) <= 0.01


def test_share_of_strong_child_properties_seeds_2000_to_3999(pooled_graphs):
    edges = [e for g in pooled_graphs for e in g.edges]
    share = sum(e.child_property == "strong" for e in edges) / len(edges)
    assert abs(share - 2 / 3) <= 0.02


def test_share_of_negative_weights_seeds_2000_to_3999(pooled_graphs):
    edges = [e for g in pooled_graphs for e in g.edges]
    share = sum(e.weight < 0 for e in edges) / len(edges)
    assert abs(share - 1 / 9) <= 0.015


def test_mean_size_seeds_2000_to_3999(pooled_graphs):
    edges = [e for g in pooled_graphs for e in g.edges]
    mean = sum(abs(e.weight) for e in edges) / len(edges)
    assert abs(mean - 0.675) <= 0.005


def test_each_variable_first_in_7_to_13_percent_seeds_2000_to_3999(pooled_graphs):
    firsts = [g.order[0] for g in pooled_graphs]
    for v in range(10):
        assert 0.07 <= firsts.count(v) / 2000 <= 0.13, v


def test_graph_and_edge_are_frozen():
    g = make(0)
    with pytest.raises(dataclasses.FrozenInstanceError):
        g.order = ()
    with pytest.raises(dataclasses.FrozenInstanceError):
        g.edges[0].weight = 0.0


@pytest.mark.parametrize("bad", [np.random, np.random.RandomState(0), 0, None])
def test_make_graph_needs_a_generator(bad):
    with pytest.raises(TypeError):
        make_graph(bad)
