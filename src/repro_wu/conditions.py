"""The conditions of the experiment and their rules (SPEC.md P15, A10.5, A12, A16).

A condition pairs one level rule with one intervention rule (P15).

Rules. A rule is a plain function. A level rule is called as
level_rule(rng, visible, beliefs) and returns a level name. A pair rule is
called as pair_rule(rng, visible, level, beliefs) and returns one of the
visible pairs. rng is the choices stream of the run (A10.4), and visible is
the tuple that visible_pairs(task) returns. beliefs is the belief tracker of
the run (A5, beliefs.Tracker), or None in a run without one. This is a layout
of the code, not an assumption about the paper. The rules of this module do
not read the beliefs. The rules of the main comparison are in rules.py.

Reading the beliefs (A5.9). Condition.reads_beliefs says whether a rule of
the condition reads the beliefs. If no rule does, one run feeds all six
tracker variants (f1.tracked_run). Otherwise every variant needs its own run
with its own tracker (f1.variant_run). The mark is True unless the table says
False, so a new condition without the mark is never run with shared trackers
or without a tracker by mistake.

Condition ids (A10.5). CONDITIONS is the one table of the conditions. The
place of a condition in it is its id, which is part of the spawn key of its
run streams (A10.4). A new condition is added at the end, and old ids never
change.

Conditions 0 to 2 are those of scope 1 in CLAUDE.md: a fixed level with
uniform random interventions, the fixed-level agents of the regime check
(P24, A12). Conditions 3 to 6 are those of the main comparison, scope 2
(A16). All four choose the pair by EnvEmp.

Draws. A rule of fixed_level draws nothing. random_pair makes the one draw
of uniform_pair on the choices stream (step.py). The draws of the other rules
are in rules.py.
"""

from collections.abc import Callable
from dataclasses import dataclass

from repro_wu.checks import known_name
from repro_wu.levels import LEVELS
from repro_wu.rules import envemp_pair, infogain_level, random_level, repemp_level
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
    Condition(3, "repemp-width+envemp", repemp_level("width"), envemp_pair, reads_beliefs=True),
    Condition(4, "repemp-half+envemp", repemp_level("half"), envemp_pair, reads_beliefs=True),
    Condition(5, "infogain+envemp", infogain_level, envemp_pair, reads_beliefs=True),
    Condition(6, "random+envemp", random_level, envemp_pair, reads_beliefs=True),
)


def condition(name: str) -> Condition:
    """The Condition with this name. ValueError for an unknown name."""
    names = tuple(c.name for c in CONDITIONS)
    return CONDITIONS[names.index(known_name(name, names, "condition"))]
