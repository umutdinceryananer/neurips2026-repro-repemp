"""Graph generator of SPEC.md A1.

Names and numbers. A variable has the index 0 to 9 in the code and the name
V1 to V10 in text and files (A1.1). A pair is one variable with one property.
Its index is 3 * variable + property, with strong 0, weak 1 and noise 2, and
its name is, for example, "V3.strong". The pair index never depends on the
graph. It is a layout of the code and the files, not an assumption about the
paper.

Draws. make_graph takes the graph stream of world_streams (A10.3). For every
graph it makes these draws, all of them and in this order (A1.6, A10.3):

a. order = rng.permutation(10). order[k] is the variable at place k (A1.1).
b. u_edge = rng.random(45). Possible edge k exists if u_edge[k] < 0.25 (A1.1).
c. u_prop = rng.random(45). The child property is strong if u_prop[k] < 2/3,
   otherwise weak (A1.2).
d. u_size = rng.random(45). size = 0.50 + (0.85 - 0.50) * u_size[k] (A1.3).
e. u_sign = rng.random(45). The weight is -size if u_sign[k] < 1/9, otherwise
   +size (A1.3).

The 45 possible edges are the pairs of places (a, b) with a < b, sorted by a
and then by b. Possible edge k runs from the variable at place a to the
variable at place b. The four arrays are drawn in full, also the entries of
edges that do not exist (A1.6). A change of this order changes the worlds, so
it needs its own commit and new world files (A10.3).
"""

from dataclasses import dataclass

import numpy as np

# 10 variables, edge probability .25 (P1).
N_VARIABLES = 10
EDGE_PROB = 0.25

# The property names, in this order (P2). The place of a name in this tuple
# is its property number in the pair index (layout, see the module docstring).
PROPERTIES = ("strong", "weak", "noise")

# 10 variables times 3 properties gives 30 pairs (P2, A2.1).
N_PAIRS = N_VARIABLES * len(PROPERTIES)

# Chance that the child property of an edge is strong, otherwise weak (A1.2).
P_STRONG_CHILD = 2 / 3

# Size range of a weight and chance of a negative weight (A1.3).
SIZE_MIN = 0.50
SIZE_MAX = 0.85
P_NEGATIVE = 1 / 9

# The 45 possible edges as pairs of places (a, b) with a < b, sorted by a and
# then by b (A1.1, A1.6).
POSSIBLE_EDGES = tuple(
    (a, b) for a in range(N_VARIABLES) for b in range(a + 1, N_VARIABLES)
)


def _index_below(value, n: int, what: str) -> int:
    """Return value as an int, or raise if it is not a whole number 0..n-1."""
    # bool is a subclass of int, so it must be refused by name.
    if isinstance(value, bool) or not isinstance(value, (int, np.integer)):
        raise TypeError(f"{what} must be a whole number, got {type(value).__name__}")
    if not 0 <= value < n:
        raise ValueError(f"{what} must lie in 0..{n - 1}, got {value}")
    return int(value)


def pair_index(variable: int, prop: str) -> int:
    """Index of a pair: 3 * variable + property, strong 0, weak 1, noise 2.

    variable is a variable index from 0 to 9 and prop a property name. The
    pair index never depends on the graph. It is a layout of the code and
    the files, not an assumption about the paper.
    """
    v = _index_below(variable, N_VARIABLES, "variable")
    if prop not in PROPERTIES:
        raise ValueError(f"unknown property {prop!r}, expected one of {PROPERTIES}")
    return len(PROPERTIES) * v + PROPERTIES.index(prop)


def pair_name(pair: int) -> str:
    """Name of a pair in text and files, for example "V3.strong" for pair 6."""
    variable, prop = divmod(_index_below(pair, N_PAIRS, "pair"), len(PROPERTIES))
    return f"V{variable + 1}.{PROPERTIES[prop]}"


@dataclass(frozen=True)
class Edge:
    """One edge. parent and child are variable indices.

    The edge runs from the strong property of the parent, always (A1.2), to
    the property child_property ("strong" or "weak") of the child.
    """

    parent: int
    child: int
    child_property: str
    weight: float


@dataclass(frozen=True)
class Graph:
    """A graph of A1.

    order holds the 10 variable indices, earliest first (A1.1). edges holds
    the edges in the order of POSSIBLE_EDGES.
    """

    order: tuple[int, ...]
    edges: tuple[Edge, ...]

    def pair_order(self) -> tuple[int, ...]:
        """Graph order of the 30 pairs (A1.5), as a tuple of pair indices.

        Pairs are sorted by the place of their variable in order, then by
        property in the order strong, weak, noise.
        """
        return tuple(pair_index(v, p) for v in self.order for p in PROPERTIES)

    def weight_matrix(self) -> np.ndarray:
        """30 x 30 float array W with W[child pair, parent pair] = weight.

        W is 0 everywhere else. Every call returns a new array.
        """
        w = np.zeros((N_PAIRS, N_PAIRS))
        for e in self.edges:
            w[pair_index(e.child, e.child_property), pair_index(e.parent, "strong")] = e.weight
        return w


def make_graph(rng: np.random.Generator) -> Graph:
    """Draw a graph from the graph stream of world_streams (A1, A10.3).

    The draws and their order are written in the module docstring. rng must
    be a numpy Generator. The legacy RandomState and the module np.random
    raise TypeError, because they could draw from a state that no explicit
    seed fixes (CLAUDE.md rule 6).
    """
    if not isinstance(rng, np.random.Generator):
        raise TypeError(f"rng must be a numpy Generator, got {type(rng).__name__}")
    n = len(POSSIBLE_EDGES)
    order = rng.permutation(N_VARIABLES)  # a
    u_edge = rng.random(n)  # b
    u_prop = rng.random(n)  # c
    u_size = rng.random(n)  # d
    u_sign = rng.random(n)  # e
    edges = []
    for k, (a, b) in enumerate(POSSIBLE_EDGES):
        if u_edge[k] < EDGE_PROB:
            child_property = "strong" if u_prop[k] < P_STRONG_CHILD else "weak"
            size = SIZE_MIN + (SIZE_MAX - SIZE_MIN) * u_size[k]
            weight = -size if u_sign[k] < P_NEGATIVE else size
            edges.append(Edge(int(order[a]), int(order[b]), child_property, float(weight)))
    return Graph(order=tuple(int(v) for v in order), edges=tuple(edges))
