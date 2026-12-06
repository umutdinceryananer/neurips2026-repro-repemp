"""State of the 30 pairs and its propagation (SPEC.md A2).

The state holds one whole number from 1 to 16 for each pair, by pair index
(A2.1), and an e term for each pair that has parents (A2.3). It knows nothing
about tasks, levels or noise (A2.5, A2.6), and it draws nothing. The initial
state (A2.2) and the intervention values (A3) come from outside.

The readings of A9 will use round_clip, State.parent_sum, State.e and
State.pairs_with_parents, so these are public.
"""

import math

import numpy as np

from repro_wu.checks import whole_number
from repro_wu.graph import N_PAIRS, N_VARIABLES, Graph, pair_index
from repro_wu.levels import X_MAX, X_MIN


def round_clip(v: float) -> int:
    """Rounding of A2.5: round(v) = floor(v + 0.5), then clip to 1..16.

    Returns an int. Python's round and numpy's round are not used, because
    they round 2.5 to 2.
    """
    return min(max(math.floor(v + 0.5), X_MIN), X_MAX)


def _as_x0(x0) -> np.ndarray:
    """Check x0 against A2.1 and return it as a new int64 array.

    An array is checked as a whole, so it does not use whole_number. Any
    other sequence is checked value by value with whole_number.
    """
    if isinstance(x0, np.ndarray):
        if x0.dtype.kind not in "iu":
            raise TypeError(f"x0 must hold whole numbers, got dtype {x0.dtype}")
        if x0.shape != (N_PAIRS,):
            raise ValueError(f"x0 must hold {N_PAIRS} values, got shape {x0.shape}")
        if np.any((x0 < X_MIN) | (x0 > X_MAX)):
            raise ValueError(f"x0 values must lie in {X_MIN}..{X_MAX} (A2.1)")
        return x0.astype(np.int64)
    values = [whole_number(v, "x0 value", lo=X_MIN, hi=X_MAX) for v in x0]
    if len(values) != N_PAIRS:
        raise ValueError(f"x0 must hold {N_PAIRS} values, got {len(values)}")
    return np.array(values, dtype=np.int64)


class State:
    """Values and e terms of the 30 pairs of one graph (A2)."""

    def __init__(self, graph: Graph, x0) -> None:
        """Build the state of graph at the initial state x0.

        x0 holds 30 whole numbers from 1 to 16, one per pair index (A2.1).
        Anything else raises TypeError or ValueError. ValueError is also
        raised if graph.order does not hold each variable once, or if an edge
        does not have its parent before its child in graph.order, because the
        graph order (A1.5) would then be wrong.
        """
        x0 = _as_x0(x0)
        if sorted(graph.order) != list(range(N_VARIABLES)):
            raise ValueError("graph.order must hold each of the 10 variables once")
        place = {v: k for k, v in enumerate(graph.order)}
        for edge in graph.edges:
            if not (
                edge.parent in place
                and edge.child in place
                and place[edge.parent] < place[edge.child]
            ):
                raise ValueError(
                    f"the edge from variable {edge.parent} to variable {edge.child}"
                    " does not have its parent before its child in graph.order"
                )

        # Parents of each pair as (parent pair, weight), in graph order (A1.5).
        pair_order = graph.pair_order()
        pair_place = {p: i for i, p in enumerate(pair_order)}
        parents = [[] for _ in range(N_PAIRS)]
        for edge in graph.edges:
            parents[pair_index(edge.child, edge.child_property)].append(
                (pair_index(edge.parent, "strong"), float(edge.weight))
            )
        self._parents = tuple(
            tuple(sorted(ps, key=lambda pw: pair_place[pw[0]])) for ps in parents
        )
        self._pairs_with_parents = tuple(p for p in pair_order if self._parents[p])

        # Pairs downstream of each pair, in graph order. Children come later in
        # the graph order than their parents, so the walk goes backwards.
        children = [[] for _ in range(N_PAIRS)]
        for child in range(N_PAIRS):
            for parent, _ in self._parents[child]:
                children[parent].append(child)
        downstream = [()] * N_PAIRS
        for p in reversed(pair_order):
            reached = set()
            for c in children[p]:
                reached.add(c)
                reached.update(downstream[c])
            downstream[p] = tuple(sorted(reached, key=pair_place.__getitem__))
        self._downstream = tuple(downstream)

        # Start values and e terms (A2.3). A pair without parents has no e.
        e0 = np.full(N_PAIRS, np.nan)
        for p in self._pairs_with_parents:
            e0[p] = x0[p] - self._parent_sum(p, x0)
        self._x0 = x0
        self._e0 = e0
        self._x = x0.copy()
        self._e = e0.copy()

    @property
    def parents(self) -> tuple[tuple[tuple[int, float], ...], ...]:
        """For each pair index, its parents as (parent pair, weight), in graph order."""
        return self._parents

    @property
    def pairs_with_parents(self) -> tuple[int, ...]:
        """The pairs that have parents, in graph order (A1.5)."""
        return self._pairs_with_parents

    @property
    def downstream(self) -> tuple[tuple[int, ...], ...]:
        """For each pair index, the pairs downstream of it, in graph order.

        q is downstream of p if a chain of edges leads from p to q, also
        through variables that a task does not show (A2.5, A5.5). These are
        the pairs that intervene computes again. No pair is downstream of
        itself.
        """
        return self._downstream

    @property
    def x(self) -> np.ndarray:
        """Values of the 30 pairs, by pair index. A copy."""
        return self._x.copy()

    @property
    def e(self) -> np.ndarray:
        """e terms of the 30 pairs, by pair index, nan for a pair without parents. A copy."""
        return self._e.copy()

    def parent_sum(self, pair: int, values) -> float:
        """Sum of weight * values[parent pair] over the parents of pair.

        values holds one value per pair index. The sum starts from 0.0 and
        adds the parents one after the other in graph order. The order of the
        additions is fixed, so that every machine gets the same floats.
        """
        return self._parent_sum(whole_number(pair, "pair", lo=0, hi=N_PAIRS - 1), values)

    def _parent_sum(self, pair: int, values) -> float:
        s = 0.0
        for parent, weight in self._parents[pair]:
            s += weight * values[parent]
        return float(s)

    def intervene(self, pair: int, value: int) -> None:
        """Set pair to value and propagate the change (A2.4, A2.5).

        value is a whole number from 1 to 16. If the pair has parents, its e
        is solved again, e = value - parent_sum(pair, x). Then every pair
        downstream of the set pair is computed again, in graph order, as
        round_clip(e + parent_sum(pair, x)). Both arguments are checked
        before anything changes.
        """
        pair = whole_number(pair, "pair", lo=0, hi=N_PAIRS - 1)
        value = whole_number(value, "value", lo=X_MIN, hi=X_MAX)
        self._x[pair] = value
        if self._parents[pair]:
            self._e[pair] = value - self._parent_sum(pair, self._x)
        for p in self._downstream[pair]:
            self._x[p] = round_clip(self._e[p] + self._parent_sum(p, self._x))

    def reset(self) -> None:
        """The values and all e terms go back to the start (A2.7)."""
        self._x = self._x0.copy()
        self._e = self._e0.copy()
