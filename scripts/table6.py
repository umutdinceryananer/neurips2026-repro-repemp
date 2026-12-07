"""Compare the fixed-level runs with Table 6 and apply the gates (NOTES.md, "Gates").

Run it with the Python of the project, from any folder:

    python scripts/table6.py

It makes no run of the environment. It reads results/fixed_levels_<regime>.csv
of every regime whose file exists. The flat file is needed. If another file
is missing, the script gives the part of gate G1 and names the files that are
missing for gate G2. With all four files it gives both gates, all cells of
the four regimes, and the high-noise cells under every reading.

The tables are printed and written to results/table6.md, over an older one.
Everything goes through run_logged into a new log under logs/ (CLAUDE.md
rule 8).
"""

import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent

# The package is not installed, so the script takes it from src/ of the repo.
sys.path.insert(0, str(REPO / "src"))

from repro_wu.gates import (  # noqa: E402
    G1_LIMIT,
    G2_LIMIT,
    HIGH_NOISE,
    NAMES,
    PAPER_HIGH,
    PAPER_LOW,
    READINGS,
    g1,
    g2,
    high_cell,
    read_cells,
)
from repro_wu.levels import LEVELS  # noqa: E402
from repro_wu.regimes import REGIMES, noise_sd  # noqa: E402
from repro_wu.runlog import run_logged  # noqa: E402
from repro_wu.world import SEEDS  # noqa: E402

SETTINGS = {
    "source": "results/fixed_levels_<regime>.csv of every regime whose file exists",
    "G1 limit": G1_LIMIT,
    "G2 limit": G2_LIMIT,
    "readings": [", ".join(reading) for reading in READINGS],
}

# The names of the three high-noise cells, such as "coarse at 2.0".
HIGH_NAMES = [f"{level} at {HIGH_NOISE[level]}" for level in LEVELS]


def file_name(regime: str) -> str:
    """The name of the .csv file of a regime in results/."""
    return f"fixed_levels_{regime}.csv"


def read_files() -> dict:
    """The result of read_cells for every regime whose file exists."""
    cells = {}
    for regime in REGIMES:
        path = REPO / "results" / file_name(regime)
        if path.exists():
            cells[regime] = read_cells(path.read_text(encoding="ascii"), regime)
    if "flat" not in cells:
        raise ValueError(f"results/{file_name('flat')} is missing, and gate G1 needs it")
    return cells


def table(header: list[str], rows: list[list[str]]) -> list[str]:
    """An empty line and the lines of a Markdown table with padded columns."""
    widths = [max(map(len, column)) for column in zip(header, *rows, strict=True)]
    lines = [
        "| " + " | ".join(text.ljust(w) for text, w in zip(row, widths, strict=True)) + " |"
        for row in (header, *rows)
    ]
    return ["", lines[0], "|" + "---|" * len(header), *lines[1:]]


def shown(numbers: dict, digits: int = 4) -> list[str]:
    """The numbers of the three levels as text."""
    return [f"{numbers[level]:.{digits}f}" for level in LEVELS]


def word(passes: bool) -> str:
    return "passes" if passes else "fails"


def reading_text(reading) -> str:
    return "none" if reading is None else ", ".join(reading)


def g1_lines(flat: dict, results: dict) -> list[str]:
    """Gate G1. flat is the result of read_cells for flat, results[name] that of g1."""
    rows = [["paper", "", "", *shown(PAPER_LOW, 3), "", ""]]
    for name in NAMES:
        for reading in READINGS:
            gap = results[name].gaps[reading]
            rows.append(
                [name, *reading, *shown(flat[(name, reading)]), f"{gap:.4f}", word(gap <= G1_LIMIT)]
            )
    readings = [
        [name, reading_text(results[name].reading), word(results[name].reading is not None)]
        for name in NAMES
    ]
    return [
        "",
        "## Gate G1, low-noise cells in the flat regime",
        "",
        f"A reading passes when its three cells are all within {G1_LIMIT:.2f} of the paper.",
        *table(["variant", "tasks", "score", *LEVELS, "worst gap", "G1"], rows),
        "",
        "The reading of a variant is its passing reading with the smallest worst gap.",
        *table(["variant", "reading", "G1"], readings),
    ]


