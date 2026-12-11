"""Tests for the verdict rule and scripts/verdict.py (NOTES.md, section "Verdict rule").

Every number here is made up. No test runs a condition of A16, in R-medium or
anywhere else.
"""

import importlib.util
import itertools
import json
import math
from pathlib import Path

import numpy as np
import pytest

import repro_wu.verdict as verdict_module
from repro_wu.beliefs import VARIANTS, variant_name
from repro_wu.verdict import (
    AUTHORS_CONFIRM_A5_A6,
    CONDITION_NAMES,
    Combination,
    PairedTest,
    criterion_a,
    criterion_b,
    g2_results,
    paired_test,
    read_runs,
    relative_deviation,
    verdict,
)

REPO = Path(__file__).resolve().parent.parent
LEVELS = ("coarse", "medium", "fine")
REGIMES = ("flat", "R-coarse", "R-medium", "R-fine")
NAMES = [variant_name(v) for v in VARIANTS]
READINGS = [("training", "F1"), ("all ten", "F1"), ("training", "F1z"), ("all ten", "F1z")]


def test_the_numbers_of_the_rule():
    # Written by hand from NOTES.md "Verdict rule" and SPEC.md section 2.
    assert verdict_module.PAPER_F1 == {"repemp": 0.703, "infogain": 0.425, "random": 0.376}
    assert (verdict_module.PAPER_GAP, verdict_module.PAPER_MEDIUM) == (0.278, 0.63)
    assert (verdict_module.SEM_FACTOR, verdict_module.GAP_FLOOR) == (2, 0.139)
    assert (verdict_module.MEDIUM_FLOOR, verdict_module.NAMED_DEVIATION) == (0.5, 0.15)
    assert AUTHORS_CONFIRM_A5_A6 is False
    assert CONDITION_NAMES == ("repemp-width+envemp", "repemp-half+envemp", "infogain+envemp", "random+envemp")


# Criteria (a) and (b)


def test_criterion_a_at_its_two_limits():
    # The floor .139: SEMs of 0, so only the floor counts.
    assert criterion_a(0.139, 0.0, 0.0)
    assert not criterion_a(math.nextafter(0.139, 0), 0.0, 0.0)
    # Two combined SEMs: sqrt(.375^2 + .5^2) = .625 exactly, twice is 1.25.
    assert criterion_a(1.25, 0.375, 0.5)
    assert not criterion_a(math.nextafter(1.25, 0), 0.375, 0.5)
    assert criterion_a(1.25, 0.5, 0.375)
    # Both have to hold.
    assert not criterion_a(0.2, 0.07, 0.08)  # above .139, below 2 x .1063
    assert criterion_a(0.2, 0.03, 0.04)
    assert not criterion_a(0.1, 0.0, 0.0)
    assert not criterion_a(-0.5, 0.0, 0.0)


def test_criterion_b_is_strictly_above_one_half():
    assert not criterion_b(0.5)
    assert criterion_b(math.nextafter(0.5, 1))
    assert criterion_b(0.63) and not criterion_b(0.35)


# The verdict


def combos(*held):
    """12 combinations. held lists (a, b, c) for the first ones, the rest fail (a) and (c)."""
    held = [Combination(*x) for x in held]
    return held + [Combination(False, True, False)] * (12 - len(held))


def test_verified_needs_a_combination_that_passed_g2():
    # Without any variant that passed G2, never verified.
    assert verdict([Combination(True, True, False)] * 12, True) == "inconclusive"
    assert verdict([Combination(True, True, False)] * 12, False) == "inconclusive"
    assert verdict(combos((True, True, True)), False) == "verified"
    assert verdict(combos((True, True, True), (True, True, True)), True) == "verified"
    # One combination that passed G2 and fails (a) or (b) is enough to stop it.
    assert verdict(combos((True, True, True), (False, True, True)), False) == "inconclusive"
    assert verdict(combos((True, True, True), (True, False, True)), False) == "inconclusive"


def test_falsified_needs_all_twelve_to_fail_and_the_authors():
    fail = [Combination(a, b, c) for a, b, c in itertools.product((False, True), repeat=3) if not (a and b)]
    twelve = (fail * 3)[:12]
    assert verdict(twelve, True) == "falsified"
    assert verdict(twelve, False) == "inconclusive"
    # One combination for which the claim holds stops it.
    assert verdict(combos((True, True, False)), True) == "inconclusive"


def test_no_verdict_from_part_of_the_combinations():
    for n in (0, 11, 13):
        with pytest.raises(ValueError, match="12 combinations"):
            verdict([Combination(False, False, False)] * n, False)


# Paired test and deviation


