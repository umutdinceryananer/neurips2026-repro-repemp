"""Initial states, the world of a seed and the world files (SPEC.md A2.2, A10.2).

The world of a seed is its graph, its ten tasks and their initial states. It
depends only on the seed. Every condition and every regime reads the same
world (A10.2). make_world builds each part from its own stream of
world_streams (A10.3).

Draws. make_initial_states takes the initial_states stream of world_streams
(A10.3). For every seed it makes this one draw (A10.3):

a. x = rng.integers(1, 17, size=(10, 30)), in one call. x[t] is the initial
   state of task t + 1, by pair index (A2.1, A2.2).

A change of this draw changes the worlds, so it needs its own commit and new
world files (A10.3).

World files. worlds/ holds one file per seed, seed_00.json to seed_29.json
(A10.1, CLAUDE.md layout), and hashes.txt with the hash of each world.
world_text gives the text of a file, world_hash the hash of the content of a
world, and write_world_files writes the files. The tests compare the files
with the code, so a change of the worlds makes them fail until the files are
made again.
"""

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from repro_wu.checks import numpy_generator, whole_number
from repro_wu.graph import N_PAIRS, Graph, make_graph
from repro_wu.levels import X_MAX, X_MIN
from repro_wu.streams import world_streams
from repro_wu.tasks import N_TASKS, make_tasks

# The seeds of the experiment (A10.1).
SEEDS = range(30)


def make_initial_states(rng: np.random.Generator) -> tuple[tuple[int, ...], ...]:
    """Draw the initial states of the ten tasks of a seed (A2.2, A10.3).

    rng is the initial_states stream of world_streams. The draw is written in
    the module docstring. Each value of all 30 pairs, also of the pairs that
    the task does not show, is drawn uniformly from the whole numbers 1 to 16
    (A2.1, A2.2). Returns a tuple of ten tuples of 30 plain ints. Element t
    is the initial state of task t + 1, by pair index. rng must be a numpy
    Generator (CLAUDE.md rule 6).
    """
    rng = numpy_generator(rng)
    # a. rng.integers(1, 17, size=(10, 30)), in one call
    x = rng.integers(X_MIN, X_MAX + 1, size=(N_TASKS, N_PAIRS))
    return tuple(tuple(row) for row in x.tolist())


@dataclass(frozen=True)
class World:
    """The world of a seed: its graph, its ten tasks and their initial states (A10.2).

    tasks[t] and initial_states[t] belong to task t + 1. A World is frozen,
    and make_world fills it only with tuples, plain ints and a frozen Graph,
    so a world from make_world cannot be changed after it is built.
    """

    seed: int
    graph: Graph
    tasks: tuple[tuple[int, ...], ...]
    initial_states: tuple[tuple[int, ...], ...]


def make_world(seed: int | np.integer) -> World:
    """Build the world of a seed (A10.2).

    Each part comes from its own stream of world_streams(seed) (A10.3): the
    graph from the graph stream, the tasks from the tasks stream and the
    initial states from the initial_states stream. The same seed always gives
    the same world.

    world_streams checks the seed: a whole number, 0 or larger, else
    TypeError or ValueError. The experiment uses the seeds 0 to 29 (A10.1).
    World.seed is stored as a plain int.
    """
    streams = world_streams(seed)
    return World(
        # world_streams has checked the seed, so int() is safe here.
        seed=int(seed),
        graph=make_graph(streams.graph),
        tasks=make_tasks(streams.tasks),
        initial_states=make_initial_states(streams.initial_states),
    )


def _plain_float(value, what: str) -> float:
    """value as a plain float. TypeError unless it is a Python or numpy float."""
    if not isinstance(value, (float, np.floating)):
        raise TypeError(f"{what} must be a float, got {type(value).__name__}")
    return float(value)


def _plain_str(value, what: str) -> str:
    """value as a plain str. TypeError unless it is a str."""
    if not isinstance(value, str):
        raise TypeError(f"{what} must be text, got {type(value).__name__}")
    return str(value)


