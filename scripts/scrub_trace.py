"""Write a copy of a Claude Code session file with personal strings replaced.

Usage, with the Python of the project, from any folder:

    python scripts/scrub_trace.py SOURCE TARGET
    python scripts/scrub_trace.py --check FILE

SOURCE is a session file of Claude Code, one JSON object per line. TARGET gets
the same lines in the same order. Inside the JSON strings these are replaced:

- Home folders, by <home>. A drive, the folder Users and a name, in any
  letter case, with one or more backslashes or slashes between the parts
  (doubled backslashes are how JSON writes one), also URL-encoded, also in
  the Git Bash form with a drive letter as the first folder, and the Linux and
  macOS forms under home and Users. Home folders of other names count too,
  such as the made-up ones in the tests, because a scanner flags them as
  well. The home folder of this computer is also matched part by part, in
  case it does not lie under Users.
- The user name and the machine name of this computer, as whole words, by
  <user> and <host>. They come from runlog.local_table, and runlog.scrub
  replaces them.
- E-mail addresses, by <email>.
- Keys and tokens of Hugging Face, GitHub, OpenAI, Anthropic, AWS, Google,
  Slack and Stripe, and private keys, by <token>.

The patterns are written in pieces where their text would itself look like a
home folder, an address or a token, so that a scanner of this file finds
none.

Nothing else changes. Only a JSON string that holds a hit is written again,
with json.dumps(ensure_ascii=False), which writes every other character as
Claude Code writes it. Object keys are never changed. After each line the
script checks that the line is valid JSON with the same keys, the same
lengths of lists and the same numbers and other values as before, and it
stops with an error if not. The name of the participant stays: it is public
in LICENSE.

The script prints counts only, never a hit or a line of a file. --check FILE
counts the hits that are left, for each pattern, in the JSON strings of the
file, keys included, and exits with 1 if there is one (Scrubber.hits).

It is tooling, not a run of the study, so it writes no log.
"""

import json
import re
import sys
from collections import Counter
from pathlib import Path, PureWindowsPath

REPO = Path(__file__).resolve().parent.parent

# The package is not installed, so the script takes it from src/ of the repo.
sys.path.insert(0, str(REPO / "src"))

from repro_wu.runlog import local_table, scrub  # noqa: E402

# One or more backslashes or slashes, or one URL-encoded backslash or slash.
SEP = r"(?:\\+|/+|%5c|%2f)"
# A folder name.
NAME = r"[a-z0-9._-]+"
END = r"(?![a-z0-9_])"
USERS, HOME = "users", "home"

# Home folders of any name (see the module docstring).
GENERIC_HOME = (
    rf"(?<![a-z0-9_])[a-z](?::|%3a){SEP}{USERS}{SEP}{NAME}"  # a drive, Users and a name
    rf"|(?<![a-z0-9_])/[a-z]/{USERS}/{NAME}"  # Git Bash
    rf"|(?<![a-z0-9_:]){SEP}{USERS}{SEP}{NAME}"  # Users and a name without a drive, also macOS
    rf"|(?<![a-z0-9_])/{HOME}/{NAME}"  # Linux
)

EMAIL = r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}"

TOKEN = (
    r"(?<![A-Za-z0-9_])h" r"f_[A-Za-z0-9]{20,}"
    r"|(?<![A-Za-z0-9_])gh[pousr]_[A-Za-z0-9]{20,}"
    r"|(?<![A-Za-z0-9_])github_pat_[A-Za-z0-9_]{20,}"
    r"|(?<![A-Za-z0-9_-])s" r"k-[A-Za-z0-9_-]{20,}"
    r"|\bAKIA[0-9A-Z]{16}\b"
    r"|\bAIza[0-9A-Za-z_-]{35}\b"
    r"|\bxox[abprs]-[A-Za-z0-9-]{10,}"
    r"|\b[spr]k_(?:live|test)_[A-Za-z0-9]{10,}"
    r"|-----BEGIN [A-Z ]*PRIVATE KEY-----"
)

# A JSON string in the text of a line, and the colon that follows a key.
STRING = re.compile(r'"(?:[^"\\]|\\.)*"', re.S)
KEY_END = re.compile(r"\s*:")

# The names of the counts, in the order in which they are printed.
KINDS = ("home folder", "user name", "machine name", "e-mail address", "key or token")


