"""Tracked runs of the three fixed-level conditions (SPEC.md A5.9, A8, A12, P24).

Run it with the Python of the project, from any folder, and name the regime:

    python scripts/fixed_levels.py flat

For now it accepts only the flat regime (ALLOWED_REGIMES). A refused call
runs nothing and writes nothing, not even a log.

It makes one tracked run for every fixed-level condition and every seed from
0 to 29, with the default noise model (A9.5) and the budget of A4.6. Each run
feeds all six tracker variants (A5.9). Then it writes two files into
results/, over older files of the same name:

- fixed_levels_<regime>.csv has one line per level, seed, task and variant,
  with all digits of the four task values (A8.7).
- fixed_levels_<regime>.md has the table values (A8.8) with their two
  standard errors (A8.9). The same text is printed.

Everything it prints goes through run_logged into a new log under logs/
(CLAUDE.md rule 8).
"""

import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent

# The package is not installed, so the script takes it from src/ of the repo.
sys.path.insert(0, str(REPO / "src"))

from repro_wu.beliefs import VARIANTS, variant_name  # noqa: E402
from repro_wu.f1 import TaskValues, table_values, tracked_run  # noqa: E402
from repro_wu.levels import LEVELS  # noqa: E402
from repro_wu.readings import DEFAULT_NOISE_MODEL  # noqa: E402
from repro_wu.runlog import run_logged  # noqa: E402
from repro_wu.tasks import (  # noqa: E402
    EPISODES_PER_TASK,
    N_TASKS,
    N_TRAINING_TASKS,
    STEPS_PER_EPISODE,
)
from repro_wu.world import SEEDS, make_world  # noqa: E402

# The regimes that the script accepts. This guard is lifted once the gates are
# in NOTES.md. Before that, no learned edge and no F1 is computed from a run
# in another regime.
ALLOWED_REGIMES = ("flat",)

# The three groups of tasks of A8.8. Tasks are counted from 0 here.
GROUPS = {
    "training": range(N_TRAINING_TASKS),
    "held-out": range(N_TRAINING_TASKS, N_TASKS),
    "all ten": range(N_TASKS),
}

# The four blocks of the .md file: a field of TaskValues and its heading.
BLOCKS = {
    "mean_f1": "F1, mean over the steps of a task",
    "mean_f1z": "F1z, mean over the steps of a task",
    "last_f1": "F1 after the last step of a task",
    "last_f1z": "F1z after the last step of a task",
}


def check_regime(regime: str) -> str:
    """Return regime if the script accepts it, otherwise raise ValueError."""
    if regime not in ALLOWED_REGIMES:
        raise ValueError(
            f"the regime {regime!r} is refused. For now this script runs only the flat regime."
            " The other regimes follow once the gates are in NOTES.md."
        )
    return regime


def regime_from(argv: list[str]) -> str:
    """The regime of the command line. SystemExit with a message if it is missing or refused."""
    if len(argv) != 1:
        raise SystemExit("usage: python scripts/fixed_levels.py flat")
    try:
        return check_regime(argv[0])
    except ValueError as exc:
        raise SystemExit(str(exc)) from None


def settings(regime: str) -> dict:
    """The settings line of the log."""
    return {
        "regime": regime,
        "noise model": DEFAULT_NOISE_MODEL,
        "conditions": [f"fixed-{level}" for level in LEVELS],
        "tracker variants": [variant_name(variant) for variant in VARIANTS],
        "runs": "one run per condition and seed, which feeds all tracker variants (A5.9)",
        "episodes per task": EPISODES_PER_TASK,
        "steps per episode": STEPS_PER_EPISODE,
    }


def make_runs(regime: str) -> dict:
    """The result of tracked_run for every (level, seed). Prints one line per level."""
    values = {}
    for level in LEVELS:
        start = time.perf_counter()
        for seed in SEEDS:
            values[(level, seed)] = tracked_run(
                make_world(seed), regime, DEFAULT_NOISE_MODEL, f"fixed-{level}"
            )
        print(f"fixed-{level}: {len(SEEDS)} runs in {time.perf_counter() - start:.1f} seconds")
    return values


def csv_text(regime: str, values: dict) -> str:
    """The text of the .csv file: a header line, then one line per level, seed, task and variant."""
    lines = [",".join(("regime", "level", "seed", "task", "variant", *TaskValues._fields))]
    for level in LEVELS:
        for seed in SEEDS:
            for t, task in enumerate(values[(level, seed)]):
                for variant, numbers in zip(VARIANTS, task, strict=True):
                    start = (regime, level, str(seed), str(t + 1), variant_name(variant))
                    lines.append(",".join((*start, *map(repr, numbers))))
    return "\n".join(lines) + "\n"


def cell(values: dict, level: str, k: int, field: str, tasks: range) -> str:
    """A table value with its two standard errors, for VARIANTS[k], a field and a group of tasks."""
    v = table_values(
        [(seed, getattr(values[(level, seed)][t][k], field)) for seed in SEEDS for t in tasks]
    )
    return f"{v.mean:.4f} ({v.sem:.4f}, {v.seed_sem:.4f})"


def tables_text(regime: str, values: dict) -> str:
    """The text of the .md file: what the numbers are, then the four blocks."""
    lines = [
        f"# Fixed levels in the {regime} regime",
        "",
        "Made by scripts/fixed_levels.py. Fixed level, uniform random interventions,"
        f" seeds {SEEDS[0]} to {SEEDS[-1]}, noise model {DEFAULT_NOISE_MODEL},"
        f" {EPISODES_PER_TASK} episodes of {STEPS_PER_EPISODE} steps per task. One run per level"
        " and seed feeds all six tracker variants (SPEC.md A5.9). The task values are in"
        f" fixed_levels_{regime}.csv.",
        "",
        "A cell is the mean of the task values, with two standard errors in brackets (SPEC.md"
        " A8.8, A8.9). The first is taken over the task values, the second over the means of"
        " the seeds. When there is no true edge and no learned edge, F1 is 1 and F1z is 0"
        " (A8.5).",
    ]
    for field, heading in BLOCKS.items():
        lines += [
            "",
            f"## {heading}",
            "",
            f"| {'variant':<11} | {'level':<6} | " + " | ".join(f"{g:<23}" for g in GROUPS) + " |",
            "|---" * (2 + len(GROUPS)) + "|",
        ]
        for k, variant in enumerate(VARIANTS):
            for level in LEVELS:
                cells = [cell(values, level, k, field, tasks) for tasks in GROUPS.values()]
                lines.append(f"| {variant_name(variant):<11} | {level:<6} | {' | '.join(cells)} |")
    return "\n".join(lines) + "\n"


def main(regime: str) -> dict:
    """Make the runs, write the two files and print the tables. Returns the task values."""
    regime = check_regime(regime)
    values = make_runs(regime)
    tables = tables_text(regime, values)
    directory = REPO / "results"
    directory.mkdir(exist_ok=True)
    for ending, text in (("csv", csv_text(regime, values)), ("md", tables)):
        path = directory / f"fixed_levels_{regime}.{ending}"
        path.write_text(text, encoding="ascii", newline="\n")
    print(tables, end="")
    return values


if __name__ == "__main__":
    chosen = regime_from(sys.argv[1:])
    _, log = run_logged(
        f"fixed_levels_{chosen}".lower(),
        lambda: main(chosen),
        seeds=SEEDS,
        settings=settings(chosen),
    )
    print(f"log: logs/{log.name}")
