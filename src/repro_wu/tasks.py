"""Task generator of SPEC.md A4, items 1 to 5.

A task is a tuple of variable indices, sorted from small to large. The order
inside a task has no meaning. In the code, task t + 1 has the index t, so
tasks[0] is task 1.

Draws. make_tasks takes the tasks stream of world_streams (A10.3). For every
seed it makes these eleven draws, all of them and in this order (A10.3):

a. sizes = rng.integers(4, 8, size=10). sizes[t] is the size of task t + 1
   (A4.2).
b. Ten times perm = rng.permutation(10), one for each task, in task order.

Task 1 is the first sizes[0] variables of its perm (A4.3). A later task takes
the first keep variables of its perm that are in the task before it, and the
first new variables of its perm that are outside the task before it, with
keep and new from keep_and_new (A4.4). A change of this order changes the
worlds, so it needs its own commit and new world files (A10.3).
"""

import numpy as np

from repro_wu.graph import N_VARIABLES, PROPERTIES, pair_index

# 10 tasks per seed, always run in this order. The first 5 are the training
# split, the last 5 the held-out split (P10, A4.1).
N_TASKS = 10
N_TRAINING_TASKS = 5
N_HELD_OUT_TASKS = 5

# The sizes a task can have, drawn uniformly (P10, A4.2).
TASK_SIZES = (4, 5, 6, 7)

# 10 episodes of 100 steps per task (P11, A4.6).
EPISODES_PER_TASK = 10
STEPS_PER_EPISODE = 100


def keep_and_new(previous_size: int, size: int) -> tuple[int, int]:
    """The numbers keep and new of A4.4, for a task of size after one of previous_size.

    keep = previous_size // 2 and new = min(size - keep, 10 - previous_size).
    If size - keep is larger than new, keep = size - new. Both sizes must be
    task sizes (A4.2), else TypeError or ValueError.
    """
    for name, value in (("previous_size", previous_size), ("size", size)):
        # bool is a subclass of int, so it must be refused by name.
        if isinstance(value, bool) or not isinstance(value, (int, np.integer)):
            raise TypeError(f"{name} must be a whole number, got {type(value).__name__}")
        if value not in TASK_SIZES:
            raise ValueError(f"{name} must be one of {TASK_SIZES}, got {value}")
    previous_size, size = int(previous_size), int(size)
    keep = previous_size // 2
    new = min(size - keep, N_VARIABLES - previous_size)
    if size - keep > new:
        keep = size - new
    return keep, new


def visible_pairs(task) -> tuple[int, ...]:
    """Pair indices of a task, sorted from small to large.

    All three properties of a visible variable are visible (A4.5). Raises
    TypeError or ValueError if an entry is not a variable index from 0 to 9,
    and ValueError if a variable is in the task twice or the task is not
    sorted.
    """
    task = tuple(task)
    # pair_index checks that every entry is a variable index from 0 to 9.
    pairs = [pair_index(v, p) for v in task for p in PROPERTIES]
    if len(set(task)) != len(task):
        raise ValueError(f"task {task} holds a variable twice")
    if list(task) != sorted(task):
        raise ValueError(f"task {task} is not sorted from small to large")
    return tuple(sorted(pairs))


def make_tasks(rng: np.random.Generator) -> tuple[tuple[int, ...], ...]:
    """Draw the ten tasks of a seed from the tasks stream of world_streams (A4, A10.3).

    The draws and their order are written in the module docstring. rng must
    be a numpy Generator, as for make_graph (CLAUDE.md rule 6).
    """
    if not isinstance(rng, np.random.Generator):
        raise TypeError(f"rng must be a numpy Generator, got {type(rng).__name__}")
    # a. rng.integers(4, 8, size=10)
    sizes = rng.integers(min(TASK_SIZES), max(TASK_SIZES) + 1, size=N_TASKS)
    # b. one permutation per task, in task order
    perms = [rng.permutation(N_VARIABLES) for _ in range(N_TASKS)]
    tasks = []
    for t in range(N_TASKS):
        size = int(sizes[t])
        perm = [int(v) for v in perms[t]]
        if t == 0:
            chosen = perm[:size]
        else:
            before = set(tasks[-1])
            keep, new = keep_and_new(len(before), size)
            kept = [v for v in perm if v in before][:keep]
            added = [v for v in perm if v not in before][:new]
            chosen = kept + added
        tasks.append(tuple(sorted(chosen)))
    return tuple(tasks)
