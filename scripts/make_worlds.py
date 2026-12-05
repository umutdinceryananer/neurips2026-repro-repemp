"""Write the world files of the seeds 0 to 29 into worlds/ (SPEC.md A10.1, A10.3).

Run it with the Python of the project, from any folder:

    python scripts/make_worlds.py

It writes worlds/seed_00.json to worlds/seed_29.json and worlds/hashes.txt,
and prints one line per file, with the name relative to the repo, never an
absolute path (CLAUDE.md rule 10).

It is not a run in the sense of CLAUDE.md rule 8. It has no settings and no
results, and tests/test_world_files.py checks the files against the code. So
it writes no log.
"""

import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent

# The package is not installed, so the script takes it from src/ of the repo.
sys.path.insert(0, str(REPO / "src"))

from repro_wu.world import write_world_files  # noqa: E402


def main() -> int:
    """Write the files into worlds/ of REPO and print their names.

    Returns the exit code: 0, or 1 if a file could not be written. The error
    line names the kind of error only, because the message of an OSError
    holds the absolute path of the file.
    """
    try:
        directory = REPO / "worlds"
        directory.mkdir(exist_ok=True)
        names = write_world_files(directory)
    except OSError as exc:
        print(f"failed: {type(exc).__name__}: {exc.strerror}", file=sys.stderr)
        return 1
    for name in names:
        print(f"wrote worlds/{name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
