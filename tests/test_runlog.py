"""Tests for the run log helper (CLAUDE.md rules 8 and 10).

These tests hold no real path, user name or computer name: the tables are
made up, and every log goes to tmp_path. Checks whose text could hold a real
path (tmp_path, a traceback, the strings of local_table) fail with a fixed
message only, so that a failing test never prints such a path.
"""

import getpass
import platform
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pytest

from repro_wu import runlog
from repro_wu.runlog import local_table, run_logged, scrub

# Made-up folders. They are built from parts, so that the text of this file
# holds no home-folder path: a scanner for personal data would flag one.
REPO = "\\".join(["C:", "Users", "someone", "work", "proj"])
HOME = "\\".join(["C:", "Users", "someone"])
LINUX_HOME = "/".join(["", "home", "someone"])
TABLE = [(REPO, "<repo>"), (HOME, "<home>"), ("someone", "<user>"), ("BOX-7", "<host>")]

HEADER_KEYS = ["name", "command", "seeds", "settings", "git commit", "python", "numpy", "start"]
STAMP = r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ"
GIT_LINE = r"git commit: ([0-9a-f]{40}( \(uncommitted changes\))?|unknown)"


def check(ok, message):
    """Fail with a fixed message only, so that no real path is printed."""
    if not ok:
        pytest.fail(message, pytrace=False)


def holds_repo(text):
    """True if text holds the made-up project path in any spelling."""
    low = text.lower()
    return any(s.lower() in low for s in (REPO, REPO.replace("\\", "/"), REPO.replace("\\", "\\\\")))


def log_lines(path):
    text = path.read_text(encoding="utf-8")
    check("\r" not in text and text.endswith("\n"), "the log must have \\n line ends")
    return text, text.split("\n")[:-1]


# git takes about a second for each run, so most tests use a made-up commit.
# The tests of the git commit line use the real function.
REAL_GIT_COMMIT = runlog._git_commit
FAKE_COMMIT = "0123456789abcdef0123456789abcdef01234567"


@pytest.fixture(autouse=True)
def made_up_command_and_commit(monkeypatch):
    # The real command line of pytest holds local paths.
    monkeypatch.setattr(sys, "argv", ["scripts/demo.py", "--out", REPO + "\\out"])
    monkeypatch.setattr(runlog, "_git_commit", lambda: FAKE_COMMIT)


# scrub


def test_scrub_the_three_spellings_of_a_path():
    assert scrub(REPO + "\\src\\x.py", TABLE) == "<repo>\\src\\x.py"
    assert scrub(REPO.replace("\\", "/") + "/src/x.py", TABLE) == "<repo>/src/x.py"
    assert scrub(REPO.replace("\\", "\\\\") + "\\\\src", TABLE) == "<repo>\\\\src"
    # The doubled spelling is how JSON writes the path.
    assert scrub('{"dir": "' + REPO.replace("\\", "\\\\") + '"}', TABLE) == '{"dir": "<repo>"}'


def test_scrub_ignores_letter_case():
    assert scrub("\\".join(["c:", "USERS", "SomeOne", "x"]), TABLE) == "<home>\\x"
    assert scrub("/".join(["c:", "users", "SOMEONE", "WORK", "proj"]), TABLE) == "<repo>"
    assert scrub("SOMEONE wrote it on box-7", TABLE) == "<user> wrote it on <host>"


def test_scrub_the_longer_string_wins():
    # The project lies in the home folder. The order of the table does not matter.
    for table in ([(HOME, "<home>"), (REPO, "<repo>")], [(REPO, "<repo>"), (HOME, "<home>")]):
        assert scrub(REPO + "\\a", table) == "<repo>\\a"
        assert scrub(HOME + "\\other", table) == "<home>\\other"


