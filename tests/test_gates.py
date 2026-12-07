"""Tests for the gates and scripts/table6.py (NOTES.md, section "Gates").

No test here makes a run. The gates get made-up numbers, and the script gets
made-up files or the files in results/.
"""

import importlib.util
import itertools
import math
from pathlib import Path

import numpy as np
import pytest

import repro_wu.gates as gates
from repro_wu.gates import (
    G1,
    G2,
    NAMES,
    PAPER_HIGH,
    PAPER_LOW,
    READINGS,
    HighCell,
    Reading,
    g1,
    g2,
    high_cell,
    high_regimes,
    read_cells,
)

REPO = Path(__file__).resolve().parent.parent
LEVELS = ("coarse", "medium", "fine")
REGIMES = ("flat", "R-coarse", "R-medium", "R-fine")
TRAINING_F1, ALL_F1, TRAINING_F1Z, ALL_F1Z = READINGS

# Paper numbers for the tests of the limits: with 0 as the paper number, the
# distance of a cell is the cell itself, so a float can be exactly at a limit.
ZERO = {level: 0.0 for level in LEVELS}


def levels(coarse, medium, fine):
    return {"coarse": coarse, "medium": medium, "fine": fine}


def test_the_numbers_of_the_gates():
    # Written by hand from SPEC.md section 2 and NOTES.md.
    assert gates.PAPER_LOW == {"coarse": 0.520, "medium": 0.708, "fine": 0.753}
    assert gates.PAPER_HIGH == {"coarse": 0.343, "medium": 0.370, "fine": 0.185}
    assert gates.HIGH_NOISE == {"coarse": 2.0, "medium": 2.0, "fine": 3.0}
    assert (gates.G1_LIMIT, gates.G2_LIMIT) == (0.05, 0.10)
    assert READINGS == (("training", "F1"), ("all ten", "F1"), ("training", "F1z"), ("all ten", "F1z"))
    assert NAMES == (
        "0.5-aware", "0.5-blind", "0.125-aware", "0.125-blind", "0.019-aware", "0.019-blind",
    )


# G1


def flat_cells(*offsets):
    """Flat cells for g1. offsets[k] is added to the three paper numbers for READINGS[k]."""
    return {
        reading: {level: PAPER_LOW[level] + x for level, x in zip(LEVELS, offset, strict=True)}
        for reading, offset in zip(READINGS, offsets, strict=True)
    }


FAR = (0.2, 0.0, 0.0)


def test_g1_takes_the_passing_reading_with_the_smallest_worst_gap():
    result = g1(flat_cells((0.04, 0, 0), FAR, (0.01, -0.02, 0.015), (0.03, 0.03, 0.03)))
    assert type(result) is G1 and list(result.gaps) == list(READINGS)
    assert list(result.gaps.values()) == pytest.approx([0.04, 0.2, 0.02, 0.03], abs=1e-12)
    assert result.reading == TRAINING_F1Z
    # A small gap in two cells does not help: the largest distance counts.
    result = g1(flat_cells((0, 0, 0.045), (0.04, -0.04, 0.04), FAR, FAR))
    assert result.reading == ALL_F1


def test_g1_without_a_passing_reading():
    for offset in itertools.permutations((0.051, 0.0, 0.0)):
        assert g1(flat_cells(*[offset] * 4)).reading is None
        assert g1(flat_cells(*[tuple(-x for x in offset)] * 4)).reading is None


def test_g1_on_a_tie_takes_the_earlier_reading(monkeypatch):
    near, best = (0.03, 0.0, 0.0), (0.01, 0.0, 0.0)
    assert g1(flat_cells(best, best, best, best)).reading == TRAINING_F1
    assert g1(flat_cells(near, best, best, near)).reading == ALL_F1
    assert g1(flat_cells(FAR, near, best, best)).reading == TRAINING_F1Z
    # The same worst gap at another level, and from below, is a tie too.
    monkeypatch.setattr(gates, "PAPER_LOW", ZERO)
    tied = (levels(0.03, 0, 0), levels(0, 0, 0.01), levels(-0.01, 0, 0), levels(0, 0.01, 0.01))
    result = g1(dict(zip(READINGS, tied, strict=True)))
    assert list(result.gaps.values()) == [0.03, 0.01, 0.01, 0.01]
    assert result.reading == ALL_F1


