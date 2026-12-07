"""The loop of a run (SPEC.md A4.1, A4.6, A2.7, A5.3, A5.9, A10.4 to A10.7, P8).

A run has one seed, one regime and one condition, with the ten tasks of the
seed in order (A10.4, A4.1). Its three streams are run_streams(world.seed,
regime id, condition id). They go on from step to step, from episode to
episode and from task to task: nothing restarts them.

Task t has the state State(world.graph, world.initial_states[t]) and the
visible pairs visible_pairs(world.tasks[t]). A task has `episodes` episodes
of `steps` steps, 10 of 100 by default (A4.6). The state is reset at the
start of every episode (A2.7).

Order of one step (A10.7, P8, A5.3). With the run streams noise, values and
choices, the two rules of the condition, and tracker, the belief tracker of
the run or None:

a. level = level_rule(choices, visible, tracker)
b. pair = pair_rule(choices, visible, level, tracker)
c. value = draw_value(values)
d. record = take_step(state, visible, level, pair, value, regime, model,
   noise)
e. tracker.update(record, visible), if there is a tracker
f. on_step(task, episode, step, record), if it is given

The level is chosen before the pair (P8). Both rules of a step see the
beliefs as they are after the step before. Nothing sets the tracker back
between episodes or tasks (A5.7). Each stream is used only in its own step: a
and b draw from choices, c from values and d from noise, so within each
stream the order of the draws is fixed. The tracker draws nothing.
"""

from collections.abc import Callable

from repro_wu.checks import known_name, whole_number
from repro_wu.conditions import condition
from repro_wu.readings import NOISE_MODELS
from repro_wu.regimes import REGIMES, regime_id
from repro_wu.state import State
from repro_wu.step import StepRecord, draw_value, take_step
from repro_wu.streams import run_streams
from repro_wu.tasks import EPISODES_PER_TASK, N_TASKS, STEPS_PER_EPISODE, visible_pairs
from repro_wu.world import World


def run(
    world: World,
    regime: str,
    model: str,
    condition_name: str,
    on_step: Callable[[int, int, int, StepRecord], object] | None = None,
    episodes: int = EPISODES_PER_TASK,
    steps: int = STEPS_PER_EPISODE,
    tracker=None,
) -> None:
    """Make one run: the ten tasks of the world in order (A4.1, A10.4).

    regime is one of REGIMES, model one of NOISE_MODELS and condition_name
    the name of a condition in conditions.CONDITIONS. If on_step is given,
    it is called after every step as on_step(task, episode, step, record),
    all three counted from 0, with the StepRecord of the step. episodes and
    steps are whole numbers, 1 or larger. They are arguments because tests
    need short runs. The defaults are those of A4.6.

    tracker is a beliefs.Tracker or None, otherwise TypeError. Both rules get
    it as their beliefs. It is updated after every step, before on_step is
    called. It must be made for the regime and the noise model of the run,
    otherwise ValueError. It should be new, because run does not set it back
    to its start (A5.2, A5.7). A condition whose rules read the beliefs needs
    a tracker, otherwise ValueError (A5.9).

    All inputs are checked before the first step. The world must be a World
    with ten tasks and ten initial states. Returns nothing. f1.tracked_run
    and f1.variant_run score a run through on_step.
    """
    if not isinstance(world, World):
        raise TypeError(f"world must be a World, got {type(world).__name__}")
    if len(world.tasks) != N_TASKS or len(world.initial_states) != N_TASKS:
        raise ValueError(f"a run needs a world with {N_TASKS} tasks and initial states (A4.1)")
    regime = known_name(regime, REGIMES, "regime")
    model = known_name(model, NOISE_MODELS, "noise model")
    cond = condition(condition_name)
    if on_step is not None and not callable(on_step):
        raise TypeError(f"on_step must be callable or None, got {type(on_step).__name__}")
    episodes = whole_number(episodes, "episodes", lo=1)
    steps = whole_number(steps, "steps", lo=1)
    if tracker is not None:
        # Imported here, because beliefs.py imports rates.py, which imports
        # this module.
        from repro_wu.beliefs import Tracker

        if not isinstance(tracker, Tracker):
            raise TypeError(f"tracker must be a Tracker or None, got {type(tracker).__name__}")
        if (tracker.regime, tracker.model) != (regime, model):
            raise ValueError(
                f"the tracker was made for the regime {tracker.regime!r} and the noise model"
                f" {tracker.model!r}, and the run has {regime!r} and {model!r}"
            )
    elif cond.reads_beliefs:
        raise ValueError(
            f"the rules of the condition {cond.name!r} read the beliefs,"
            " so the run needs a tracker (A5.9)"
        )

    streams = run_streams(world.seed, regime_id(regime), cond.id)
    for task, (variables, x0) in enumerate(zip(world.tasks, world.initial_states)):
        state = State(world.graph, x0)
        visible = visible_pairs(variables)
        for episode in range(episodes):
            state.reset()  # A2.7
            for step in range(steps):
                level = cond.level_rule(streams.choices, visible, tracker)  # a
                pair = cond.pair_rule(streams.choices, visible, level, tracker)  # b
                value = draw_value(streams.values)  # c
                record = take_step(
                    state, visible, level, pair, value, regime, model, streams.noise
                )  # d
                if tracker is not None:
                    tracker.update(record, visible)  # e
                if on_step is not None:
                    on_step(task, episode, step, record)  # f
