"""The run log helper (CLAUDE.md rules 8 and 10).

Rule 8 wants the full output of every run under logs/, with the command, the
seeds, the settings, the git commit and the start and end time. Rule 10
wants no local user path and no user name in anything we publish, and the
console output of this project is published too. run_logged does both: it
writes the log and scrubs every line of it, and the console gets the same
scrubbed lines.

This is tooling, not a design choice of the reproduction, so it has no
SPEC.md entry.

scrub replaces the strings of a table by placeholders. local_table gives the
table of this machine: the project root, the home folder, the Python
folders, the temporary folder, the user name and the computer name.
Environment variables are never written.
"""

import getpass
import json
import os
import platform
import re
import subprocess
import sys
import tempfile
import time
import traceback
from collections.abc import Callable
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from repro_wu.checks import whole_number

# A run name: 1 to 60 characters from a-z, 0-9, "_" and "-".
_NAME = re.compile(r"[a-z0-9_-]{1,60}")


def scrub(text: str, table) -> str:
    """Replace every string of table in text by its placeholder (CLAUDE.md rule 10).

    table is a list of (string, placeholder) pairs. A string that holds "\\"
    or "/" is a path. It is matched in three spellings: as given, with every
    "\\" written as "/", and with every "\\" doubled. Any other string is a
    name, matched only as a whole word: no letter, digit or "_" right before
    or after it. Letter case is ignored. Empty strings are skipped.

    All strings are replaced in one pass from left to right. Where several
    strings start at the same place, the longest one wins, so the project
    root is replaced before the home folder it lies in. Replaced text is not
    searched again, so a name such as "repo" never changes the placeholder
    "<repo>". Where the same string appears twice in table, the first entry
    wins. A text with no match comes back unchanged.
    """
    if not isinstance(text, str):
        raise TypeError(f"text must be a str, got {type(text).__name__}")
    return _scrubber(_check_table(table))(text)


def local_table() -> list[tuple[str, str]]:
    """The scrub table of this machine, built when it is called (CLAUDE.md rule 10).

    - the project root, the folder two levels above src/repro_wu: "<repo>"
    - Path.home(): "<home>"
    - sys.prefix, sys.base_prefix, sys.exec_prefix and the folder of
      sys.executable: "<python>"
    - tempfile.gettempdir(): "<tmp>"
    - the user name, from getpass.getuser() and from USERNAME and USER when
      they are set: "<user>"
    - the computer name, from platform.node() and from COMPUTERNAME and
      HOSTNAME when they are set: "<host>"

    Every path goes in twice, as written and resolved. A value that cannot
    be found on this machine is left out.
    """
    table: list[tuple[str, str]] = []

    def add_path(get, placeholder):
        try:
            path = Path(get())
        except (OSError, RuntimeError, KeyError):
            return
        if not str(path) or str(path) == ".":
            return
        table.append((str(path), placeholder))
        try:
            table.append((str(path.resolve()), placeholder))
        except (OSError, RuntimeError):
            pass

    def add_name(get, placeholder):
        try:
            value = get()
        except (OSError, KeyError, ImportError):
            return
        if value:
            table.append((value, placeholder))

    add_path(lambda: Path(__file__).parent.parent.parent, "<repo>")
    add_path(Path.home, "<home>")
    add_path(lambda: sys.prefix, "<python>")
    add_path(lambda: sys.base_prefix, "<python>")
    add_path(lambda: sys.exec_prefix, "<python>")
    if sys.executable:
        add_path(lambda: Path(sys.executable).parent, "<python>")
    add_path(tempfile.gettempdir, "<tmp>")
    add_name(getpass.getuser, "<user>")
    add_name(lambda: os.environ.get("USERNAME"), "<user>")
    add_name(lambda: os.environ.get("USER"), "<user>")
    add_name(platform.node, "<host>")
    add_name(lambda: os.environ.get("COMPUTERNAME"), "<host>")
    add_name(lambda: os.environ.get("HOSTNAME"), "<host>")
    return table