@pytest.mark.parametrize("level", LEVELS)
def test_g1_at_the_limit(monkeypatch, level):
    # Near the limit, with the real paper numbers.
    for x, passes in ((0.0499, True), (-0.0499, True), (0.0501, False), (-0.0501, False)):
        cells = {**PAPER_LOW, level: PAPER_LOW[level] + x}
        assert (g1({r: cells for r in READINGS}).reading == TRAINING_F1) is passes, x
    # Exactly at the limit, and one float above it.
    monkeypatch.setattr(gates, "PAPER_LOW", ZERO)
    for x, passes in ((0.05, True), (-0.05, True), (math.nextafter(0.05, 1), False)):
        result = g1({r: {**ZERO, level: x} for r in READINGS})
        assert result.gaps[TRAINING_F1] == abs(x)
        assert (result.reading == TRAINING_F1) is passes, x


# High-noise cells


def test_the_two_regimes_of_each_high_noise_cell():
    # Written by hand from P7.
    assert high_regimes("coarse") == ("R-medium", "R-fine")
    assert high_regimes("medium") == ("R-coarse", "R-fine")
    assert high_regimes("fine") == ("R-coarse", "R-medium")


def test_high_cell_is_the_mean_of_its_two_regimes():
    key = ("0.5-aware", ALL_F1)
    cells = {
        "flat": {key: levels(9.0, 9.0, 9.0)},
        "R-coarse": {key: levels(9.0, 0.25, 0.1)},
        "R-medium": {key: levels(0.5, 9.0, 0.2)},
        "R-fine": {key: levels(0.25, 0.75, 9.0)},
    }
    assert high_cell(cells, *key, "coarse") == HighCell(("R-medium", "R-fine"), (0.5, 0.25), 0.375)
    assert high_cell(cells, *key, "medium") == HighCell(("R-coarse", "R-fine"), (0.25, 0.75), 0.5)
    assert high_cell(cells, *key, "fine") == HighCell(("R-coarse", "R-medium"), (0.1, 0.2), (0.1 + 0.2) / 2)


# G2


def test_g2_passes_when_all_three_points_hold():
    assert g2(PAPER_HIGH, PAPER_LOW) == G2((True, True, True), True)


def test_g2_without_a_reading_fails():
    assert g2(None, None) == G2(None, False)


@pytest.mark.parametrize("level", LEVELS)
def test_g2_point_1_at_the_limit(monkeypatch, level):
    flat = levels(0.9, 0.9, 0.9)
    for x, passes in ((0.0999, True), (-0.0999, True), (0.1001, False), (-0.1001, False)):
        high = {**PAPER_HIGH, level: PAPER_HIGH[level] + x}
        assert g2(high, flat).points[0] is passes, x
    # Exactly at the limit, and one float above it.
    monkeypatch.setattr(gates, "PAPER_HIGH", ZERO)
    for x, passes in ((0.10, True), (-0.10, True), (math.nextafter(0.10, 1), False)):
        assert g2({**ZERO, level: x}, flat).points[0] is passes, x


def test_g2_point_2_is_strict():
    flat = levels(0.9, 0.9, 0.9)
    for coarse, medium, fine, holds in [
        (0.30, 0.31, 0.25, True),
        (0.31, 0.30, 0.25, True),
        (0.27, 0.35, 0.27, False),  # fine equal to coarse
        (0.35, 0.28, 0.28, False),  # fine equal to medium
        (0.25, 0.35, 0.26, False),  # only below medium
        (0.35, 0.27, 0.28, False),  # only below coarse
    ]:
        # Points 1 and 3 hold in every case, so G2 goes with point 2.
        assert g2(levels(coarse, medium, fine), flat) == G2((True, holds, True), holds)


@pytest.mark.parametrize("level", LEVELS)
def test_g2_point_3_is_strict(level):
    high = PAPER_HIGH[level]
    for flat, holds in ((math.nextafter(high, 1), True), (high, False), (high - 0.01, False)):
        result = g2(PAPER_HIGH, {**levels(0.9, 0.9, 0.9), level: flat})
        assert result == G2((True, True, holds), holds), flat


def test_g2_point_1_alone_can_fail():
    assert g2(levels(0.5, 0.5, 0.185), levels(0.9, 0.9, 0.9)) == G2((False, True, True), False)


# Made-up result files


def made_up_csv(regime, value):
    """A file of scripts/fixed_levels.py with made-up task values.

    value(level, seed, task, name) gives (mean_f1, mean_f1z). The last-step
    columns hold 9.0, which no gate may read.
    """
    lines = ["regime,level,seed,task,variant,mean_f1,mean_f1z,last_f1,last_f1z"]
    for level, seed, task, name in itertools.product(LEVELS, range(30), range(1, 11), NAMES):
        f1, f1z = value(level, seed, task, name)
        lines.append(f"{regime},{level},{seed},{task},{name},{f1!r},{f1z!r},9.0,9.0")
    return "\n".join(lines) + "\n"


