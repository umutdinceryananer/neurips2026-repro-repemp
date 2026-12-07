"""The loop of a run (SPEC.md A4.1, A4.6, A2.7, A10.4 to A10.7, P8).

A run has one seed, one regime and one condition, with the ten tasks of the
seed in order (A10.4, A4.1). Its three streams are run_streams(world.seed,
regime id, condition id). They go on from step to step, from episode to
episode and from task to task: nothing restarts them.

Task t has the state State(world.graph, world.initial_states[t]) and the
visible pairs visible_pairs(world.tasks[t]). A task has `episodes` episodes
of `steps` steps, 10 of 100 by default (A4.6). The state is reset at the
start of every episode (A2.7).

Order of one step (A10.7, P8). With the run streams noise, values and
choices, and the two rules of the condition:

a. level = level_rule(choices, visible, None)
b. pair = pair_rule(choices, visible, level, None)
c. value = draw_value(values)
d. record = take_step(state, visible, level, pair, value, regime, model,
   noise)

The level is chosen before the pair (P8). The None is the place of the
belief tracker (A5). No condition has a rule that reads the beliefs yet, so
the rules get no tracker (conditions.py). Each stream is used only in its own
step: a and b draw from choices, c from values and d from noise, so within
each stream the order of the draws is fixed.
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
) -> None:
    """Make one run: the ten tasks of the world in order (A4.1, A10.4).

    regime is one of REGIMES, model one of NOISE_MODELS and condition_name
    the name of a condition in conditions.CONDITIONS. If on_step is given,
    it is called after every step as on_step(task, episode, step, record),
    all three counted from 0, with the StepRecord of the step. episodes and
    steps are whole numbers, 1 or larger. They are arguments because tests
    need short runs. The defaults are those of A4.6.

    All inputs are checked before the first step. The world must be a World
    with ten tasks and ten initial states. Returns nothing. The trackers and
    F1 get the records through on_step (f1.tracked_run).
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

    streams = run_streams(world.seed, regime_id(regime), cond.id)
    for task, (variables, x0) in enumerate(zip(world.tasks, world.initial_states)):
        state = State(world.graph, x0)
        visible = visible_pairs(variables)
        for episode in range(episodes):
            state.reset()  # A2.7
            for step in range(steps):
                level = cond.level_rule(streams.choices, visible, None)  # a
                pair = cond.pair_rule(streams.choices, visible, level, None)  # b
                value = draw_value(streams.values)  # c
                record = take_step(
                    state, visible, level, pair, value, regime, model, streams.noise
                )  # d
                if on_step is not None:
                    on_step(task, episode, step, record)