def run_logged(
    name: str,
    func: Callable[[], object],
    *,
    seeds,
    settings: dict,
    log_dir=None,
    table=None,
) -> tuple[object, Path]:
    """Run func() and write its full output to a new log (CLAUDE.md rules 8 and 10).

    name has 1 to 60 characters from a-z, 0-9, "_" and "-". func is called
    without arguments. seeds is a list, tuple or range of whole numbers, and
    may be empty. settings is a dict that json.dumps can write. log_dir is
    logs/ in the project root by default, and is made if it is missing.
    table is the scrub table, local_table() by default. All inputs are
    checked before any file or folder is made: TypeError for a wrong type,
    ValueError for a wrong value.

    The log is <YYYYMMDD>T<HHMMSS>Z_<name>.log, from the UTC start time, with
    "_2", "_3", ... before ".log" if that file exists. No log is ever
    overwritten. The header is written before func starts. While func runs,
    every line it writes to stdout or stderr is scrubbed, written to the log
    and written to the stream that was there before.

    Returns (the result of func, the path of the log). If func raises any
    exception, KeyboardInterrupt and SystemExit included, the scrubbed
    traceback goes to the log and to stderr, the log is closed with
    "status: failed", and SystemExit(1) is raised. The exception itself is
    not raised again, because Python would then print its traceback with
    local paths.
    """
    if not isinstance(name, str):
        raise TypeError(f"name must be a str, got {type(name).__name__}")
    if not _NAME.fullmatch(name):
        raise ValueError(f"name must have 1 to 60 characters from a-z, 0-9, _ and -, got {name!r}")
    if not callable(func):
        raise TypeError(f"func must be callable, got {type(func).__name__}")
    if not isinstance(seeds, (list, tuple, range)):
        raise TypeError(f"seeds must be a list, tuple or range, got {type(seeds).__name__}")
    seeds = [whole_number(seed, "seed") for seed in seeds]
    if not isinstance(settings, dict):
        raise TypeError(f"settings must be a dict, got {type(settings).__name__}")
    try:
        settings_json = json.dumps(settings, sort_keys=True)
    except (TypeError, ValueError, RecursionError) as exc:
        raise ValueError(f"settings cannot be written as JSON: {exc}") from None
    if log_dir is None:
        log_dir = _project_root() / "logs"
    elif isinstance(log_dir, (str, os.PathLike)):
        log_dir = Path(log_dir)
    else:
        raise TypeError(f"log_dir must be a path or None, got {type(log_dir).__name__}")
    table = local_table() if table is None else _check_table(table)
    clean = _scrubber(table)

    start = _utc_now()
    clock = time.perf_counter()
    log_dir.mkdir(parents=True, exist_ok=True)
    path, log = _new_log(log_dir, f"{start:%Y%m%dT%H%M%SZ}_{name}")
    with log:
        header = (
            ("name", name),
            ("command", " ".join(sys.argv)),
            ("seeds", json.dumps(seeds)),
            ("settings", settings_json),
            ("git commit", _git_commit()),
            ("python", platform.python_version()),
            ("numpy", np.__version__),
            ("start", f"{start:%Y-%m-%dT%H:%M:%SZ}"),
        )
        for key, value in header:
            log.write(f"{key}: {clean(value)}\n")
        log.write("--- output ---\n")
        log.flush()

        old_out, old_err = sys.stdout, sys.stderr
        out = _ScrubbedLines(clean, log, old_out)
        err = _ScrubbedLines(clean, log, old_err)
        failure = None
        try:
            sys.stdout, sys.stderr = out, err
            result = func()
        except BaseException:  # also KeyboardInterrupt and SystemExit
            failure = clean(traceback.format_exc())
        finally:
            sys.stdout, sys.stderr = old_out, old_err
            out.close_line()
            err.close_line()
        if failure is not None:
            log.write(failure)
            log.flush()
            old_err.write(failure)
            old_err.flush()
        end = _utc_now()
        log.write("--- end ---\n")
        log.write(f"status: {'ok' if failure is None else 'failed'}\n")
        log.write(f"end: {end:%Y-%m-%dT%H:%M:%SZ}\n")
        log.write(f"seconds: {time.perf_counter() - clock:.1f}\n")
    # Raised here, outside the except block, so that it carries no
    # traceback of func as its context.
    if failure is not None:
        raise SystemExit(1)
    return result, path


def _utc_now() -> datetime:
    """The current UTC time. Tests replace this function."""
    return datetime.now(timezone.utc)