def test_scrub_a_name_only_as_a_whole_word():
    for text, expected in [
        ("by someone.", "by <user>."),
        ("(someone)", "(<user>)"),
        ("someone-x", "<user>-x"),
        ("D:\\data\\someone\\x", "D:\\data\\<user>\\x"),
        ("someones", "someones"),
        ("nosomeone", "nosomeone"),
        ("someone_2", "someone_2"),
        ("someone2", "someone2"),
        ("2someone", "2someone"),
        ("\u00e9someone", "\u00e9someone"),
    ]:
        assert scrub(text, TABLE) == expected, text


def test_scrub_without_a_match_gives_the_text_back():
    for text in ("nothing to see here", "", "\\".join(["C:", "Users", "other", "x"]), "some one"):
        assert scrub(text, TABLE) == text
        assert scrub(text, []) == text
        assert scrub(text, ()) == text


def test_scrub_skips_empty_strings():
    assert scrub("abc", [("", "<x>")]) == "abc"
    assert scrub("by someone", [("", "<x>"), ("someone", "<user>")]) == "by <user>"


def test_scrub_does_not_search_its_placeholders_again():
    table = [(REPO, "<repo>"), ("repo", "<user>")]
    assert scrub(REPO, table) == "<repo>"
    assert scrub("a repo here", table) == "a <user> here"


def test_scrub_the_first_entry_wins_for_a_string_given_twice():
    assert scrub("someone", [("someone", "<user>"), ("SOMEONE", "<host>")]) == "<user>"


def test_scrub_a_path_with_forward_slashes():
    table = [(LINUX_HOME, "<home>")]
    assert scrub(LINUX_HOME + "/x and " + LINUX_HOME.upper(), table) == "<home>/x and <home>"


@pytest.mark.parametrize(
    ("text", "table"),
    [(5, TABLE), (None, TABLE), ("x", "table"), ("x", [("a",)]), ("x", [("a", 1)]), ("x", None)],
)
def test_scrub_bad_inputs(text, table):
    with pytest.raises(TypeError):
        scrub(text, table)


# local_table


def test_local_table_has_every_placeholder():
    table = local_table()
    check(all(isinstance(s, str) and isinstance(p, str) for s, p in table),
          "local_table() must hold pairs of str")
    placeholders = {p for _, p in table}
    for placeholder in ("<repo>", "<home>", "<python>", "<tmp>", "<user>", "<host>"):
        check(placeholder in placeholders, f"local_table() has no {placeholder}")


def test_local_table_scrubs_the_local_strings():
    table = local_table()
    root = Path(runlog.__file__).resolve().parent.parent.parent
    for label, real in [("the home folder", str(Path.home())), ("the project root", str(root)),
                        ("sys.executable", sys.executable), ("the user name", getpass.getuser())]:
        for spelling in (real, real.replace("\\", "/")):
            ok = spelling.lower() not in scrub(spelling, table).lower()
            check(ok, f"{label} is still there after scrub with local_table()")


# run_logged


