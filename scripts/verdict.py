"""Apply the verdict rule to the main comparison (NOTES.md, section "Verdict rule").

Run it with the Python of the project, from any folder:

    python scripts/verdict.py

It makes no run. It reads results/level_rules_R-medium.csv and the four files
results/fixed_levels_<regime>.csv, from which gate G2 is computed again
(gates.py). It computes what the section "Verdict rule" lists: the main
analysis, the criteria of the 12 combinations, the verdict, the side views and
the numbers of the paper. The text is printed and written to
results/verdict.md, over an older one. The same numbers go into results.json
in the project root, for programs. Its fields "hardware" and "runtime_min"
come from results/run_info.json, which reproduce.py writes, and are null if
that file is missing.

If a file is missing or not complete, it gives no verdict and writes nothing:
it stops with an error, which run_logged writes into the log (NOTES.md
"Verdict rule", Failures). Everything goes through run_logged into a new log
under logs/ (CLAUDE.md rule 8).
"""

import json
import sys
from pathlib import Path
from typing import NamedTuple

REPO = Path(__file__).resolve().parent.parent

# The package is not installed, so the script takes it from src/ of the repo.
sys.path.insert(0, str(REPO / "src"))

from repro_wu.beliefs import VARIANTS, variant_name  # noqa: E402
from repro_wu.f1 import TableValue, table_values  # noqa: E402
from repro_wu.gates import read_cells  # noqa: E402
from repro_wu.regimes import REGIMES  # noqa: E402
from repro_wu.runlog import run_logged  # noqa: E402
from repro_wu.tasks import N_TASKS, N_TRAINING_TASKS  # noqa: E402
from repro_wu.verdict import (  # noqa: E402
    AUTHORS_CONFIRM_A5_A6,
    GAP_FLOOR,
    INFOGAIN,
    MEDIUM_FLOOR,
    NAMED_DEVIATION,
    PAPER_F1,
    PAPER_GAP,
    PAPER_MEDIUM,
    RANDOM,
    REPEMP,
    SEM_FACTOR,
    Combination,
    combined_sem,
    criterion_a,
    criterion_b,
    g2_results,
    paired_test,
    read_runs,
    relative_deviation,
    verdict,
)
from repro_wu.world import SEEDS  # noqa: E402

SETTINGS = {
    "source": "results/level_rules_R-medium.csv and results/fixed_levels_<regime>.csv of the four regimes",
    "rule": 'NOTES.md, section "Verdict rule"',
    "authors confirm A5 and A6": AUTHORS_CONFIRM_A5_A6,
}

NAMES = [variant_name(variant) for variant in VARIANTS]

# The two splits, with tasks counted from 1 as in the .csv files (A4.1).
SPLITS = {
    "training": range(1, N_TRAINING_TASKS + 1),
    "held-out": range(N_TRAINING_TASKS + 1, N_TASKS + 1),
}

# The four conditions of A16 as they are named in the tables.
CONDITIONS = (*REPEMP.values(), INFOGAIN, RANDOM)


def read_inputs() -> tuple[dict, dict]:
    """The runs of R-medium and whether each variant passed G2. ValueError if a file is missing."""
    results = REPO / "results"
    path = results / "level_rules_R-medium.csv"
    if not path.exists():
        raise ValueError("results/level_rules_R-medium.csv is missing, so there is no verdict")
    runs = read_runs(path.read_text(encoding="ascii"), "R-medium")
    cells = {}
    for regime in REGIMES:
        path = results / f"fixed_levels_{regime}.csv"
        if not path.exists():
            raise ValueError(f"results/fixed_levels_{regime}.csv is missing, so there is no verdict")
        cells[regime] = read_cells(path.read_text(encoding="ascii"), regime)
    return runs, g2_results(cells)


def value(runs: dict, condition: str, name: str, split: str = "held-out", field: str = "mean_f1") -> TableValue:
    """The table value of a split, with its two SEMs (A8.8, A8.9)."""
    return table_values(
        [(seed, getattr(runs[(condition, name, seed, task)].values, field))
         for seed in SEEDS for task in SPLITS[split]]
    )


