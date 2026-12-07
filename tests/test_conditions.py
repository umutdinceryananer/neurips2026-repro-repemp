"""Tests for the table of conditions and the rules (SPEC.md P15, A10.5, A12, A16)."""

import dataclasses

import numpy as np
import pytest

from repro_wu.conditions import CONDITIONS, Condition, condition, fixed_level, random_pair
from repro_wu.levels import LEVELS
from repro_wu.rules import envemp_pair, infogain_level, random_level
from repro_wu.step import uniform_pair
from repro_wu.streams import run_streams
from repro_wu.tasks import visible_pairs
from repro_wu.world import make_world

# The fixed-level conditions: name, id and level.
FIXED = (("fixed-coarse", 0, "coarse"), ("fixed-medium", 1, "medium"), ("fixed-fine", 2, "fine"))

# The whole table, pinned: name and id of each condition. Old ids never
# change (A10.5), so this list may only grow at its end.
PINNED = (
    ("fixed-coarse", 0),
    ("fixed-medium", 1),
    ("fixed-fine", 2),
    ("repemp-width+envemp", 3),
    ("repemp-half+envemp", 4),
    ("infogain+envemp", 5),
    ("random+envemp", 6),
)

SEED_0_TASK_1_VISIBLE = (6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 21, 22, 23, 24, 25, 26)


def fresh_choices():
    return run_streams(0, 2, 0).choices


def test_the_table_names_and_ids():
    assert type(CONDITIONS) is tuple
    assert tuple((c.name, c.id) for c in CONDITIONS) == PINNED
    for place, c in enumerate(CONDITIONS):
        assert type(c) is Condition and c.id == place
        assert type(c.id) is int and type(c.name) is str


@pytest.mark.parametrize(("name", "condition_id"), PINNED)
def test_condition_gives_the_right_entry(name, condition_id):
    c = condition(name)
    assert c is CONDITIONS[condition_id]
    assert condition(np.str_(name)) is c


@pytest.mark.parametrize(("name", "condition_id", "level"), FIXED)
def test_the_rules_of_the_fixed_level_conditions(name, condition_id, level):
    c = CONDITIONS[condition_id]
    assert c.level_rule(fresh_choices(), SEED_0_TASK_1_VISIBLE, None) == level
    assert c.pair_rule is random_pair


def test_the_rules_of_the_main_comparison():
    # A16. tests/test_rules.py checks what these rules do.
    assert all(c.pair_rule is envemp_pair for c in CONDITIONS[3:])
    assert [c.level_rule.__name__ for c in CONDITIONS[3:5]] == [
        "repemp_level('width')", "repemp_level('half')",
    ]
    assert CONDITIONS[5].level_rule is infogain_level
    assert CONDITIONS[6].level_rule is random_level


@pytest.mark.parametrize(
    "bad",
    ["Fixed-coarse", "fixed_coarse", "fixed-medium ", "", "coarse", "fixed", "RepEmp",
     "fixed-ultrafine", None, 0, True],
)
def test_unknown_condition_name(bad):
    with pytest.raises(ValueError, match=r"^unknown condition "):
        condition(bad)


def test_the_table_and_its_entries_cannot_be_changed():
    with pytest.raises(TypeError):
        CONDITIONS[0] = CONDITIONS[1]
    for c in CONDITIONS:
        for field in ("id", "name", "level_rule", "pair_rule", "reads_beliefs"):
            with pytest.raises(dataclasses.FrozenInstanceError):
                setattr(c, field, None)
    assert tuple((c.name, c.id) for c in CONDITIONS) == PINNED


def test_the_mark_reads_beliefs():
    # A5.9, A16. The rules of the three fixed-level conditions do not read the
    # beliefs, those of the main comparison do. A condition without the mark
    # counts as one that does.
    assert [c.reads_beliefs for c in CONDITIONS] == [False] * 3 + [True] * 4
    assert Condition(7, "new", fixed_level("fine"), random_pair).reads_beliefs is True


@pytest.mark.parametrize("level", LEVELS)
def test_fixed_level_gives_its_level_and_draws_nothing(level):
    rule = fixed_level(level)
    rng = fresh_choices()
    for beliefs in (None, object()):
        for visible in (SEED_0_TASK_1_VISIBLE, (3,)):
            got = rule(rng, visible, beliefs)
            assert got == level and type(got) is str
    assert rng.random() == fresh_choices().random()
    assert fixed_level(np.str_(level))(rng, (3,), None) == level
    assert type(fixed_level(np.str_(level))(rng, (3,), None)) is str


@pytest.mark.parametrize("bad", ["Coarse", "", "R-medium", "strong", None, 1])
def test_fixed_level_needs_a_level_name(bad):
    with pytest.raises(ValueError, match=r"^unknown level "):
        fixed_level(bad)


@pytest.mark.parametrize("seed", range(30))
def test_random_pair_is_uniform_pair_on_the_same_stream(seed):
    world = make_world(seed)
    rng, again = run_streams(seed, 2, 0).choices, run_streams(seed, 2, 0).choices
    for task in world.tasks:
        visible = visible_pairs(task)
        for level in LEVELS:
            for beliefs in (None, object()):
                pair = random_pair(rng, visible, level, beliefs)
                assert pair == uniform_pair(again, visible)
                assert type(pair) is int and pair in visible
    assert rng.random() == again.random()