class Scrubber:
    """Replaces the personal strings of one computer.

    home is the home folder, users and hosts are the user and machine names.
    The tests give made-up values. main takes them from runlog.local_table.
    """

    def __init__(self, home: str, users, hosts) -> None:
        # The home folder of this computer, part by part, with any separators.
        parts = []
        for part in PureWindowsPath(home).parts:
            part = part.strip("\\/")
            if re.fullmatch(r"[A-Za-z]:", part):
                parts.append(re.escape(part[0]) + r"(?::|%3a)")
            elif part:
                parts.append(re.escape(part))
        own = SEP.join(parts)
        self.home = re.compile(rf"(?<![a-z0-9_]){own}{END}|{GENERIC_HOME}", re.I)
        self.names = [(u, "<user>") for u in users if u] + [(h, "<host>") for h in hosts if h]
        self.email = re.compile(EMAIL)
        self.token = re.compile(TOKEN)
        self._user = self._words([re.escape(u) for u in users if u])
        self._host = self._words([re.escape(h) for h in hosts if h])
        # A quick test whether a JSON string can hold a hit at all. It finds
        # more than the patterns above, never less.
        words = [re.escape(name) for name, _ in self.names]
        self.any = re.compile("|".join([self.home.pattern, *words, EMAIL, TOKEN]), re.I)

    @staticmethod
    def _words(names: list[str]):
        if not names:
            return None
        return re.compile(rf"(?<![A-Za-z0-9_])(?:{'|'.join(names)})(?![A-Za-z0-9_])", re.I)

    def text(self, s: str) -> tuple[str, Counter]:
        """s with every hit replaced, and the number of replacements of each kind."""
        counts = Counter()
        s, counts["home folder"] = self.home.subn("<home>", s)
        before = (s.count("<user>"), s.count("<host>"))
        s = scrub(s, self.names)
        counts["user name"] = s.count("<user>") - before[0]
        counts["machine name"] = s.count("<host>") - before[1]
        s, counts["e-mail address"] = self.email.subn("<email>", s)
        s, counts["key or token"] = self.token.subn("<token>", s)
        return s, counts

    def line(self, line: str) -> tuple[str, Counter]:
        """A line of a session file with the hits in its JSON strings replaced.

        Keys are left as they are. A string without a hit keeps its bytes.
        """
        pieces, pos, counts = [], 0, Counter()
        for m in STRING.finditer(line):
            token = m.group(0)
            if not self.any.search(token) or KEY_END.match(line, m.end()):
                continue
            value = json.loads(token)
            new, found = self.text(value)
            if new != value:
                pieces += [line[pos:m.start()], json.dumps(new, ensure_ascii=False)]
                pos = m.end()
                counts.update(found)
        pieces.append(line[pos:])
        return "".join(pieces), counts

    def hits(self, text: str) -> Counter:
        """The hits of each kind in the text of a session file.

        A line that is JSON is searched in its strings, keys included, as
        they read when decoded. In the raw text a JSON escape can look like
        part of an address: a line break before a Python decorator is written
        as a backslash and n, and that n and the decorator then look like an
        address. A line that is not JSON is searched as it is.
        """
        counts = Counter({kind: 0 for kind in KINDS})
        for line in text.split("\n"):
            if not line:
                continue
            try:
                pieces = list(_strings(json.loads(line)))
            except ValueError:
                pieces = [line]
            for s in pieces:
                counts.update(self._count(s))
        return counts

    def _count(self, s: str) -> Counter:
        return Counter({
            "home folder": len(self.home.findall(s)),
            "user name": len(self._user.findall(s)) if self._user else 0,
            "machine name": len(self._host.findall(s)) if self._host else 0,
            "e-mail address": len(self.email.findall(s)),
            "key or token": len(self.token.findall(s)),
        })


def _strings(value):
    """Every string in a JSON value, keys included."""
    if isinstance(value, dict):
        for key, item in value.items():
            yield key
            yield from _strings(item)
    elif isinstance(value, list):
        for item in value:
            yield from _strings(item)
    elif isinstance(value, str):
        yield value


def same_shape(a, b) -> bool:
    """True if b has the keys, list lengths and non-string values of a."""
    if isinstance(a, dict):
        return isinstance(b, dict) and list(a) == list(b) and all(same_shape(a[k], b[k]) for k in a)
    if isinstance(a, list):
        return isinstance(b, list) and len(a) == len(b) and all(map(same_shape, a, b))
    if isinstance(a, str):
        return isinstance(b, str)
    return type(a) is type(b) and a == b


def scrub_file(source: Path, target: Path, scrubber: Scrubber) -> tuple[int, Counter]:
    """Write the scrubbed copy of source to target. Returns the number of lines and the counts."""
    text = source.read_bytes().decode("utf-8")
    lines = text.split("\n")
    out, counts = [], Counter({kind: 0 for kind in KINDS})
    for number, line in enumerate(lines, 1):
        if not line:
            out.append(line)
            continue
        new, found = scrubber.line(line)
        if new != line and not same_shape(json.loads(line), json.loads(new)):
            raise ValueError(f"line {number} would change in more than its strings")
        out.append(new)
        counts.update(found)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes("\n".join(out).encode("utf-8"))
    return sum(1 for line in lines if line), counts


def personal() -> Scrubber:
    """The scrubber of this computer, from runlog.local_table."""
    table = local_table()
    homes = [s for s, p in table if p == "<home>"]
    return Scrubber(
        str(Path.home()) if not homes else homes[0],
        [s for s, p in table if p == "<user>"],
        [s for s, p in table if p == "<host>"],
    )


def counts_text(counts: Counter) -> str:
    return ", ".join(f"{kind} {counts[kind]}" for kind in KINDS)


def main(argv: list[str]) -> int:
    """Scrub or check. Returns the exit code."""
    if len(argv) == 2 and argv[0] == "--check":
        text = Path(argv[1]).read_bytes().decode("utf-8")
        left = personal().hits(text)
        print(f"lines: {sum(1 for line in text.split(chr(10)) if line)}")
        print(f"left: {counts_text(left)}")
        return 1 if sum(left.values()) else 0
    if len(argv) == 2 and not argv[0].startswith("-"):
        lines, counts = scrub_file(Path(argv[0]), Path(argv[1]), personal())
        print(f"lines: {lines}")
        print(f"replaced: {counts_text(counts)}")
        return 0
    print("usage: python scripts/scrub_trace.py SOURCE TARGET | --check FILE", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
