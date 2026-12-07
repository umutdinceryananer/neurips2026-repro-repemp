"""Runs of the level rules with EnvEmp interventions (SPEC.md A16, A5.9, A8).

Run it with the Python of the project, from any folder, and name the regime:

    python scripts/level_rules.py flat

The regime is flat, R-coarse or R-fine. R-medium is refused for now
(ALLOWED_REGIMES). A refused call runs nothing and writes nothing, not even a
log.

It makes one run (f1.variant_run) for every condition of A16, every tracker
variant and every seed from 0 to 29, with the default noise model (A9.5) and
the budget of A4.6. Then it writes two files into results/, over older files
of the same name:

- level_rules_<regime>.csv has one line per condition, variant, seed and
  task, with all digits of the four task values (A8.7) and the number of
  coarse, medium and fine choices in the task.
- level_rules_<regime>.md has, for every condition and variant, the shares of
  the three levels over all choices, and the table values (A8.8) of F1 as the
  mean over the steps, with their two standard errors (A8.9). The same text
  is printed.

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
from repro_wu.f1 import TaskValues, table_values, variant_run  # noqa: E402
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

# R-medium is missing here. A run of an A16 condition in R-medium is the first
# run that produces a group 3 number (NOTES.md, tuning rule 4). A later step
# opens it, after the verdict rule is in NOTES.md.
ALLOWED_REGIMES = ("flat", "R-coarse", "R-fine")

# The conditions of the main comparison (A16).
NAMES = ("repemp-width+envemp", "repemp-half+envemp", "infogain+envemp", "random+envemp")

# The two splits (A4.1, A8.8). Tasks are counted from 0 here.
SPLITS = {"training": range(N_TRAINING_TASKS), "held-out": range(N_TRAINING_TASKS, N_TASKS)}


def check_regime(regime: str) -> str:
    """Return regime if the script accepts it, otherwise raise ValueError."""
    if regime not in ALLOWED_REGIMES:
        raise ValueError(
            f"the regime {regime!r} is refused. For now this script runs only"
            f" {', '.join(ALLOWED_REGIMES)}. R-medium follows once the verdict rule is in NOTES.md."
        )
    return regime


def regime_from(argv: list[str]) -> str:
    """The regime of the command line. SystemExit with a message if it is missing or refused."""
    if len(argv) != 1:
        raise SystemExit(f"usage: python scripts/level_rules.py REGIME, one of {', '.join(ALLOWED_REGIMES)}")
    try:
        return check_regime(argv[0])
    except ValueError as exc:
        raise SystemExit(str(exc)) from None


def settings(regime: str) -> dict:
    """The settings line of the log."""
    return {
        "regime": regime,
        "noise model": DEFAULT_NOISE_MODEL,
        "conditions": list(NAMES),
        "tracker variants": [variant_name(variant) for variant in VARIANTS],
        "runs": "one run per condition, tracker variant and seed (A5.9)",
        "episodes per task": EPISODES_PER_TASK,
        "steps per episode": STEPS_PER_EPISODE,
    }


def one_run(regime: str, name: str, variant, seed: int) -> tuple:
    """One run: its ten TaskValues, and for every task the number of choices of each level."""
    counts = [dict.fromkeys(LEVELS, 0) for _ in range(N_TASKS)]

    def count(task, episode, step, record):
        counts[task][record.level] += 1

    values = variant_run(
        make_world(seed), regime, DEFAULT_NOISE_MODEL, name, variant, on_step=count
    )
    return values, counts


def make_runs(regime: str) -> dict:
    """The result of one_run for every (condition name, variant, seed).

    Prints one line per condition and variant.
    """
    runs = {}
    for name in NAMES:
        for variant in VARIANTS:
            start = time.perf_counter()
            for seed in SEEDS:
                runs[(name, variant, seed)] = one_run(regime, name, variant, seed)
            seconds = time.perf_counter() - start
            print(f"{name} {variant_name(variant)}: {len(SEEDS)} runs in {seconds:.1f} seconds")
    return runs


def csv_text(regime: str, runs: dict) -> str:
    """The text of the .csv file: a header, then one line per condition, variant, seed and task."""
    lines = [",".join(("regime", "condition", "variant", "seed", "task", *TaskValues._fields, *LEVELS))]
    for (name, variant, seed), (values, counts) in runs.items():
        for t in range(N_TASKS):
            start = (regime, name, variant_name(variant), str(seed), str(t + 1))
            chosen = (str(counts[t][level]) for level in LEVELS)
            lines.append(",".join((*start, *map(repr, values[t]), *chosen)))
    return "\n".join(lines) + "\n"


def shares(runs: dict, name: str, variant) -> list[float]:
    """The shares of the three levels over all choices of a condition and variant."""
    totals = [
        sum(counts[level] for seed in SEEDS for counts in runs[(name, variant, seed)][1])
        for level in LEVELS
    ]
    return [total / sum(totals) for total in totals]


def f1_cell(runs: dict, name: str, variant, tasks: range) -> str:
    """The table value of mean_f1 over a split, with its two standard errors."""
    v = table_values(
        [(seed, runs[(name, variant, seed)][0][t].mean_f1) for seed in SEEDS for t in tasks]
    )
    return f"{v.mean:.4f} ({v.sem:.4f}, {v.seed_sem:.4f})"


def tables_text(regime: str, runs: dict) -> str:
    """The text of the .md file: what the numbers are, then one table."""
    lines = [
        f"# Level rules in the {regime} regime",
        "",
        "Made by scripts/level_rules.py. The conditions of SPEC.md A16, EnvEmp interventions,"
        f" seeds {SEEDS[0]} to {SEEDS[-1]}, noise model {DEFAULT_NOISE_MODEL},"
        f" {EPISODES_PER_TASK} episodes of {STEPS_PER_EPISODE} steps per task, one run per"
        " condition, tracker variant and seed (A5.9). The task values and the level counts are in"
        f" level_rules_{regime}.csv.",
        "",
        "coarse, medium and fine are the shares of the levels over all choices. The last two"
        " columns give F1 as the mean over the steps of a task, then over the tasks of the split"
        " and the seeds (A8.7, A8.8), with two standard errors in brackets (A8.9). The first is"
        " taken over the task values, the second over the means of the seeds.",
        "",
        f"| {'condition':<19} | {'variant':<11} | " + " | ".join(f"{level:<6}" for level in LEVELS)
        + " | " + " | ".join(f"{'F1, ' + split:<23}" for split in SPLITS) + " |",
        "|---" * (2 + len(LEVELS) + len(SPLITS)) + "|",
    ]
    for name in NAMES:
        for variant in VARIANTS:
            cells = [f"{share:.4f}" for share in shares(runs, name, variant)]
            cells += [f1_cell(runs, name, variant, tasks) for tasks in SPLITS.values()]
            lines.append(f"| {name:<19} | {variant_name(variant):<11} | {' | '.join(cells)} |")
    return "\n".join(lines) + "\n"


def main(regime: str) -> dict:
    """Make the runs, write the two files and print the table. Returns the runs."""
    regime = check_regime(regime)
    runs = make_runs(regime)
    tables = tables_text(regime, runs)
    directory = REPO / "results"
    directory.mkdir(exist_ok=True)
    for ending, text in (("csv", csv_text(regime, runs)), ("md", tables)):
        path = directory / f"level_rules_{regime}.{ending}"
        path.write_text(text, encoding="ascii", newline="\n")
    print(tables, end="")
    return runs


if __name__ == "__main__":
    chosen = regime_from(sys.argv[1:])
    _, log = run_logged(
        f"level_rules_{chosen}".lower(),
        lambda: main(chosen),
        seeds=SEEDS,
        settings=settings(chosen),
    )
    print(f"log: logs/{log.name}")