def test_a_normal_run(tmp_path, capsys):
    streams = (sys.stdout, sys.stderr)

    def func():
        print("first line")
        print("to stderr", file=sys.stderr)
        print(f"data in {REPO}\\data\\x.csv")
        return {"answer": 42}

    result, path = run_logged("demo-run_1", func, seeds=range(3),
                              settings={"b": 2, "a": REPO}, log_dir=tmp_path, table=TABLE)
    out, err = capsys.readouterr()
    check((sys.stdout, sys.stderr) == streams and all(
        a is b for a, b in zip((sys.stdout, sys.stderr), streams)), "the streams were not put back")
    assert result == {"answer": 42}
    check(path.parent == tmp_path and path.is_file(), "the log is not a file in log_dir")
    assert re.fullmatch(r"\d{8}T\d{6}Z_demo-run_1\.log", path.name)

    text, lines = log_lines(path)
    assert [line.split(": ", 1)[0] for line in lines[:8]] == HEADER_KEYS
    assert lines[0] == "name: demo-run_1"
    assert lines[1] == "command: scripts/demo.py --out <repo>\\out"
    assert lines[2] == "seeds: [0, 1, 2]"
    assert lines[3] == 'settings: {"a": "<repo>", "b": 2}'
    assert lines[4] == f"git commit: {FAKE_COMMIT}"
    assert lines[5] == f"python: {platform.python_version()}"
    assert lines[6] == f"numpy: {np.__version__}"
    assert re.fullmatch(f"start: {STAMP}", lines[7])
    # The stamp of the file name is the start time.
    start = datetime.strptime(lines[7][len("start: "):], "%Y-%m-%dT%H:%M:%SZ")
    assert path.name.startswith(f"{start:%Y%m%dT%H%M%SZ}_")
    assert lines[8] == "--- output ---"
    assert lines[9:12] == ["first line", "to stderr", "data in <repo>\\data\\x.csv"]
    assert lines[12:14] == ["--- end ---", "status: ok"]
    assert re.fullmatch(f"end: {STAMP}", lines[14])
    assert re.fullmatch(r"seconds: \d+\.\d", lines[15])
    assert len(lines) == 16

    assert out == "first line\ndata in <repo>\\data\\x.csv\n"
    assert err == "to stderr\n"
    check(not holds_repo(text) and not holds_repo(out) and not holds_repo(err),
          "the made-up path is in the log or on the console")


def test_a_failed_run(tmp_path, capsys):
    streams = (sys.stdout, sys.stderr)

    def func():
        print("before the error")
        raise ValueError(f"cannot read {REPO}\\data\\x.csv")

    with pytest.raises(SystemExit) as info:
        run_logged("demo", func, seeds=[], settings={}, log_dir=tmp_path, table=TABLE)
    # Read the console at once, so that pytest never shows it.
    out, err = capsys.readouterr()
    check(all(a is b for a, b in zip((sys.stdout, sys.stderr), streams)),
          "the streams were not put back")
    check(info.value.code == 1, "the exit code is not 1")
    check(info.value.__context__ is None and info.value.__cause__ is None,
          "SystemExit carries the exception of func")

    logs = list(tmp_path.iterdir())
    check(len(logs) == 1, "there must be exactly one log")
    text, lines = log_lines(logs[0])
    check(lines[8] == "--- output ---" and lines[9] == "before the error",
          "the first output line is wrong")
    trace = "\n".join(lines[10:-4])
    check(trace.startswith("Traceback (most recent call last):"), "no traceback in the log")
    check("ValueError: cannot read <repo>\\data\\x.csv" in trace, "no scrubbed ValueError in the log")
    check(lines[-4:-2] == ["--- end ---", "status: failed"], "the log does not end as failed")
    check(re.fullmatch(f"end: {STAMP}", lines[-2]) is not None, "no end time")
    check(re.fullmatch(r"seconds: \d+\.\d", lines[-1]) is not None, "no seconds")
    check(out == "before the error\n", "the console did not get the output line")
    check("Traceback (most recent call last):" in err and "ValueError" in err,
          "the traceback is not on stderr")
    check(not holds_repo(text) and not holds_repo(out) and not holds_repo(err),
          "the made-up path is in the log or on the console")


@pytest.mark.parametrize("raised", [KeyboardInterrupt(), SystemExit(0), SystemExit(3)])
def test_keyboard_interrupt_and_system_exit_count_as_failed(tmp_path, capsys, raised):
    streams = (sys.stdout, sys.stderr)

    def func():
        raise raised

    with pytest.raises(SystemExit) as info:
        run_logged("demo", func, seeds=[], settings={}, log_dir=tmp_path, table=TABLE)
    capsys.readouterr()
    check(info.value.code == 1, "the exit code is not 1")
    check(all(a is b for a, b in zip((sys.stdout, sys.stderr), streams)),
          "the streams were not put back")
    _, lines = log_lines(next(tmp_path.iterdir()))
    check(lines[-3] == "status: failed", "the log does not end as failed")
    check(type(raised).__name__ in "\n".join(lines), "the log does not name the exception")


