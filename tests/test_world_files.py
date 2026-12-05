"""Tests for the world files (CLAUDE.md layout, SPEC.md A10.1, A10.3)."""

import dataclasses
import hashlib
import importlib.util
import json
import math
from pathlib import Path

import numpy as np
import pytest

from repro_wu.graph import Edge, Graph
from repro_wu.world import (
    World,
    make_world,
    world_hash,
    world_text,
    world_to_dict,
    write_world_files,
)

REPO = Path(__file__).resolve().parent.parent
WORLDS = REPO / "worlds"

# Hash of the world of seed 0. Computed once from the recipes of A1, A2.2, A4
# and A10.3 and the hash recipe, with numpy 2.5.5, without this package.
SEED_0_HASH = "f948d780322f8542fb6901cffbcbe482de8d7f713b77367475aad745b91f1eb2"

FILE_NAMES = tuple(f"seed_{seed:02d}.json" for seed in range(30)) + ("hashes.txt",)
PLAIN_TYPES = (int, float, str, list, dict)

# A small hand-made world and its text, written out in full to pin the layout.
SMALL_WORLD = World(
    seed=7,
    graph=Graph(order=(2, 0, 1), edges=(Edge(2, 0, "strong", 0.5), Edge(0, 1, "weak", -0.75))),
    tasks=((0, 1), (1, 2)),
    initial_states=((1, 2, 3), (16, 15, 14)),
)
SMALL_WORLD_EDGE_LINES = (
    '    "edges": [\n'
    '      {"parent": 2, "child": 0, "child_property": "strong", "weight": 0.5},\n'
    '      {"parent": 0, "child": 1, "child_property": "weak", "weight": -0.75}\n'
    "    ]\n"
)
SMALL_WORLD_TEXT = (
    "{\n"
    '  "seed": 7,\n'
    '  "graph": {\n'
    '    "order": [2, 0, 1],\n'
    + SMALL_WORLD_EDGE_LINES
    + "  },\n"
    '  "tasks": [\n'
    "    [0, 1],\n"
    "    [1, 2]\n"
    "  ],\n"
    '  "initial_states": [\n'
    "    [1, 2, 3],\n"
    "    [16, 15, 14]\n"
    "  ]\n"
    "}\n"
)


def dict_by_hand(world):
    """world_to_dict, built in the test from the fields of the world."""
    return {
        "seed": world.seed,
        "graph": {
            "order": list(world.graph.order),
            "edges": [
                {
                    "parent": e.parent,
                    "child": e.child,
                    "child_property": e.child_property,
                    "weight": e.weight,
                }
                for e in world.graph.edges
            ],
        },
        "tasks": [list(task) for task in world.tasks],
        "initial_states": [list(x0) for x0 in world.initial_states],
    }