def world_to_dict(world: World) -> dict:
    """The world as plain Python values, in the layout of a world file.

    The keys come in this order:
    {"seed": ..., "graph": {"order": [...], "edges": [{"parent": ...,
    "child": ..., "child_property": ..., "weight": ...}, ...]},
    "tasks": [...], "initial_states": [...]}.

    Tuples become lists and every number a plain int or float, also when the
    world holds numpy numbers. No value is rounded or cast: TypeError is
    raised if a whole number is not one (a float or a bool, for example), a
    weight is not a float or a child property is not a str.
    """

    def ints(values, what: str) -> list[int]:
        return [whole_number(v, what) for v in values]

    return {
        "seed": whole_number(world.seed, "seed"),
        "graph": {
            "order": ints(world.graph.order, "variable of the order"),
            "edges": [
                {
                    "parent": whole_number(e.parent, "parent"),
                    "child": whole_number(e.child, "child"),
                    "child_property": _plain_str(e.child_property, "child_property"),
                    "weight": _plain_float(e.weight, "weight"),
                }
                for e in world.graph.edges
            ],
        },
        "tasks": [ints(task, "variable of a task") for task in world.tasks],
        "initial_states": [ints(x0, "initial value") for x0 in world.initial_states],
    }


def world_hash(world: World) -> str:
    """sha256 hex digest of the canonical JSON of the world.

    The canonical JSON is json.dumps(world_to_dict(world), sort_keys=True,
    separators=(",", ":")), encoded as ASCII. This is a hash of the content,
    not of a file, so line endings cannot change it. The hash of a world
    file is found in the same way from what json.load reads from it.
    """
    canonical = json.dumps(world_to_dict(world), sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("ascii")).hexdigest()


def world_text(world: World) -> str:
    """The text of the world file of world, JSON laid out for human readers.

    json.loads(world_text(world)) equals world_to_dict(world). The order,
    each edge, each task and each initial state is one line, written by
    json.dumps with its default separators. The indent is two spaces per
    level. A graph without edges gets the single line "edges": []. Lines end
    with "\\n", and the text ends with one "\\n". A file has 32 lines plus
    one per edge, or 31 lines without edges.
    """
    d = world_to_dict(world)

    def items(values: list, indent: int) -> list[str]:
        # One line per item, with a comma after every item but the last.
        last = len(values) - 1
        return [
            " " * indent + json.dumps(v) + ("," if k < last else "")
            for k, v in enumerate(values)
        ]

    edges = d["graph"]["edges"]
    if edges:
        edge_lines = ['    "edges": [', *items(edges, 6), "    ]"]
    else:
        edge_lines = ['    "edges": []']
    lines = [
        "{",
        f'  "seed": {json.dumps(d["seed"])},',
        '  "graph": {',
        f'    "order": {json.dumps(d["graph"]["order"])},',
        *edge_lines,
        "  },",
        '  "tasks": [',
        *items(d["tasks"], 4),
        "  ],",
        '  "initial_states": [',
        *items(d["initial_states"], 4),
        "  ]",
        "}",
    ]
    return "\n".join(lines) + "\n"


def write_world_files(directory, seeds=SEEDS) -> tuple[str, ...]:
    """Write the world files of seeds into directory (A10.1, A10.3).

    For each seed it writes seed_NN.json with the text of world_text, and
    then hashes.txt with one line "seed_NN <world hash>" per seed, in seed
    order. The files are ASCII with "\\n" line ends on every system.

    The directory must exist. Every world is built before the first file is
    written, so a bad seed writes nothing: TypeError or ValueError as for
    make_world, and ValueError if a seed is given twice. Files that are
    already in the directory are overwritten if they have the same name and
    left as they are otherwise.

    Returns the names of the files it wrote, in the order written: the seed
    files in seed order, then hashes.txt.
    """
    worlds = sorted((make_world(seed) for seed in seeds), key=lambda w: w.seed)
    for before, after in zip(worlds, worlds[1:]):
        if before.seed == after.seed:
            raise ValueError(f"seed {after.seed} is given twice")
    directory = Path(directory)
    names = []
    hash_lines = []
    for world in worlds:
        stem = f"seed_{world.seed:02d}"
        _write_text(directory / f"{stem}.json", world_text(world))
        names.append(f"{stem}.json")
        hash_lines.append(f"{stem} {world_hash(world)}\n")
    _write_text(directory / "hashes.txt", "".join(hash_lines))
    names.append("hashes.txt")
    return tuple(names)


def _write_text(path: Path, text: str) -> None:
    # newline="\n" keeps "\n" as it is, also on Windows.
    path.write_text(text, encoding="ascii", newline="\n")