def _project_root() -> Path:
    """The folder two levels above src/repro_wu."""
    return Path(__file__).resolve().parent.parent.parent


def _new_log(log_dir: Path, stem: str):
    """Make a new log file and return (path, open file). Never overwrites."""
    k = 1
    while True:
        path = log_dir / (f"{stem}.log" if k == 1 else f"{stem}_{k}.log")
        try:
            # "x" makes the file and fails if it exists.
            return path, open(path, "x", encoding="utf-8", newline="\n")
        except FileExistsError:
            k += 1


def _git_commit() -> str:
    """HEAD of the project, with " (uncommitted changes)" if tracked files differ.

    "unknown" if git cannot be run or does not answer as expected.
    """
    root = _project_root()
    try:
        head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=root,
                              capture_output=True, text=True, timeout=60)
        status = subprocess.run(["git", "status", "--porcelain", "--untracked-files=no"],
                                cwd=root, capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.SubprocessError):
        return "unknown"
    commit = head.stdout.strip()
    if head.returncode != 0 or status.returncode != 0 or not re.fullmatch(r"[0-9a-f]{40}", commit):
        return "unknown"
    return commit + (" (uncommitted changes)" if status.stdout.strip() else "")


def _check_table(table) -> list[tuple[str, str]]:
    if not isinstance(table, (list, tuple)):
        raise TypeError(f"table must be a list of (string, placeholder) pairs, got {type(table).__name__}")
    checked = []
    for entry in table:
        if not (isinstance(entry, (list, tuple)) and len(entry) == 2
                and all(isinstance(part, str) for part in entry)):
            raise TypeError("every entry of table must be a pair of str")
        checked.append((entry[0], entry[1]))
    return checked


def _scrubber(table: list[tuple[str, str]]) -> Callable[[str], str]:
    """A function that scrubs a text with table, as scrub describes."""
    entries = []
    seen = set()
    for string, placeholder in table:
        if not string:
            continue
        is_path = "\\" in string or "/" in string
        spellings = (
            (string, string.replace("\\", "/"), string.replace("\\", "\\\\")) if is_path else (string,)
        )
        for spelling in spellings:
            if spelling.casefold() not in seen:
                seen.add(spelling.casefold())
                entries.append((spelling, placeholder, is_path))
    if not entries:
        return lambda text: text
    # Longest first, so that it wins where several start at the same place.
    # The sort is stable, so equal lengths keep the order of the table.
    entries.sort(key=lambda entry: len(entry[0]), reverse=True)
    parts = [
        f"({re.escape(s)})" if is_path else rf"(?<!\w)({re.escape(s)})(?!\w)"
        for s, _, is_path in entries
    ]
    pattern = re.compile("|".join(parts), re.IGNORECASE)
    placeholders = [placeholder for _, placeholder, _ in entries]
    return lambda text: pattern.sub(lambda m: placeholders[m.lastindex - 1], text)


class _ScrubbedLines:
    """Stands in for sys.stdout or sys.stderr while func runs.

    It collects text up to a line end ("\\n"), scrubs the full line, writes
    it to the log, flushes the log and writes the same line to the stream
    that was there before. Text without a line end waits, also on flush, so
    that a path is never cut in two before it is scrubbed. close_line writes
    a last line without a line end, with "\\n" added.
    """

    def __init__(self, clean, log, stream):
        self._clean = clean
        self._log = log
        self._stream = stream
        self._pending = ""
        self.encoding = getattr(stream, "encoding", None) or "utf-8"
        self.errors = getattr(stream, "errors", None) or "strict"

    def write(self, text: str) -> int:
        if not isinstance(text, str):
            raise TypeError(f"write() argument must be str, not {type(text).__name__}")
        self._pending += text
        while "\n" in self._pending:
            line, self._pending = self._pending.split("\n", 1)
            self._emit(line + "\n")
        return len(text)

    def flush(self) -> None:
        self._log.flush()
        self._stream.flush()

    def close_line(self) -> None:
        if self._pending:
            line, self._pending = self._pending, ""
            self._emit(line + "\n")

    def isatty(self) -> bool:
        return False

    def writable(self) -> bool:
        return True

    def _emit(self, line: str) -> None:
        line = self._clean(line)
        self._log.write(line)
        self._log.flush()
        self._stream.write(line)
        self._stream.flush()