def canonical_hash(d):
    text = json.dumps(d, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(text.encode("ascii")).hexdigest()


def everything_in(value):
    """value and every key and value inside it, containers included."""
    yield value
    if isinstance(value, dict):
        for k, v in value.items():
            yield k
            yield from everything_in(v)
    elif isinstance(value, list):
        for v in value:
            yield from everything_in(v)


def read_file(path):
    """Text of a file, with "\\r\\n" turned into "\\n"."""
    return path.read_bytes().decode("ascii").replace("\r\n", "\n")


def without_edges(world):
    return dataclasses.replace(world, graph=dataclasses.replace(world.graph, edges=()))


def with_first_edge(world, **changes):
    edges = (dataclasses.replace(world.graph.edges[0], **changes),) + world.graph.edges[1:]
    return dataclasses.replace(world, graph=dataclasses.replace(world.graph, edges=edges))


def load_script():
    path = REPO / "scripts" / "make_worlds.py"
    spec = importlib.util.spec_from_file_location("make_worlds", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def worlds():
    """Worlds of the seeds 0 to 29. The list index is the seed."""
    return [make_world(seed) for seed in range(30)]


# world_to_dict


def test_world_to_dict_of_seed_0(worlds):
    d = world_to_dict(worlds[0])
    assert d == dict_by_hand(worlds[0])
    assert list(d) == ["seed", "graph", "tasks", "initial_states"]
    assert list(d["graph"]) == ["order", "edges"]
    for edge in d["graph"]["edges"]:
        assert list(edge) == ["parent", "child", "child_property", "weight"]
    assert all(type(v) in PLAIN_TYPES for v in everything_in(d))


def test_world_to_dict_makes_numpy_numbers_plain():
    world = World(
        seed=np.int64(3),
        graph=Graph(
            order=tuple(np.arange(10)),
            edges=(Edge(np.int64(0), np.uint8(4), "weak", np.float64(-0.5)),),
        ),
        tasks=tuple(tuple(np.array([1, 2, 3, 4])) for _ in range(10)),
        initial_states=tuple(tuple(np.full(30, 8, dtype=np.int32)) for _ in range(10)),
    )
    d = world_to_dict(world)
    assert all(type(v) in PLAIN_TYPES for v in everything_in(d))
    assert d["seed"] == 3
    assert d["graph"]["edges"] == [
        {"parent": 0, "child": 4, "child_property": "weak", "weight": -0.5}
    ]
    assert d["initial_states"][9] == [8] * 30


BAD_WORLDS = {
    "seed is a bool": lambda w: dataclasses.replace(w, seed=True),
    "seed is a float": lambda w: dataclasses.replace(w, seed=0.0),
    "order holds a float": lambda w: dataclasses.replace(
        w, graph=dataclasses.replace(w.graph, order=(1.0,) + w.graph.order[1:])
    ),
    "parent is a float": lambda w: with_first_edge(w, parent=1.0),
    "weight is an int": lambda w: with_first_edge(w, weight=1),
    "weight is text": lambda w: with_first_edge(w, weight="0.5"),
    "child property is not text": lambda w: with_first_edge(w, child_property=0),
    "task holds a bool": lambda w: dataclasses.replace(w, tasks=((True, 2, 3),) + w.tasks[1:]),
    "initial value is a float": lambda w: dataclasses.replace(
        w,
        initial_states=((2.0,) + w.initial_states[0][1:],) + w.initial_states[1:],
    ),
}


@pytest.mark.parametrize("name", list(BAD_WORLDS))
def test_world_to_dict_refuses_values_of_the_wrong_type(worlds, name):
    bad = BAD_WORLDS[name](worlds[0])
    for f in (world_to_dict, world_text, world_hash):
        with pytest.raises(TypeError):
            f(bad)


# world_text


def test_world_text_seeds_0_to_199():
    for seed in range(200):
        world = make_world(seed)
        text = world_text(world)
        assert json.loads(text) == world_to_dict(world), seed
        assert text.isascii(), seed
        assert "\r" not in text, seed
        assert text.endswith("\n") and not text.endswith("\n\n"), seed
        assert text.count("\n") == 32 + len(world.graph.edges), seed


def test_world_text_layout():
    assert world_text(SMALL_WORLD) == SMALL_WORLD_TEXT
    assert world_text(without_edges(SMALL_WORLD)) == SMALL_WORLD_TEXT.replace(
        SMALL_WORLD_EDGE_LINES, '    "edges": []\n'
    )


def test_world_text_of_a_world_without_edges(worlds):
    world = without_edges(worlds[0])
    text = world_text(world)
    assert text.count("\n") == 31 and text.endswith("}\n")
    assert '    "edges": []' in text.split("\n")
    assert json.loads(text) == world_to_dict(world)
    assert json.loads(text)["graph"]["edges"] == []


# world_hash


def test_world_hash_is_the_sha256_of_the_canonical_json(worlds):
    for seed, world in enumerate(worlds):
        h = world_hash(world)
        assert len(h) == 64 and set(h) <= set("0123456789abcdef"), seed
        assert h == canonical_hash(dict_by_hand(world)), seed


def test_world_hash_does_not_see_line_endings(worlds):
    text = world_text(worlds[0])
    for variant in (text, text.replace("\n", "\r\n")):
        assert canonical_hash(json.loads(variant)) == world_hash(worlds[0])


def test_world_hash_changes_with_one_initial_value(worlds):
    world = worlds[0]
    states = [list(x0) for x0 in world.initial_states]
    states[4][17] = states[4][17] % 16 + 1  # another value from 1 to 16
    changed = dataclasses.replace(world, initial_states=tuple(map(tuple, states)))
    assert changed != world
    assert world_hash(changed) != world_hash(world)


@pytest.mark.parametrize("direction", [math.inf, -math.inf])
def test_world_hash_changes_with_the_smallest_step_of_one_weight(worlds, direction):
    world = worlds[0]
    weight = world.graph.edges[0].weight
    step = math.nextafter(weight, direction)
    assert step != weight
    changed = with_first_edge(world, weight=step)
    assert world_hash(changed) != world_hash(world)


def test_world_hash_changes_with_one_task(worlds):
    world = worlds[0]
    task = world.tasks[6]
    outside = min(set(range(10)) - set(task))
    tasks = list(world.tasks)
    tasks[6] = tuple(sorted(task[:-1] + (outside,)))
    assert tasks[6] != task
    changed = dataclasses.replace(world, tasks=tuple(tasks))
    assert world_hash(changed) != world_hash(world)


def test_the_30_seeds_have_30_different_hashes(worlds):
    assert len({world_hash(w) for w in worlds}) == 30


def test_pinned_hash_of_seed_0(worlds):
    assert world_hash(worlds[0]) == SEED_0_HASH


# The files in worlds/


def test_world_files_match_the_code(worlds):
    for seed, world in enumerate(worlds):
        text = read_file(WORLDS / f"seed_{seed:02d}.json")
        assert json.loads(text) == world_to_dict(world), seed
        assert text == world_text(world), seed


def test_hashes_file_holds_the_30_right_lines(worlds):
    expected = "".join(f"seed_{seed:02d} {world_hash(w)}\n" for seed, w in enumerate(worlds))
    assert read_file(WORLDS / "hashes.txt") == expected


def test_hashes_file_can_be_checked_from_the_files_alone():
    for line in read_file(WORLDS / "hashes.txt").splitlines():
        stem, digest = line.split(" ")
        content = json.loads((WORLDS / f"{stem}.json").read_bytes())
        assert canonical_hash(content) == digest, stem


def test_worlds_holds_no_other_seed_file():
    names = {p.name for p in WORLDS.iterdir() if p.name.startswith("seed")}
    assert names == {f"seed_{seed:02d}.json" for seed in range(30)}


# write_world_files


def test_write_world_files_writes_the_files_of_worlds(tmp_path):
    names = write_world_files(tmp_path)
    assert names == FILE_NAMES
    assert sorted(p.name for p in tmp_path.iterdir()) == sorted(FILE_NAMES)
    for name in FILE_NAMES:
        written = (tmp_path / name).read_bytes()
        assert b"\r" not in written, name
        assert written.decode("ascii") == read_file(WORLDS / name), name


def test_write_world_files_puts_the_seeds_in_order(tmp_path):
    names = write_world_files(tmp_path, seeds=[3, np.int64(1)])
    assert names == ("seed_01.json", "seed_03.json", "hashes.txt")
    assert read_file(tmp_path / "hashes.txt") == (
        f"seed_01 {world_hash(make_world(1))}\nseed_03 {world_hash(make_world(3))}\n"
    )


@pytest.mark.parametrize(
    "seeds, error", [([0, -1], ValueError), ([0, 2.5], TypeError), ([1, 1], ValueError)]
)
def test_write_world_files_writes_nothing_for_bad_seeds(tmp_path, seeds, error):
    with pytest.raises(error):
        write_world_files(tmp_path, seeds=seeds)
    assert list(tmp_path.iterdir()) == []


def test_write_world_files_needs_an_existing_folder(tmp_path):
    with pytest.raises(FileNotFoundError):
        write_world_files(tmp_path / "missing", seeds=[0])


# scripts/make_worlds.py


def test_make_worlds_script(tmp_path, monkeypatch, capsys):
    script = load_script()
    monkeypatch.setattr(script, "REPO", tmp_path)
    assert script.main() == 0
    captured = capsys.readouterr()
    assert captured.out.splitlines() == [f"wrote worlds/{name}" for name in FILE_NAMES]
    assert captured.err == ""
    for name in FILE_NAMES:
        written = (tmp_path / "worlds" / name).read_bytes().decode("ascii")
        assert written == read_file(WORLDS / name), name


def test_make_worlds_script_prints_no_path_when_it_fails(tmp_path, monkeypatch, capsys):
    script = load_script()
    monkeypatch.setattr(script, "REPO", tmp_path / "missing")
    assert script.main() == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err.startswith("failed: ")
    assert str(tmp_path) not in captured.err and "missing" not in captured.err