def test_paired_test_by_hand():
    repemp = {0: [0.5] * 5, 1: [0.7] * 5, 2: [0.3, 0.4, 0.5, 0.6, 0.7]}
    infogain = {0: [0.4] * 5, 1: [0.4] * 5, 2: [0.4] * 5}
    # Differences .1, .3, .1: mean .5 / 3, sd sqrt(((.1-m)^2 * 2 + (.3-m)^2) / 2).
    got = paired_test(repemp, infogain)
    m = 0.5 / 3
    sd = math.sqrt((2 * (0.1 - m) ** 2 + (0.3 - m) ** 2) / 2)
    assert type(got) is PairedTest
    assert got == pytest.approx((m, sd / math.sqrt(3), m / (sd / math.sqrt(3))), rel=1e-12)
    # The order of the seeds does not matter.
    assert paired_test(dict(reversed(repemp.items())), infogain) == got
    assert paired_test({0: [1.0], 1: [1.0]}, {0: [0.5], 1: [0.5]}) == (0.5, 0.0, math.inf)
    assert paired_test({0: [0.5], 1: [0.5]}, {0: [1.0], 1: [1.0]}) == (-0.5, 0.0, -math.inf)
    assert math.isnan(paired_test({0: [1.0], 1: [1.0]}, {0: [1.0], 1: [1.0]}).t)
    for bad in (({0: [1.0]}, {0: [1.0]}), ({0: [1.0], 1: [1.0]}, {0: [1.0], 2: [1.0]})):
        with pytest.raises(ValueError):
            paired_test(*bad)


def test_relative_deviation():
    assert relative_deviation(0.75, 0.5) == 0.5
    assert relative_deviation(0.25, 0.5) == -0.5
    assert relative_deviation(0.703, 0.703) == 0.0


# Made-up files


def level_rules_csv(regime, value, counts=lambda key: (0, 600, 400), skip=0):
    """A file of scripts/level_rules.py. value(key) gives mean_f1 and mean_f1z, counts(key) the levels."""
    lines = ["regime,condition,variant,seed,task,mean_f1,mean_f1z,last_f1,last_f1z,coarse,medium,fine"]
    for key in itertools.product(CONDITION_NAMES, NAMES, range(30), range(1, 11)):
        f1, f1z = value(key)
        lines.append(",".join((regime, key[0], key[1], str(key[2]), str(key[3]), repr(f1), repr(f1z),
                               repr(f1), repr(f1z), *map(str, counts(key)))))
    return "\n".join(lines[: len(lines) - skip]) + "\n"


def fixed_levels_csv(regime, cells):
    """A file of scripts/fixed_levels.py. cells(regime, name) gives the three training values."""
    lines = ["regime,level,seed,task,variant,mean_f1,mean_f1z,last_f1,last_f1z"]
    for level, seed, task, name in itertools.product(LEVELS, range(30), range(1, 11), NAMES):
        x = cells(regime, name)[LEVELS.index(level)] if task <= 5 else 0.9
        lines.append(f"{regime},{level},{seed},{task},{name},{x!r},0.0,9.0,9.0")
    return "\n".join(lines) + "\n"


