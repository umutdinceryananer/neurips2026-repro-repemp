"""The conditions of the experiment and their rules (SPEC.md P15, A10.5, A12).

A condition pairs one level rule with one intervention rule (P15).

Rules. A rule is a plain function. A level rule is called as
level_rule(rng, visible, beliefs) and returns a level name. A pair rule is
called as pair_rule(rng, visible, level, beliefs) and returns one of the
visible pairs. rng is the choices stream of the run (A10.4), and visible is
the tuple that visible_pairs(task) returns. beliefs is the place of the
belief tracker of the run (A5, beliefs.Tracker). No rule here reads the
beliefs, so the run passes None. The argument is there so that a rule that
reads them will have the same shape. This is a layout of the code, not an
assumption about the paper.

Reading the beliefs (A5.9). Condition.reads_beliefs says whether a rule of
the condition reads the beliefs. If no rule does, one run feeds all six
tracker variants (f1.tracked_run). The mark is True unless the table says
False, so a new condition without the mark is refused there, and is never run
with shared trackers by mistake.

Condition ids (A10.5). CONDITIONS is the one table of the conditions. The
place of a condition in it is its id, which is part of the spawn key of its
run streams (A10.4). A new condition is added at the end, and old ids never
change.

The table holds the three conditions of scope 1 in CLAUDE.md: a fixed level
with uniform random interventions, the fixed-level agents of the regime
check (P24, A12).

Draws. A rule of fixed_level draws nothing. random_pair makes the one draw
of uniform_pair on the choices stream (step.py).
"""

from collections.abc import Callable
from dataclasses import dataclass

from repro_wu.checks import known_name
from repro_wu.levels import LEVELS
from repro_wu.step import uniform_pair


def fixed_level(level: str) -> Callable:
    """A level rule that always gives this level and draws nothing.

    level is one of LEVELS, otherwise ValueError. The rule ignores its
    arguments and returns the level as a plain str.
    """
    level = known_name(level, LEVELS, "level")

    def level_rule(rng, visible, beliefs) -> str:
        return level

    level_rule.__name__ = level_rule.__qualname__ = f"fixed_level({level!r})"
    return level_rule


def random_pair(rng, visible, level, beliefs) -> int:
    """The uniform random pair rule (A12): uniform_pair(rng, visible).

    One of the visible pairs, each with equal probability, noise pairs
    included. level and beliefs are not used.
    """
    return uniform_pair(rng, visible)


@dataclass(frozen=True)
class Condition:
    """One condition: its id (A10.5), its name and its two rules (P15).

    reads_beliefs says whether one of the two rules reads the beliefs (A5.9).
    """

    id: int
    name: str
    level_rule: Callable
    pair_rule: Callable
    reads_beliefs: bool = True


# The one table of the conditions. The place in the tuple is the id (A10.5).
# New conditions go at the end. Old ids never change.
CONDITIONS = (
    Condition(0, "fixed-coarse", fixed_level("coarse"), random_pair, reads_beliefs=False),
    Condition(1, "fixed-medium", fixed_level("medium"), random_pair, reads_beliefs=False),
    Condition(2, "fixed-fine", fixed_level("fine"), random_pair, reads_beliefs=False),
)


def condition(name: str) -> Condition:
    """The Condition with this name. ValueError for an unknown name."""
    names = tuple(c.name for c in CONDITIONS)
    return CONDITIONS[names.index(known_name(name, names, "condition"))]