def medium_share(runs: dict, condition: str, name: str) -> float:
    """The share of medium among all level choices of the 30 seeds and the ten tasks."""
    counts = [runs[(condition, name, seed, task)].counts
              for seed in SEEDS for task in range(1, N_TASKS + 1)]
    return sum(c["medium"] for c in counts) / sum(sum(c.values()) for c in counts)


def table(header: list[str], rows: list[list[str]]) -> list[str]:
    """An empty line and the lines of a Markdown table with padded columns."""
    widths = [max(map(len, column)) for column in zip(header, *rows, strict=True)]
    lines = [
        "| " + " | ".join(text.ljust(w) for text, w in zip(row, widths, strict=True)) + " |"
        for row in (header, *rows)
    ]
    return ["", lines[0], "|" + "---|" * len(header), *lines[1:]]


def yes(holds: bool) -> str:
    return "yes" if holds else "no"


def f(x: float) -> str:
    return f"{x:.4f}"


def in_sems(gap: float, sem: float) -> str:
    """gap in units of sem, or "-" if sem is 0."""
    return f"{gap / sem:.2f}" if sem > 0 else "-"


def deviation(ours: float, paper: float) -> str:
    """ours with its relative deviation from the paper, marked when it is named."""
    r = relative_deviation(ours, paper)
    return f"{ours:.4f} ({r:+.1%}{', named' if abs(r) > NAMED_DEVIATION else ''})"


class Analysis(NamedTuple):
    """The main analysis: held-out table values, shares of medium, criteria and the verdict."""

    held: dict
    share: dict
    combos: list
    criteria: dict
    result: str


def analyse(runs: dict, g2: dict) -> Analysis:
    """The numbers that results/verdict.md and results.json both come from."""
    held = {(c, n): value(runs, c, n) for c in CONDITIONS for n in NAMES}
    share = {(c, n): medium_share(runs, c, n) for c in CONDITIONS for n in NAMES}
    combos = [(reading, name) for reading in REPEMP for name in NAMES]
    criteria = {}
    for reading, name in combos:
        rep, info = held[(REPEMP[reading], name)], held[(INFOGAIN, name)]
        d = rep.mean - info.mean
        criteria[(reading, name)] = Combination(
            criterion_a(d, rep.sem, info.sem), criterion_b(share[(REPEMP[reading], name)]), g2[name]
        )
    return Analysis(held, share, combos, criteria, verdict(criteria.values(), AUTHORS_CONFIRM_A5_A6))


# One sentence with criteria (a) and (b), for results.json.
TOLERANCE = (
    f"The claim holds for a combination when RepEmp beats InfoGain on held-out F1 by at least"
    f" {SEM_FACTOR} combined SEMs and by at least {GAP_FLOOR}, half of the reported gap"
    f" (criterion a), and RepEmp chooses medium in more than {MEDIUM_FLOOR:.0%} of its choices"
    ' (criterion b); see NOTES.md, section "Verdict rule".'
)


def read_run_info() -> dict | None:
    """The content of results/run_info.json, or None if the file is missing."""
    path = REPO / "results" / "run_info.json"
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="ascii"))


def results_data(runs: dict, g2: dict, info: dict | None) -> dict:
    """The content of results.json, from the same numbers as results/verdict.md."""
    a = analyse(runs, g2)
    measured = []
    for reading, name in a.combos:
        rep, inf, rnd = (a.held[(c, name)] for c in (REPEMP[reading], INFOGAIN, RANDOM))
        c = a.criteria[(reading, name)]
        measured.append({
            "reading": reading,
            "variant": name,
            "f1_repemp": rep.mean,
            "sem_repemp": rep.sem,
            "f1_infogain": inf.mean,
            "sem_infogain": inf.sem,
            "f1_random": rnd.mean,
            "gap": rep.mean - inf.mean,
            "medium_share": a.share[(REPEMP[reading], name)],
            "criterion_a": c.a,
            "criterion_b": c.b,
            "criterion_c": c.c,
            "claim_holds": c.claim_holds,
        })
    return {
        "claim_id": "2609.02322/table-2",
        "verdict": a.result,
        "entrypoint": "reproduce.py",
        "hardware": None if info is None else f"CPU only, {info['logical_cores']} logical cores, {info['os']}",
        "runtime_min": None if info is None else info["wall_time_min"],
        "reported": {
            "f1_repemp": PAPER_F1["repemp"],
            "f1_infogain": PAPER_F1["infogain"],
            "f1_random": PAPER_F1["random"],
            "gap": PAPER_GAP,
            "medium_share": PAPER_MEDIUM,
        },
        "measured": measured,
        "tolerance": TOLERANCE,
    }