def test_a_last_line_without_a_line_end_is_kept(tmp_path, capsys):
    def func():
        sys.stdout.write("no line end")
        sys.stdout.flush()

    _, path = run_logged("demo", func, seeds=[], settings={}, log_dir=tmp_path, table=TABLE)
    out, _ = capsys.readouterr()
    _, lines = log_lines(path)
    assert lines[9:11] == ["no line end", "--- end ---"]
    assert out == "no line end\n"


def test_a_line_is_scrubbed_whole_even_when_written_in_pieces(tmp_path, capsys):
    def func():
        # The line "data in <REPO>\\x.csv", cut inside the path.
        text = "data in " + REPO + "\\x.csv\n"
        for piece in (text[:19], text[19:31], text[31:-1], text[-1:]):
            sys.stdout.write(piece)
            sys.stdout.flush()

    _, path = run_logged("demo", func, seeds=[], settings={}, log_dir=tmp_path, table=TABLE)
    out, _ = capsys.readouterr()
    _, lines = log_lines(path)
    assert lines[9] == "data in <repo>\\x.csv"
    assert out == "data in <repo>\\x.csv\n"


def test_the_header_is_written_before_func_starts(tmp_path):
    seen = []

    def func():
        logs = list(tmp_path.iterdir())
        seen.append(len(logs) == 1 and logs[0].read_text(encoding="utf-8").endswith("--- output ---\n"))

    run_logged("demo", func, seeds=[], settings={}, log_dir=tmp_path, table=TABLE)
    assert seen == [True]


def test_two_runs_at_the_same_second_give_two_files(tmp_path, monkeypatch):
    fixed = datetime(2026, 12, 5, 9, 30, 0, tzinfo=timezone.utc)
    monkeypatch.setattr(runlog, "_utc_now", lambda: fixed)
    _, first = run_logged("same", lambda: print("one"), seeds=[0], settings={},
                          log_dir=tmp_path, table=TABLE)
    first_text = first.read_text(encoding="utf-8")
    _, second = run_logged("same", lambda: print("two"), seeds=[0], settings={},
                           log_dir=tmp_path, table=TABLE)
    _, third = run_logged("same", lambda: print("three"), seeds=[0], settings={},
                          log_dir=tmp_path, table=TABLE)
    assert [p.name for p in (first, second, third)] == [
        "20261205T093000Z_same.log", "20261205T093000Z_same_2.log", "20261205T093000Z_same_3.log"]
    assert first.read_text(encoding="utf-8") == first_text
    _, lines = log_lines(second)
    assert lines[7] == "start: 2026-12-05T09:30:00Z"
    assert lines[9] == "two"
    assert lines[12] == "end: 2026-12-05T09:30:00Z"


def test_seeds_of_every_allowed_kind(tmp_path):
    for seeds, written in [([], "[]"), ((np.int64(4), 5), "[4, 5]"), (range(2, 4), "[2, 3]"),
                           ([-1, 2**70], f"[-1, {2**70}]")]:
        _, path = run_logged("demo", lambda: None, seeds=seeds, settings={},
                             log_dir=tmp_path, table=TABLE)
        assert log_lines(path)[1][2] == f"seeds: {written}"


def test_the_default_log_dir_is_logs_in_the_project_root(tmp_path, monkeypatch):
    # The project root is replaced, so nothing is written into the real logs/.
    monkeypatch.setattr(runlog, "_project_root", lambda: tmp_path)
    _, path = run_logged("demo", lambda: None, seeds=[], settings={}, table=TABLE)
    check(path.parent == tmp_path / "logs", "the log is not in logs/ of the project root")


