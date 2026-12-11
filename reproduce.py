"""The single entry point: run the whole study and build its tables.

Usage, from any folder, with the Python of the project:

    python reproduce.py [--jobs N] [--tables-only]

Without --tables-only it runs scripts/fixed_levels.py and then
scripts/level_rules.py for each of the four regimes, eight runs in all, as
child processes of the same Python, at most N at a time (default 1). Then it
writes results/run_info.json and runs scripts/table6.py and
scripts/verdict.py, one after the other. With --tables-only it runs only
these two, from the result files that are there.

If a child fails, no new child is started and no table is built. Children
that are still running are waited for, so that their logs are complete. Then
the program stops with exit code 1.

results/run_info.json has the wall time of the eight runs in minutes, the
number of jobs, the number of logical cores, the name of the operating system
and the versions of Python and numpy. It holds no machine name, no user name
and no path. It is written before the two table scripts, so that
scripts/verdict.py can put the run time into results.json.

Every child writes its full output to its own log under logs/. This program
goes through run_logged too, so its own output, with the start and the end of
every child, is in a log of its own (CLAUDE.md rule 8).
"""

import argparse
import json
import os
import platform
import subprocess
import sys
import tempfile
import time
from pathlib import Path

REPO = Path(__file__).resolve().parent

# The package is not installed, so the program takes it from src/ of the repo.
sys.path.insert(0, str(REPO / "src"))

import numpy as np  # noqa: E402

from repro_wu.regimes import REGIMES  # noqa: E402
from repro_wu.runlog import run_logged  # noqa: E402
from repro_wu.world import SEEDS  # noqa: E402

RESULTS = REPO / "results"

# The run scripts, each for every regime, and the table scripts. A child gets
# its script as a path relative to the project root, which is its folder, so
# that its log names the command as before.
RUN_SCRIPTS = ("scripts/fixed_levels.py", "scripts/level_rules.py")
TABLE_SCRIPTS = ("scripts/table6.py", "scripts/verdict.py")

# How often the program looks whether a child has ended, in seconds.
POLL = 0.5


def parse(argv: list[str]) -> argparse.Namespace:
    """The options of the command line. SystemExit with the usage for anything else."""
    parser = argparse.ArgumentParser(prog="reproduce.py", description=__doc__.splitlines()[0])
    parser.add_argument("--jobs", type=int, default=1, metavar="N",
                        help="the largest number of runs at the same time (default 1)")
    parser.add_argument("--tables-only", action="store_true",
                        help="only build the tables from the result files that are there")
    args = parser.parse_args(argv)
    if args.jobs < 1:
        parser.error("--jobs must be 1 or larger")
    return args


def command(script: str, *args: str) -> list[str]:
    """The command of a child: the same Python, the script and its arguments."""
    return [sys.executable, script, *args]


def run_jobs(jobs: list[tuple[str, ...]], n: int) -> bool:
    """Run the jobs in the order given, at most n at a time. True if all succeed.

    A job is a script and its arguments, and its child runs command(*job).
    After the first failure no new job is started. The jobs that run are
    waited for. The output of a child goes to a temporary file. When the child
    ends, one line says how it went, and the log that it names. The whole
    output is printed only if the child failed.
    """
    pending = list(jobs)
    running = []
    ok = True
    # After a failure the commands that did not start stay unstarted.
    while running or (ok and pending):
        while ok and pending and len(running) < n:
            job = pending.pop(0)
            out = tempfile.TemporaryFile()
            child = subprocess.Popen(command(*job), cwd=REPO, stdout=out, stderr=subprocess.STDOUT)
            running.append((" ".join(job), child, out, time.perf_counter()))
            print(f"started: {running[-1][0]}")
        time.sleep(POLL)
        for item in list(running):
            name, child, out, start = item
            if child.poll() is None:
                continue
            running.remove(item)
            out.seek(0)
            text = out.read().decode("utf-8", errors="replace")
            out.close()
            minutes = (time.perf_counter() - start) / 60
            logs = [line for line in text.splitlines() if line.startswith("log: ")]
            named = f", {logs[-1]}" if logs else ""
            print(f"ended: {name}, exit code {child.returncode}, {minutes:.1f} min{named}")
            if child.returncode != 0:
                ok = False
                print(f"--- output of {name} ---")
                print(text, end="" if text.endswith("\n") else "\n")
                print("--- end of that output ---")
    return ok


def run_info(minutes: float, jobs: int) -> dict:
    """The facts of results/run_info.json. No machine name, no user name, no path."""
    return {
        "wall_time_min": round(minutes, 1),
        "jobs": jobs,
        "logical_cores": os.cpu_count(),
        "os": platform.system(),
        "python": platform.python_version(),
        "numpy": np.__version__,
    }


def main(argv: list[str]) -> None:
    """Run what the options ask for. RuntimeError if a child fails."""
    args = parse(argv)
    if not args.tables_only:
        start = time.perf_counter()
        jobs = [(script, regime) for script in RUN_SCRIPTS for regime in REGIMES]
        if not run_jobs(jobs, args.jobs):
            raise RuntimeError("a run failed, so no further run was started and no table was built")
        info = run_info((time.perf_counter() - start) / 60, args.jobs)
        RESULTS.mkdir(exist_ok=True)
        (RESULTS / "run_info.json").write_text(json.dumps(info, indent=2) + "\n", encoding="ascii", newline="\n")
        print(f"wrote results/run_info.json: {info['wall_time_min']} min with {args.jobs} jobs")
    for script in TABLE_SCRIPTS:
        if not run_jobs([(script,)], 1):
            raise RuntimeError(f"{script} failed, so no further table was built")
    print("done")


if __name__ == "__main__":
    options = parse(sys.argv[1:])
    _, log = run_logged(
        "reproduce",
        lambda: main(sys.argv[1:]),
        seeds=SEEDS,
        settings={
            "jobs": options.jobs,
            "tables only": options.tables_only,
            "run scripts": [f"{s} {r}" for s in RUN_SCRIPTS for r in REGIMES],
            "table scripts": list(TABLE_SCRIPTS),
        },
    )
    print(f"log: logs/{log.name}")