def test_read_cells():
    rng = np.random.default_rng(0)
    x = rng.random((3, 30, 10, 6, 2))

    def value(level, seed, task, name):
        return tuple(x[LEVELS.index(level), seed, task - 1, NAMES.index(name)].tolist())

    cells = read_cells(made_up_csv("R-fine", value), "R-fine")
    assert set(cells) == set(itertools.product(NAMES, READINGS))
    for (name, reading), got in cells.items():
        tasks = {"training": slice(0, 5), "all ten": slice(0, 10)}[reading.tasks]
        score = ("F1", "F1z").index(reading.score)
        mean = x[:, :, tasks, NAMES.index(name), score].mean(axis=(1, 2))
        assert list(got) == list(LEVELS)
        assert list(got.values()) == pytest.approx(mean.tolist(), abs=1e-12), (name, reading)


def test_read_cells_refuses_a_file_that_is_not_complete():
    text = made_up_csv("flat", lambda *key: (0.5, 0.5))
    header, first, *rest = text.splitlines()
    assert read_cells(text, "flat")[("0.5-aware", TRAINING_F1)] == levels(0.5, 0.5, 0.5)
    for bad in (
        [header, *rest],  # a line is missing
        [header, first, first, *rest],  # a line too many
        [header, rest[0], *rest],  # one line twice, another one missing
        [header, first.replace("flat", "R-fine"), *rest],  # another regime
        [header],
    ):
        with pytest.raises(ValueError, match="exactly once"):
            read_cells("\n".join(bad), "flat")
    with pytest.raises(ValueError, match="exactly once"):
        read_cells(text, "R-medium")
    with pytest.raises(ValueError, match="unknown regime"):
        read_cells(text, "Flat")


# scripts/table6.py


