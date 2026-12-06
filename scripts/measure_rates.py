"""Measure the rates of A5.5 and make the check count of A5.8 (SPEC.md A5.5, A5.8, A10.9).

Run it with the Python of the project, from any folder:

    python scripts/measure_rates.py

It measures the twelve cells of A5.5, the six cells of rates.CELLS for each
noise model, on the measurement worlds of the seeds 1000 to 1039, with the
budget of A4.6. On the same worlds it makes the check count of A5.8. It is
the only code that uses these worlds (A10.9).

It prints one line per cell with the four counts, d and f, and whether the
counts are the same as those in rates.COUNTS, then one line for the check
count with its share. Everything goes through run_logged into a new log
under logs/ (CLAUDE.md rule 8). The script never writes COUNTS. COUNTS is
filled from the log of a run.
"""

import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent

# The package is not installed, so the script takes it from src/ of the repo.
sys.path.insert(0, str(REPO / "src"))

from repro_wu.rates import CELLS, COUNTS, effect_count, measure_cell  # noqa: E402
from repro_wu.readings import NOISE_MODELS  # noqa: E402
from repro_wu.runlog import run_logged  # noqa: E402
from repro_wu.tasks import EPISODES_PER_TASK, STEPS_PER_EPISODE  # noqa: E402

# The measurement worlds (A5.5, A10.9).
SEEDS = range(1000, 1040)

SETTINGS = {
    "noise models": list(NOISE_MODELS),
    "cells (level, noise, regime)": [
        [level, noise, regime] for (level, noise), regime in CELLS.items()
    ],
    "runs": "one plain run per cell and seed, fixed-level condition of the level, "
    "uniform random pairs (A5.5, A12)",
    "episodes per task": EPISODES_PER_TASK,
    "steps per episode": STEPS_PER_EPISODE,
    "check count": "A5.8, every task of every seed",
}

HEADER = (
    f"{'model':<11} {'level':<6} {'noise':>5} {'regime':<8} |"
    f" {'changes d':>9} {'cases d':>8} | {'changes f':>9} {'cases f':>8} |"
    f" {'d':<20} {'f':<22} | {'COUNTS':<13} | {'seconds':>7}"
)


def ratio(a: int, b: int) -> str:
    """a / b with all its digits, or "n/a" if b is 0."""
    return repr(a / b) if b else "n/a"


def compared(model: str, level: str, noise: float, counts) -> str:
    """'same' or 'different' against COUNTS, or 'not in COUNTS'."""
    known = COUNTS.get((model, level, noise))
    if known is None:
        return "not in COUNTS"
    return "same" if tuple(known) == tuple(counts) else "different"


def main() -> dict:
    """Measure every cell, make the check count, print both. Returns the results."""
    print("Rates of A5.5 and the check count of A5.8 on the measurement worlds (A10.9).")
    print(
        f"Seeds {SEEDS.start} to {SEEDS.stop - 1}, {EPISODES_PER_TASK} episodes of"
        f" {STEPS_PER_EPISODE} steps per task."
    )
    if not COUNTS:
        print("COUNTS in src/repro_wu/rates.py is empty, so no cell can be compared with it.")
    print(HEADER)
    counts_of = {}
    same = 0
    for model in NOISE_MODELS:
        for (level, noise), regime in CELLS.items():
            start = time.perf_counter()
            counts = measure_cell(model, level, noise, SEEDS, EPISODES_PER_TASK, STEPS_PER_EPISODE)
            seconds = time.perf_counter() - start
            verdict = compared(model, level, noise, counts)
            same += verdict == "same"
            counts_of[(model, level, noise)] = counts
            print(
                f"{model:<11} {level:<6} {noise:>5} {regime:<8} |"
                f" {counts.changes_d:>9} {counts.cases_d:>8} |"
                f" {counts.changes_f:>9} {counts.cases_f:>8} |"
                f" {ratio(counts.changes_d, counts.cases_d):<20}"
                f" {ratio(counts.changes_f, counts.cases_f):<22} |"
                f" {verdict:<13} | {seconds:>7.1f}"
            )
    effects, candidates = effect_count(SEEDS)
    print(
        f"Check count of A5.8: effects {effects}, candidates {candidates},"
        f" share {ratio(effects, candidates)}. The start belief stays at the fixed .019."
    )
    if COUNTS:
        print(f"COUNTS: {same} of {len(counts_of)} cells the same.")
    return {"counts": counts_of, "effects": effects, "candidates": candidates}


if __name__ == "__main__":
    _, log = run_logged("measure_rates", main, seeds=SEEDS, settings=SETTINGS)
    print(f"log: logs/{log.name}")
