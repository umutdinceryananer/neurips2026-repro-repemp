"""Tests for the table of conditions and the rules (SPEC.md P15, A10.5, A12)."""

import dataclasses

import numpy as np
import pytest

from repro_wu.conditions import CONDITIONS, Condition, condition, fixed_level, random_pair
from repro_wu.levels import LEVELS
from repro_wu.step import uniform_pair
from repro_wu.streams import run_streams
from repro_wu.tasks import visible_pairs
from repro_wu.world import make_world

# The table, pinned: name, id and level of each condition. Old ids never
# change (A10.5), so this list may only grow at its end.
PINNED = (("fixed-coarse", 0, "coarse"), ("fixed-medium", 1, "medium"), ("fixed-fine", 2, "fine"))

SEED_0_TASK_1_VISIBLE = (6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 21, 22, 23, 24, 25, 26)


def fresh_choices():
    return run_streams(0, 2, 0).choices


def test_the_table_names_and_ids():
    assert type(CONDITIONS) is tuple
    assert [(c.name, c.id) for c in CONDITIONS] == [(name, i) for name, i, _ in PINNED]
    for place, c in enumerate(CONDITIONS):
        assert type(c) is Condition and c.id == place
        assert type(c.id) is int and type(c.name) is str


@pytest.mark.parametrize(("name", "condition_id", "level"), PINNED)
def test_condition_gives_the_right_entry(name, condition_id, level):
    c = condition(name)
    assert c is CONDITIONS[condition_id]
    assert c.level_rule(fresh_choices(), SEED_0_TASK_1_VISIBLE, None) == level
    assert c.pair_rule is random_pair
    assert condition(np.str_(name)) is c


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
    assert [(c.name, c.id) for c in CONDITIONS] == [(name, i) for name, i, _ in PINNED]


def test_the_mark_reads_beliefs():
    # A5.9. The rules of the three fixed-level conditions do not read the
    # beliefs. A condition without the mark counts as one that does.
    assert [c.reads_beliefs for c in CONDITIONS] == [False, False, False]
    assert Condition(3, "new", fixed_level("fine"), random_pair).reads_beliefs is True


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
