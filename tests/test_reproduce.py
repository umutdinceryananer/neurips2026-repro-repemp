"""Tests for reproduce.py, the single entry point.

No test starts a run of the study. Every child is a stand-in: a small script
that writes when it starts and ends, sleeps a little and exits with the code
that the test asks for.
"""

import getpass
import importlib.util
import json
import platform
import sys
from pathlib import Path

import numpy as np
import pytest

REPO = Path(__file__).resolve().parent.parent
REGIMES = ("flat", "R-coarse", "R-medium", "R-fine")
RUNS = [f"scripts/fixed_levels.py {r}" for r in REGIMES] + [f"scripts/level_rules.py {r}" for r in REGIMES]
TABLES = ["scripts/table6.py", "scripts/verdict.py"]

STAND_IN = '''
import os, sys, time
record, run_info, name = sys.argv[1], sys.argv[2], " ".join(sys.argv[3:])
with open(record, "a") as f:
    f.write(f"start|{name}|{time.time()!r}|{os.path.exists(run_info)}\\n")
time.sleep(float(os.environ.get("STAND_IN_SECONDS", "0.3")))
with open(record, "a") as f:
    f.write(f"end|{name}|{time.time()!r}|-\\n")
print(f"output of {name}")
print("log: logs/made_up.log")
sys.exit(int(dict(x.split("=") for x in os.environ.get("STAND_IN_FAIL", "").split(";") if x).get(name, 0)))
'''


def load():
    spec = importlib.util.spec_from_file_location("reproduce", REPO / "reproduce.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture
def stand_ins(tmp_path, monkeypatch):
    """reproduce with stand-in children. Returns (module, function that reads the records)."""
    module = load()
    child = tmp_path / "child.py"
    child.write_text(STAND_IN)
    record = tmp_path / "record.txt"
    results = tmp_path / "results"
    run_info = results / "run_info.json"

    def command(script, *args):
        return [sys.executable, str(child), str(record), str(run_info), script, *args]

    monkeypatch.setattr(module, "command", command)
    monkeypatch.setattr(module, "RESULTS", results)
    monkeypatch.setattr(module, "POLL", 0.05)

    def records():
        if not record.exists():
            return []
        return [line.split("|") for line in record.read_text().splitlines()]

    return module, records


def started(records):
    return [name for kind, name, _, _ in records if kind == "start"]


def most_at_once(records):
    events = sorted((float(t), 1 if kind == "start" else -1) for kind, _, t, _ in records)
    now = top = 0
    for _, step in events:
        now += step
        top = max(top, now)
    return top


def test_a_full_run_with_one_job(stand_ins, tmp_path, capsys):
    module, records = stand_ins
    module.main([])
    got = records()
    # The eight runs, fixed levels first, then the two table scripts, one at a time.
    assert started(got) == RUNS + TABLES
    assert most_at_once(got) == 1
    # results/run_info.json is there before the table scripts start, and not before.
    assert [exists for kind, _, _, exists in got if kind == "start"] == ["False"] * 8 + ["True"] * 2
    out = capsys.readouterr().out
    assert "ended: scripts/level_rules.py R-fine, exit code 0" in out and "log: logs/made_up.log" in out
    assert "output of" not in out
    assert out.rstrip().endswith("done")


def test_at_most_n_at_a_time(stand_ins, monkeypatch):
    module, records = stand_ins
    # Long enough that three children started together overlap, also when
    # the start of a Python process is slow.
    monkeypatch.setenv("STAND_IN_SECONDS", "1.0")
    module.main(["--jobs", "3"])
    got = records()
    assert started(got) == RUNS + TABLES
    assert most_at_once([r for r in got if r[1] in RUNS]) == 3
    assert most_at_once([r for r in got if r[1] in TABLES]) == 1


def test_run_info(stand_ins, tmp_path):
    module, records = stand_ins
    module.main(["--jobs", "2"])
    text = (tmp_path / "results" / "run_info.json").read_text()
    info = json.loads(text)
    assert list(info) == ["wall_time_min", "jobs", "logical_cores", "os", "python", "numpy"]
    assert info["jobs"] == 2 and info["logical_cores"] >= 1
    assert type(info["wall_time_min"]) is float and 0 < info["wall_time_min"] < 1
    assert (info["os"], info["python"], info["numpy"]) == (
        platform.system(), platform.python_version(), np.__version__)
    # No machine name, no user name, no path.
    for secret in {platform.node(), getpass.getuser()} - {""}:
        assert secret.lower() not in text.lower()
    assert "/" not in text and "\\" not in text


def test_a_failed_run_stops_everything(stand_ins, tmp_path, monkeypatch, capsys):
    module, records = stand_ins
    monkeypatch.setenv("STAND_IN_FAIL", "scripts/level_rules.py R-coarse=3")
    with pytest.raises(RuntimeError, match="a run failed"):
        module.main(["--jobs", "2"])
    got = records()
    names = started(got)
    failed = RUNS.index("scripts/level_rules.py R-coarse")
    # The children that started are the first ones of the list, at most one
    # more than the failed one, and no table script.
    assert names == RUNS[: len(names)] and failed < len(names) <= failed + 2
    # Every child that started has ended: the running ones were waited for.
    assert sorted(name for kind, name, _, _ in got if kind == "end") == sorted(names)
    assert not (tmp_path / "results" / "run_info.json").exists()
    out = capsys.readouterr().out
    assert "ended: scripts/level_rules.py R-coarse, exit code 3" in out
    assert "output of scripts/level_rules.py R-coarse" in out


def test_a_failed_table_script_stops_the_next_one(stand_ins, monkeypatch):
    module, records = stand_ins
    monkeypatch.setenv("STAND_IN_FAIL", "scripts/table6.py=1")
    with pytest.raises(RuntimeError, match="scripts/table6.py failed"):
        module.main(["--tables-only"])
    assert started(records()) == ["scripts/table6.py"]


def test_tables_only(stand_ins, tmp_path):
    module, records = stand_ins
    module.main(["--tables-only", "--jobs", "4"])
    assert started(records()) == TABLES
    assert not (tmp_path / "results" / "run_info.json").exists()


def test_the_options():
    module = load()
    args = module.parse([])
    assert (args.jobs, args.tables_only) == (1, False)
    args = module.parse(["--jobs", "4", "--tables-only"])
    assert (args.jobs, args.tables_only) == (4, True)
    for bad in (["--jobs", "0"], ["--jobs", "x"], ["--fast"], ["flat"]):
        with pytest.raises(SystemExit):
            module.parse(bad)


def test_the_command_of_a_child():
    module = load()
    assert module.command("scripts/level_rules.py", "R-medium") == [
        sys.executable, "scripts/level_rules.py", "R-medium"]
    assert module.RUN_SCRIPTS == ("scripts/fixed_levels.py", "scripts/level_rules.py")
    assert module.TABLE_SCRIPTS == ("scripts/table6.py", "scripts/verdict.py")