def report_text(runs: dict, g2: dict) -> str:
    """The text of results/verdict.md."""
    held, share, combos, criteria, result = analyse(runs, g2)

    lines = [
        "# Main comparison in R-medium",
        "",
        "Made by scripts/verdict.py from level_rules_R-medium.csv and fixed_levels_<regime>.csv of"
        ' the four regimes. The rule is NOTES.md, section "Verdict rule". F1 is the mean over the'
        " steps of a task (SPEC.md A8.7), then over the tasks of the split and the 30 seeds (A8.8)."
        " A SEM is taken over the 150 seed-task instances, with n - 1 (A8.9), where a table does"
        " not say otherwise.",
        "",
        "## Main analysis",
        *table(["condition", "variant", "F1, held-out", "SEM", "share of medium"],
               [[c, n, f(held[(c, n)].mean), f(held[(c, n)].sem), f(share[(c, n)])]
                for c in CONDITIONS for n in NAMES]),
        "",
        "## Criteria",
        "",
        f"- (a) d = F1(RepEmp) - F1(InfoGain), held-out. (a) holds when d >= {SEM_FACTOR} x the"
        f" combined SEM and d >= {GAP_FLOOR}.",
        f"- (b) The share of medium of RepEmp is above {MEDIUM_FLOOR}.",
        "- (c) The variant passed gate G2.",
        "- The claim holds in our runs for a combination when (a) and (b) hold.",
    ]
    rows = []
    for reading, name in combos:
        rep, info = held[(REPEMP[reading], name)], held[(INFOGAIN, name)]
        c = criteria[(reading, name)]
        rows.append([reading, name, f(rep.mean), f(info.mean), f(rep.mean - info.mean),
                     f(SEM_FACTOR * combined_sem(rep.sem, info.sem)), yes(c.a),
                     f(share[(REPEMP[reading], name)]), yes(c.b), yes(c.c), yes(c.claim_holds)])
    lines += table(["reading", "variant", "F1 RepEmp", "F1 InfoGain", "d", f"{SEM_FACTOR} x combined SEM",
                    "(a)", "share of medium", "(b)", "(c)", "claim holds"], rows)
    lines += ["", "Combinations for which the claim holds, by reading and noise knowledge."]
    lines += table(
        ["reading", "noise-aware", "noise-blind"],
        [[reading, *(f"{sum(criteria[(reading, n)].claim_holds for n in NAMES if n.endswith(k))} of 3"
                     for k in ("aware", "blind"))] for reading in REPEMP],
    )
    passed = [n for n in NAMES if g2[n]]
    fails = sum(not c.claim_holds for c in criteria.values())
    lines += [
        "",
        "## Verdict",
        "",
        f"Verdict: {result}.",
        "",
        f"- verified needs (a), (b) and (c) for every combination whose variant passed G2, and at"
        f" least one such combination. Variants that passed G2: {', '.join(passed) or 'none'}.",
        f"- falsified needs (a) or (b) to fail in all 12 combinations, and an answer of the authors"
        f" that confirms A5 and A6. (a) or (b) fails in {fails} of 12. An answer of the authors:"
        f" {'yes' if AUTHORS_CONFIRM_A5_A6 else 'none'}.",
        "",
        "## Side views",
        "",
        "They do not change the verdict.",
        "",
        "### (a) with the last step as task value, and with F1z",
    ]
    rows = []
    for reading, name in combos:
        row = [reading, name]
        for field in ("last_f1", "mean_f1z"):
            rep = value(runs, REPEMP[reading], name, field=field)
            info = value(runs, INFOGAIN, name, field=field)
            d = rep.mean - info.mean
            row += [f(d), f(SEM_FACTOR * combined_sem(rep.sem, info.sem)), yes(criterion_a(d, rep.sem, info.sem))]
        rows.append(row)
    lines += table(["reading", "variant", "d, last step", f"{SEM_FACTOR} x combined SEM", "(a)",
                    "d, F1z", f"{SEM_FACTOR} x combined SEM", "(a)"], rows)
    lines += ["", "### RepEmp against random"]
    rows = []
    for reading, name in combos:
        rep, rnd = held[(REPEMP[reading], name)], held[(RANDOM, name)]
        gap = rep.mean - rnd.mean
        rows.append([reading, name, f(rep.mean), f(rnd.mean), f(gap), in_sems(gap, combined_sem(rep.sem, rnd.sem))])
    lines += table(["reading", "variant", "F1 RepEmp", "F1 random", "gap", "gap in combined SEMs"], rows)
    lines += ["", "### InfoGain against random", "",
              "They choose levels with the same distribution (A14.4), so their gap is chance."]
    rows = []
    for name in NAMES:
        info, rnd = held[(INFOGAIN, name)], held[(RANDOM, name)]
        gap = info.mean - rnd.mean
        rows.append([name, f(info.mean), f(rnd.mean), f(gap), in_sems(gap, combined_sem(info.sem, rnd.sem))])
    lines += table(["variant", "F1 InfoGain", "F1 random", "gap", "gap in combined SEMs"], rows)
    lines += ["", "### Paired test per seed, RepEmp against InfoGain", "",
              "For each seed, the mean of its five held-out task values for each condition, and"
              " their difference. Then the mean of the 30 differences, its SEM with n - 1, and"
              " t = mean / SEM."]
    rows = []
    for reading, name in combos:
        by_seed = {
            condition: {seed: [runs[(condition, name, seed, t)].values.mean_f1 for t in SPLITS["held-out"]]
                        for seed in SEEDS}
            for condition in (REPEMP[reading], INFOGAIN)
        }
        test = paired_test(by_seed[REPEMP[reading]], by_seed[INFOGAIN])
        rows.append([reading, name, f(test.mean), f(test.sem), f"{test.t:.2f}"])
    lines += table(["reading", "variant", "mean of the differences", "SEM", "t"], rows)
    for split in ("held-out", "training"):
        lines += ["", f"### {split.capitalize()} tasks, with the SEM over the 30 per-seed means"]
        rows = []
        for c in CONDITIONS:
            for n in NAMES:
                v = value(runs, c, n, split=split)
                rows.append([c, n, f(v.mean), f(v.sem), f(v.seed_sem)])
        lines += table(["condition", "variant", f"F1, {split}", "SEM over 150", "SEM over 30 seed means"], rows)
    lines += [
        "",
        "## Numbers of the paper",
        "",
        "Ours next to the paper, with the relative deviation (ours - paper) / paper. A deviation"
        f" above {NAMED_DEVIATION:.0%} is marked \"named\". It does not change the verdict.",
    ]
    rows = []
    for reading, name in combos:
        rep, info, rnd = (held[(c, name)].mean for c in (REPEMP[reading], INFOGAIN, RANDOM))
        rows.append([reading, name, deviation(rep, PAPER_F1["repemp"]), deviation(info, PAPER_F1["infogain"]),
                     deviation(rnd, PAPER_F1["random"]), deviation(rep - info, PAPER_GAP),
                     deviation(share[(REPEMP[reading], name)], PAPER_MEDIUM)])
    lines += table(["reading", "variant", f"F1 RepEmp ({PAPER_F1['repemp']})", f"F1 InfoGain ({PAPER_F1['infogain']})",
                    f"F1 random ({PAPER_F1['random']})", f"gap ({PAPER_GAP})", f"share of medium ({PAPER_MEDIUM})"],
                   rows)
    return "\n".join(lines) + "\n"


def main() -> str:
    """Read the files, write results/verdict.md and results.json, and print the first. Returns its text."""
    runs, g2 = read_inputs()
    text = report_text(runs, g2)
    data = json.dumps(results_data(runs, g2, read_run_info()), indent=2) + "\n"
    (REPO / "results" / "verdict.md").write_text(text, encoding="ascii", newline="\n")
    (REPO / "results.json").write_text(data, encoding="ascii", newline="\n")
    print(text, end="")
    return text


if __name__ == "__main__":
    _, log = run_logged("verdict", main, seeds=SEEDS, settings=SETTINGS)
    print(f"log: logs/{log.name}")