# 0.5 passes G1 and G2 (with the training tasks and F1), 0.125 passes G1 only,
# 0.019 has no reading. The same numbers as in tests/test_gates.py.
GATES = {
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


def gate_cells(regime, name):
    return GATES[(name.split("-")[0], regime)]


def test_read_runs():
    text = level_rules_csv("R-medium", lambda key: (key[2] / 100, 0.25), lambda key: (100, 300, 600))
    runs = read_runs(text, "R-medium")
    assert len(runs) == 4 * 6 * 30 * 10
    run = runs[("infogain+envemp", "0.019-blind", 7, 3)]
    assert run.values == (0.07, 0.25, 0.07, 0.25)
    assert run.counts == {"coarse": 100, "medium": 300, "fine": 600}


def test_read_runs_refuses_a_file_that_is_not_complete():
    good = level_rules_csv("R-medium", lambda key: (0.5, 0.5))
    header, first, *rest = good.splitlines()
    for bad in (
        level_rules_csv("R-medium", lambda key: (0.5, 0.5), skip=1),  # a line missing
        "\n".join([header, first, first, *rest]),  # a line twice
        "\n".join([header, first.replace("R-medium", "R-fine", 1), *rest]),  # another regime
        level_rules_csv("R-medium", lambda key: (0.5, 0.5), lambda key: (0, 600, 399)),  # 999 choices
        "\n".join([header.replace(",fine", ",fine2"), first, *rest]),  # other columns
        header,
    ):
        with pytest.raises(ValueError):
            read_runs(bad, "R-medium")
    with pytest.raises(ValueError):
        read_runs(good, "R-fine")


def test_g2_results_of_made_up_cells():
    from repro_wu.gates import read_cells

    cells = {r: read_cells(fixed_levels_csv(r, gate_cells), r) for r in REGIMES}
    assert g2_results(cells) == {
        "0.5-aware": True, "0.5-blind": True, "0.125-aware": False, "0.125-blind": False,
        "0.019-aware": False, "0.019-blind": False,
    }


# scripts/verdict.py


def load_script():
    spec = importlib.util.spec_from_file_location("verdict_script", REPO / "scripts" / "verdict.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def held_out_f1(condition, name, seed, task):
    """Made-up F1. RepEmp beats InfoGain by .2 for every variant except 0.5-blind with "half"."""
    noise = (seed % 5) / 100
    if task <= 5:
        return 0.3 + noise
    if condition == "repemp-half+envemp" and name == "0.5-blind":
        return 0.45 + noise
    return {"repemp-width+envemp": 0.6, "repemp-half+envemp": 0.6, "infogain+envemp": 0.4,
            "random+envemp": 0.35}[condition] + noise


def write_files(directory, skip=0, regimes=REGIMES):
    directory.mkdir(exist_ok=True)
    text = level_rules_csv(
        "R-medium",
        lambda key: (held_out_f1(*key), held_out_f1(*key) - 0.01),
        # Medium above one half everywhere, except for reading "width".
        lambda key: (100, 300, 600) if key[0] == "repemp-width+envemp" else (100, 600, 300),
        skip=skip,
    )
    (directory / "level_rules_R-medium.csv").write_text(text, encoding="ascii", newline="\n")
    for regime in regimes:
        (directory / f"fixed_levels_{regime}.csv").write_text(
            fixed_levels_csv(regime, gate_cells), encoding="ascii", newline="\n")


def criteria_rows(text):
    section = text.split("\n## Criteria")[1].split("\n## Verdict")[0]
    block = section.split("\n\n")[2]
    return [[c.strip() for c in line.strip("|").split("|")] for line in block.splitlines()[2:]]


def test_verdict_script_on_made_up_files(tmp_path, monkeypatch, capsys):
    script = load_script()
    monkeypatch.setattr(script, "REPO", tmp_path)
    write_files(tmp_path / "results")
    text = script.main()
    assert capsys.readouterr().out == text
    assert (tmp_path / "results" / "verdict.md").read_bytes().decode("ascii") == text
    rows = criteria_rows(text)
    assert [r[:2] for r in rows] == [[reading, n] for reading in ("width", "half") for n in NAMES]
    by = {(r[0], r[1]): r for r in rows}
    # d is .2 and the SEMs are small, so (a) holds, except for 0.5-blind with "half".
    assert by[("width", "0.5-aware")][2:] == ["0.6200", "0.4200", "0.2000", by[("width", "0.5-aware")][5],
                                             "yes", "0.3000", "no", "yes", "no"]
    assert by[("half", "0.5-aware")][6:] == ["yes", "0.6000", "yes", "yes", "yes"]
    assert by[("half", "0.5-blind")][4] == "0.0500" and by[("half", "0.5-blind")][6] == "no"
    assert by[("half", "0.019-aware")][-2:] == ["no", "yes"]
    # The combined SEM of the made-up numbers, computed here with numpy.
    x = np.array([[0.6 + (s % 5) / 100] * 5 for s in range(30)])
    sem = x.std(ddof=1) / math.sqrt(150)
    assert by[("width", "0.5-aware")][5] == f"{2 * math.sqrt(2) * sem:.4f}"
    # 0.5-blind passed G2, and its combination with "width" fails (b): not verified.
    assert "Verdict: inconclusive." in text.splitlines()
    assert "Variants that passed G2: 0.5-aware, 0.5-blind." in text
    # Reading "width" fails (b) for all six, and 0.5-blind with "half" fails (a).
    assert "(a) or (b) fails in 7 of 12. An answer of the authors: none." in text
    holds = text.split("by reading and noise knowledge.")[1].split("##")[0]
    assert "| width   | 0 of 3      | 0 of 3      |" in holds and "| half    | 3 of 3      | 2 of 3      |" in holds
    # The paired test per seed: every difference is .2, so its SEM is 0 or nearly 0.
    paired = text.split("### Paired test per seed")[1].split("###")[0]
    assert "| width   | 0.5-aware   | 0.2000" in paired
    # The numbers of the paper, with the relative deviation.
    paper = text.split("## Numbers of the paper")[1]
    assert "0.6200 (-11.8%)" in paper and "0.4200 (-1.2%)" in paper and "0.3700 (-1.6%)" in paper
    assert "0.2000 (-28.1%, named)" in paper and "0.3000 (-52.4%, named)" in paper

    # results.json, from the same numbers. There is no results/run_info.json here.
    data = json.loads((tmp_path / "results.json").read_text(encoding="ascii"))
    assert list(data) == ["claim_id", "verdict", "entrypoint", "hardware", "runtime_min",
                          "reported", "measured", "tolerance"]
    assert (data["claim_id"], data["verdict"], data["entrypoint"]) == (
        "2609.02322/table-2", "inconclusive", "reproduce.py")
    assert data["hardware"] is None and data["runtime_min"] is None
    assert data["reported"] == {"f1_repemp": 0.703, "f1_infogain": 0.425, "f1_random": 0.376,
                                "gap": 0.278, "medium_share": 0.63}
    assert [(m["reading"], m["variant"]) for m in data["measured"]] == [
        (reading, n) for reading in ("width", "half") for n in NAMES]
    for m in data["measured"]:
        assert list(m) == ["reading", "variant", "f1_repemp", "sem_repemp", "f1_infogain",
                           "sem_infogain", "f1_random", "gap", "medium_share", "criterion_a",
                           "criterion_b", "criterion_c", "claim_holds"]
        row = by[(m["reading"], m["variant"])]
        assert [f"{m[k]:.4f}" for k in ("f1_repemp", "f1_infogain", "gap", "medium_share")] == [
            row[2], row[3], row[4], row[7]]
        assert f"{2 * math.sqrt(m['sem_repemp'] ** 2 + m['sem_infogain'] ** 2):.4f}" == row[5]
        assert ["yes" if m[k] else "no" for k in ("criterion_a", "criterion_b", "criterion_c",
                                                   "claim_holds")] == [row[6], row[8], row[9], row[10]]
        assert m["f1_random"] == pytest.approx(0.37, abs=1e-12)
    assert "(criterion a)" in data["tolerance"] and "(criterion b)" in data["tolerance"]
    assert '2 combined SEMs and by at least 0.139' in data["tolerance"]
    assert 'NOTES.md, section "Verdict rule"' in data["tolerance"]


def test_results_json_takes_the_run_info(tmp_path, monkeypatch):
    script = load_script()
    monkeypatch.setattr(script, "REPO", tmp_path)
    write_files(tmp_path / "results")
    info = {"wall_time_min": 49.3, "jobs": 4, "logical_cores": 12, "os": "Windows",
            "python": "3.14.3", "numpy": "2.5.5"}
    (tmp_path / "results" / "run_info.json").write_text(json.dumps(info), encoding="ascii")
    script.main()
    data = json.loads((tmp_path / "results.json").read_text(encoding="ascii"))
    assert data["hardware"] == "CPU only, 12 logical cores, Windows"
    assert data["runtime_min"] == 49.3


def test_verdict_script_verified_when_the_g2_variants_hold(tmp_path, monkeypatch):
    script = load_script()
    monkeypatch.setattr(script, "REPO", tmp_path)
    write_files(tmp_path / "results")
    # Only "half" with medium above one half and (a) for 0.5-aware: let 0.5-blind fail G2 too.
    monkeypatch.setattr(script, "g2_results", lambda cells: {n: n == "0.5-aware" for n in NAMES})
    text = script.main()
    assert "Variants that passed G2: 0.5-aware." in text
    # 0.5-aware with "width" fails (b), so not every combination of a G2 variant holds.
    assert "Verdict: inconclusive." in text
    monkeypatch.setattr(script, "verdict", lambda combinations, authors: "verified")
    assert "Verdict: verified." in script.main()


@pytest.mark.parametrize("missing", ["level_rules_R-medium.csv", "fixed_levels_R-fine.csv"])
def test_no_verdict_when_a_file_is_missing(tmp_path, monkeypatch, missing):
    script = load_script()
    monkeypatch.setattr(script, "REPO", tmp_path)
    write_files(tmp_path / "results")
    (tmp_path / "results" / missing).unlink()
    with pytest.raises(ValueError, match="is missing, so there is no verdict"):
        script.main()
    assert not (tmp_path / "results" / "verdict.md").exists()
    assert not (tmp_path / "results.json").exists()


def test_no_verdict_when_a_file_is_not_complete(tmp_path, monkeypatch):
    script = load_script()
    monkeypatch.setattr(script, "REPO", tmp_path)
    write_files(tmp_path / "results", skip=1)
    with pytest.raises(ValueError, match="exactly once"):
        script.main()
    assert not (tmp_path / "results" / "verdict.md").exists()
    assert not (tmp_path / "results.json").exists()