def load_script():
    spec = importlib.util.spec_from_file_location("table6", REPO / "scripts" / "table6.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# Made-up cells by (variant name up to "-", regime), in the order of LEVELS.
# 0.5 passes both gates. 0.125 passes G1 and fails point 2 of G2. 0.019 has no
# reading.
MADE_UP = {
    ("0.5", "flat"): (0.53, 0.70, 0.76),
    ("0.5", "R-coarse"): (0.51, 0.36, 0.18),
    ("0.5", "R-medium"): (0.35, 0.72, 0.20),
    ("0.5", "R-fine"): (0.33, 0.40, 0.74),
    ("0.125", "flat"): (0.54, 0.70, 0.76),
    ("0.125", "R-coarse"): (0.51, 0.36, 0.27),
    ("0.125", "R-medium"): (0.25, 0.72, 0.27),
    ("0.125", "R-fine"): (0.25, 0.40, 0.74),
    ("0.019", "flat"): (0.80, 0.80, 0.80),
    ("0.019", "R-coarse"): (0.70, 0.60, 0.50),
    ("0.019", "R-medium"): (0.60, 0.80, 0.50),
    ("0.019", "R-fine"): (0.60, 0.60, 0.80),
}


def write_made_up_file(directory, regime):
    """F1 is the number of MADE_UP on the training tasks and 0.9 on the others. F1z is 0."""

    def value(level, seed, task, name):
        number = MADE_UP[(name.split("-")[0], regime)][LEVELS.index(level)]
        return (number if task <= 5 else 0.9), 0.0

    text = made_up_csv(regime, value)
    (directory / f"fixed_levels_{regime}.csv").write_text(text, encoding="ascii", newline="\n")


def tables_of(text, heading):
    """The tables under a heading, each as a list of rows without the header lines."""
    section = text.split(f"\n## {heading}")[1].split("\n## ")[0]
    blocks = [b.splitlines() for b in section.split("\n\n") if b.startswith("|")]
    return [[[c.strip() for c in line.strip("|").split("|")] for line in b[2:]] for b in blocks]


def test_table6_script_with_the_flat_file_only(tmp_path, monkeypatch, capsys):
    script = load_script()
    monkeypatch.setattr(script, "REPO", tmp_path)
    results = tmp_path / "results"
    results.mkdir()
    with pytest.raises(ValueError, match="fixed_levels_flat.csv is missing"):
        script.main()
    write_made_up_file(results, "flat")
    write_made_up_file(results, "R-fine")
    text = script.main()
    assert capsys.readouterr().out == text
    assert (results / "table6.md").read_bytes().decode("ascii") == text
    assert "These files are missing: fixed_levels_R-coarse.csv, fixed_levels_R-medium.csv." in text
    assert "point 1" not in text and "best level" not in text
    rows, readings = tables_of(text, "Gate G1")
    assert len(rows) == 1 + 6 * 4
    assert rows[0] == ["paper", "", "", "0.520", "0.708", "0.753", "", ""]
    assert rows[1] == ["0.5-aware", "training", "F1", "0.5300", "0.7000", "0.7600", "0.0100", "passes"]
    assert rows[2] == ["0.5-aware", "all ten", "F1", "0.7150", "0.8000", "0.8300", "0.1950", "fails"]
    assert readings == [
        ["0.5-aware", "training, F1", "passes"],
        ["0.5-blind", "training, F1", "passes"],
        ["0.125-aware", "training, F1", "passes"],
        ["0.125-blind", "training, F1", "passes"],
        ["0.019-aware", "none", "fails"],
        ["0.019-blind", "none", "fails"],
    ]


def test_table6_script_with_all_four_files(tmp_path, monkeypatch):
    script = load_script()
    monkeypatch.setattr(script, "REPO", tmp_path)
    (tmp_path / "results").mkdir()
    for regime in REGIMES:
        write_made_up_file(tmp_path / "results", regime)
    text = script.main()
    assert "missing" not in text
    details, verdicts = tables_of(text, "Gate G2")
    # Three cells for each of the four variants that have a reading.
    assert len(details) == 12
    assert details[:3] == [
        ["0.5-aware", "training, F1", "coarse at 2.0", "0.5300", "R-medium 0.3500", "R-fine 0.3300",
         "0.3400", "0.343", "0.0030"],
        ["0.5-aware", "training, F1", "medium at 2.0", "0.7000", "R-coarse 0.3600", "R-fine 0.4000",
         "0.3800", "0.370", "0.0100"],
        ["0.5-aware", "training, F1", "fine at 3.0", "0.7600", "R-coarse 0.1800", "R-medium 0.2000",
         "0.1900", "0.185", "0.0050"],
    ]
    assert verdicts == [
        ["paper", "", "0.343", "0.370", "0.185", "", "", "", ""],
        ["0.5-aware", "training, F1", "0.3400", "0.3800", "0.1900", "yes", "yes", "yes", "passes"],
        ["0.5-blind", "training, F1", "0.3400", "0.3800", "0.1900", "yes", "yes", "yes", "passes"],
        ["0.125-aware", "training, F1", "0.2500", "0.3800", "0.2700", "yes", "no", "yes", "fails"],
        ["0.125-blind", "training, F1", "0.2500", "0.3800", "0.2700", "yes", "no", "yes", "fails"],
        ["0.019-aware", "none", "-", "-", "-", "-", "-", "-", "fails"],
        ["0.019-blind", "none", "-", "-", "-", "-", "-", "-", "fails"],
    ]
    (everything,) = tables_of(text, "All cells")
    assert len(everything) == 4 * 4
    assert everything[:4] == [
        ["0.5-aware", "training, F1", "flat", "0.5, 0.5, 0.5", "0.5300", "0.7000", "0.7600", "fine"],
        ["0.5-aware", "training, F1", "R-coarse", "0.5, 2.0, 3.0", "0.5100", "0.3600", "0.1800", "coarse"],
        ["0.5-aware", "training, F1", "R-medium", "2.0, 0.5, 3.0", "0.3500", "0.7200", "0.2000", "medium"],
        ["0.5-aware", "training, F1", "R-fine", "2.0, 2.0, 0.5", "0.3300", "0.4000", "0.7400", "fine"],
    ]
    (record,) = tables_of(text, "High-noise cells under all four readings")
    assert [row[:3] for row in record] == [[name, *reading] for name in NAMES for reading in READINGS]
    assert record[0][3:] == ["0.3400", "0.3800", "0.1900"]
    assert record[1][3:] == ["0.6200", "0.6400", "0.5450"]  # all ten: the mean with 0.9
    assert record[2][3:] == ["0.0000", "0.0000", "0.0000"]
    assert record[16][:4] == ["0.019-aware", "training", "F1", "0.6000"]


# The files in results/


def test_table6_md_is_what_the_script_makes_of_the_result_files():
    script = load_script()
    written = (REPO / "results" / "table6.md").read_bytes().decode("ascii").replace("\r\n", "\n")
    assert script.tables_text(script.read_files()) == written


def test_g1_on_the_flat_results():
    # The readings of NOTES.md, "Gate G1, flat regime."
    flat = load_script().read_files()["flat"]
    got = {name: g1({r: flat[(name, r)] for r in READINGS}).reading for name in NAMES}
    assert got == {
        "0.5-aware": Reading("all ten", "F1"),
        "0.5-blind": Reading("all ten", "F1"),
        "0.125-aware": Reading("training", "F1"),
        "0.125-blind": Reading("training", "F1"),
        "0.019-aware": Reading("training", "F1z"),
        "0.019-blind": Reading("training", "F1z"),
    }