@pytest.mark.parametrize(
    ("change", "error"),
    [
        ({"name": ""}, ValueError), ({"name": "A"}, ValueError), ({"name": "a b"}, ValueError),
        ({"name": "a/b"}, ValueError), ({"name": "x" * 61}, ValueError),
        ({"name": "a\n"}, ValueError), ({"name": "\u00e9"}, ValueError),
        ({"name": None}, TypeError), ({"name": 5}, TypeError), ({"name": b"run"}, TypeError),
        ({"func": None}, TypeError), ({"func": "print"}, TypeError), ({"func": 5}, TypeError),
        ({"settings": {"a": {1, 2}}}, ValueError), ({"settings": {"a": object()}}, ValueError),
        ({"settings": {1: "a", "b": 2}}, ValueError),
        ({"settings": None}, TypeError), ({"settings": [("a", 1)]}, TypeError),
        ({"seeds": [0, 1.0]}, TypeError), ({"seeds": [True]}, TypeError),
        ({"seeds": [0, np.float64(2)]}, TypeError), ({"seeds": "01"}, TypeError),
        ({"seeds": {0, 1}}, TypeError), ({"seeds": None}, TypeError), ({"seeds": 3}, TypeError),
        ({"log_dir": 5}, TypeError), ({"table": "x"}, TypeError), ({"table": [("a",)]}, TypeError),
    ],
)
def test_bad_inputs_make_no_file(tmp_path, change, error):
    called = []
    args = dict(name="demo", func=lambda: called.append(1), seeds=[0], settings={"a": 1},
                log_dir=tmp_path / "logs", table=TABLE)
    args.update(change)
    name, func = args.pop("name"), args.pop("func")
    with pytest.raises(error):
        run_logged(name, func, **args)
    assert called == []
    check(list(tmp_path.iterdir()) == [], "a bad input made a file or folder")


def test_name_of_60_characters_is_allowed(tmp_path):
    _, path = run_logged("a" * 60, lambda: None, seeds=[], settings={},
                         log_dir=tmp_path, table=TABLE)
    assert path.name.endswith("_" + "a" * 60 + ".log")


def test_the_git_commit_line(tmp_path, monkeypatch):
    monkeypatch.setattr(runlog, "_git_commit", REAL_GIT_COMMIT)
    _, path = run_logged("demo", lambda: None, seeds=[], settings={},
                         log_dir=tmp_path, table=TABLE)
    assert re.fullmatch(GIT_LINE, log_lines(path)[1][4])


def answers(*results):
    """A stand-in for subprocess.run that gives these results in turn."""
    it = iter(results)

    def fake_run(args, **kwargs):
        result = next(it)
        if isinstance(result, BaseException):
            raise result
        code, out = result
        return subprocess.CompletedProcess(args, code, out, "")

    return fake_run


@pytest.mark.parametrize(
    ("results", "expected"),
    [
        (((0, "a" * 40 + "\n"), (0, "")), "a" * 40),
        (((0, "b" * 40 + "\n"), (0, " M src/x.py\n")), "b" * 40 + " (uncommitted changes)"),
        ((FileNotFoundError("git"),), "unknown"),
        (((128, ""), (128, "")), "unknown"),
        (((0, "not a hash\n"), (0, "")), "unknown"),
        (((0, "c" * 40 + "\n"), (128, "")), "unknown"),
        ((subprocess.TimeoutExpired("git", 60),), "unknown"),
    ],
)
def test_the_git_commit_value(monkeypatch, results, expected):
    monkeypatch.setattr(runlog.subprocess, "run", answers(*results))
    assert REAL_GIT_COMMIT() == expected


def test_environment_variables_are_not_written(tmp_path, monkeypatch):
    monkeypatch.setenv("REPRO_WU_TEST_VALUE", "zq-not-in-the-log-zq")
    _, path = run_logged("demo", lambda: None, seeds=[], settings={},
                         log_dir=tmp_path, table=TABLE)
    assert "zq-not-in-the-log-zq" not in log_lines(path)[0]