def g2_lines(cells: dict, readings: dict) -> list[str]:
    """Gate G2. readings[name] is the reading of a variant or None."""
    details = []
    verdicts = [["paper", "", *shown(PAPER_HIGH, 3), "", "", "", ""]]
    for name, reading in readings.items():
        if reading is None:
            verdicts.append([name, "none", *["-"] * 6, word(g2(None, None).passes)])
            continue
        flat = cells["flat"][(name, reading)]
        high = {level: high_cell(cells, name, reading, level) for level in LEVELS}
        means = {level: high[level].mean for level in LEVELS}
        for level, high_name in zip(LEVELS, HIGH_NAMES, strict=True):
            in_regimes = [
                f"{regime} {value:.4f}"
                for regime, value in zip(high[level].regimes, high[level].values, strict=True)
            ]
            distance = abs(means[level] - PAPER_HIGH[level])
            details.append(
                [name, reading_text(reading), high_name, f"{flat[level]:.4f}", *in_regimes,
                 f"{means[level]:.4f}", f"{PAPER_HIGH[level]:.3f}", f"{distance:.4f}"]
            )
        result = g2(means, flat)
        points = ["yes" if point else "no" for point in result.points]
        verdicts.append(
            [name, reading_text(reading), *shown(means), *points, word(result.passes)]
        )
    return [
        "",
        "## Gate G2, high-noise cells",
        "",
        "Each variant under its reading. A high-noise cell is in two regimes, and its value is"
        " the mean of the two.",
        *table(["variant", "reading", "cell", "flat cell", "first regime", "second regime",
                "mean", "paper", "distance"], details),
        "",
        f"- Point 1. Each high-noise cell is within {G2_LIMIT:.2f} of the paper.",
        "- Point 2. fine at 3.0 is the lowest of the three.",
        "- Point 3. Each high-noise cell is below the flat cell of the same level.",
        *table(["variant", "reading", *HIGH_NAMES, "point 1", "point 2", "point 3", "G2"],
               verdicts),
    ]


def all_cells_lines(cells: dict, readings: dict) -> list[str]:
    """All cells of the four regimes, for every variant that has a reading."""
    rows = []
    for name, reading in readings.items():
        if reading is None:
            continue
        for regime in REGIMES:
            values = cells[regime][(name, reading)]
            noise = ", ".join(str(noise_sd(regime, level)) for level in LEVELS)
            best = [level for level in LEVELS if values[level] == max(values.values())]
            rows.append(
                [name, reading_text(reading), regime, noise, *shown(values), " and ".join(best)]
            )
    return [
        "",
        "## All cells of the four regimes",
        "",
        "Each variant under its reading. The noise is that of coarse, medium and fine. The best"
        " level is the one with the highest value. Nothing is chosen with this table.",
        *table(["variant", "reading", "regime", "noise", *LEVELS, "best level"], rows),
    ]


def record_lines(cells: dict) -> list[str]:
    """The high-noise cells of every variant under all four readings."""
    rows = [
        [name, *reading,
         *shown({level: high_cell(cells, name, reading, level).mean for level in LEVELS})]
        for name in NAMES for reading in READINGS
    ]
    return [
        "",
        "## High-noise cells under all four readings",
        "",
        "For the record. G2 uses only the reading that G1 gave to the variant.",
        *table(["variant", "tasks", "score", *HIGH_NAMES], rows),
    ]


def tables_text(cells: dict) -> str:
    """The text of results/table6.md. cells[regime] is the result of read_cells."""
    results = {
        name: g1({reading: cells["flat"][(name, reading)] for reading in READINGS})
        for name in NAMES
    }
    readings = {name: results[name].reading for name in NAMES}
    lines = [
        "# Fixed levels against Table 6",
        "",
        f"Made by scripts/table6.py from {', '.join(map(file_name, cells))}. The gates are"
        ' defined in NOTES.md, section "Gates". A value is the mean over the steps of a task,'
        f" over the tasks of the group and over the {len(SEEDS)} seeds (SPEC.md A8.7, A8.8).",
        *g1_lines(cells["flat"], results),
    ]
    missing = [regime for regime in REGIMES if regime not in cells]
    if missing:
        lines += [
            "",
            "## Gate G2, high-noise cells",
            "",
            f"Not computed. These files are missing: {', '.join(map(file_name, missing))}.",
        ]
    else:
        lines += g2_lines(cells, readings)
        lines += all_cells_lines(cells, readings)
        lines += record_lines(cells)
    return "\n".join(lines) + "\n"


def main() -> str:
    """Read the files, write results/table6.md and print it. Returns its text."""
    text = tables_text(read_files())
    (REPO / "results" / "table6.md").write_text(text, encoding="ascii", newline="\n")
    print(text, end="")
    return text


if __name__ == "__main__":
    _, log = run_logged("table6", main, seeds=SEEDS, settings=SETTINGS)
    print(f"log: logs/{log.name}")
