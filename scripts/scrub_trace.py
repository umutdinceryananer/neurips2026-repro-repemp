"""Write a copy of a Claude Code session file with personal strings replaced.

Usage, with the Python of the project, from any folder:

    python scripts/scrub_trace.py SOURCE TARGET [--connectors FILE]
    python scripts/scrub_trace.py --check FILE [--connectors FILE]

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
- Account ids, by <account id>: the values of the keys accountUuid,
  organizationUuid and account, and every other place where one of these
  values stands, such as a list of organizations. The values of the key
  credential are labels and stay.
- Connectors of the account that have nothing to do with the work. Their
  names come from a local JSON file, so that the published code does not
  name them: by default _trace/connectors.json in the project root, which
  git does not track (see load_connectors). A tool name of such a connector
  is replaced by <connector tool>, wherever it stands. A string or a line that
  is only the name of such a connector, as in a list of names, is replaced by
  <connector>. An instruction block, from a line "## <name>" to the next line
  that starts with # or with </ (the closing tag around the instructions), or
  to the end of the string, is replaced by the one line <connector
  instructions>. Blank lines at the end of a block stay. Without the file
  the script uses no connector rules and says so.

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
file, keys included, and exits with 1 if there is one (Scrubber.hits). It
also counts, for each record type, the words of the list "words" in the
connector file. They do not change the exit code, because such a word can
stand in text that is not about the connectors, for example in a prompt that
names them.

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
COLON = re.compile(r"\s*:\s*")

# Keys whose values are account ids, and keys whose lists hold account ids.
ACCOUNT_KEYS = ("accountUuid", "organizationUuid", "account")
ACCOUNT_LIST_KEYS = ("preCompactOrganizations",)

# The placeholders of the account and connector rules.
ACCOUNT = "<account id>"
TOOL = "<connector tool>"
CONNECTOR = "<connector>"
INSTRUCTIONS = "<connector instructions>"

# The local list of the connectors to remove, which git does not track.
CONNECTORS = REPO / "_trace" / "connectors.json"

# The names of the counts, in the order in which they are printed.
KINDS = (
    "home folder", "user name", "machine name", "e-mail address", "key or token",
    "account id", "connector tool", "connector name", "connector instructions",
)


def load_connectors(path: Path) -> dict | None:
    """The connector list of a JSON file, or None if the file is missing.

    The file has three lists of strings: "tool_servers", the part of a tool
    name between mcp__ and the next __; "names", the names of the connectors
    as instruction headings and lists show them; and "words", the words that
    the check counts. ValueError if a list is missing or not a list of strings.
    """
    if not path.exists():
        return None
    data = json.loads(path.read_text(encoding="utf-8"))
    for key in ("tool_servers", "names", "words"):
        if not isinstance(data.get(key), list) or not all(isinstance(x, str) and x for x in data[key]):
            raise ValueError(f"the connector file needs a list of strings {key!r}")
    return {key: list(data[key]) for key in ("tool_servers", "names", "words")}


class Scrubber:
    """Replaces the personal strings of one computer.

    home is the home folder, users and hosts are the user and machine names.
    The tests give made-up values. main takes them from runlog.local_table.
    connectors is the list of load_connectors, or None for no connector
    rules. scrub_file gives the account ids that it finds in a file to
    set_account_values.
    """

    def __init__(self, home: str, users, hosts, connectors: dict | None = None) -> None:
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
        self.connectors = connectors or {"tool_servers": [], "names": [], "words": []}
        servers = "|".join(re.escape(s) for s in self.connectors["tool_servers"])
        self.tool = re.compile(rf"(?<![A-Za-z0-9_])mcp__(?:{servers})__[A-Za-z0-9_-]+") if servers else None
        self.connector_names = set(self.connectors["names"])
        self.headings = {"## " + name for name in self.connectors["names"]}
        self.set_account_values(())

    def set_account_values(self, values) -> None:
        """The account ids to replace wherever they stand, besides the values of the account keys."""
        self.account_values = sorted({v for v in values if v and v != ACCOUNT}, key=len, reverse=True)
        self.account = re.compile("|".join(map(re.escape, self.account_values))) if self.account_values else None
        # A quick test whether a JSON string can hold a hit at all. It finds
        # more than the patterns, never less.
        words = [re.escape(name) for name, _ in self.names]
        more = [*map(re.escape, self.account_values), *map(re.escape, self.connectors["names"])]
        more += ["mcp__" + re.escape(s) for s in self.connectors["tool_servers"]]
        self.any = re.compile("|".join([self.home.pattern, *words, EMAIL, TOKEN, *more]), re.I)

    @staticmethod
    def _words(names: list[str]):
        if not names:
            return None
        return re.compile(rf"(?<![A-Za-z0-9_])(?:{'|'.join(names)})(?![A-Za-z0-9_])", re.I)

    def text(self, s: str) -> tuple[str, Counter]:
        """s with every hit replaced, and the number of replacements of each kind."""
        counts = Counter()
        if self.account:
            s, counts["account id"] = self.account.subn(ACCOUNT, s)
        s, found = self.connector_text(s)
        counts.update(found)
        s, counts["home folder"] = self.home.subn("<home>", s)
        before = (s.count("<user>"), s.count("<host>"))
        s = scrub(s, self.names)
        counts["user name"] = s.count("<user>") - before[0]
        counts["machine name"] = s.count("<host>") - before[1]
        s, counts["e-mail address"] = self.email.subn("<email>", s)
        s, counts["key or token"] = self.token.subn("<token>", s)
        return s, counts

    def connector_text(self, s: str) -> tuple[str, Counter]:
        """s with the instruction blocks, names and tool names of the listed connectors replaced."""
        counts = Counter()
        if not self.connector_names and not self.tool:
            return s, counts
        rows, out, i = s.split("\n"), [], 0
        while i < len(rows):
            if rows[i] in self.headings:
                # The block runs to the next heading, to a closing tag or to the end.
                j = i + 1
                while j < len(rows) and not rows[j].startswith(("#", "</")):
                    j += 1
                k = j
                while k > i + 1 and not rows[k - 1].strip():
                    k -= 1
                out += [INSTRUCTIONS, *rows[k:j]]
                counts["connector instructions"] += 1
                i = j
                continue
            if rows[i] in self.connector_names:
                out.append(CONNECTOR)
                counts["connector name"] += 1
            else:
                out.append(rows[i])
            i += 1
        s = "\n".join(out)
        if self.tool:
            s, counts["connector tool"] = self.tool.subn(TOOL, s)
        return s, counts

    def line(self, line: str) -> tuple[str, Counter]:
        """A line of a session file with the hits in its JSON strings replaced.

        Keys are left as they are. A string without a hit keeps its bytes. The
        value of an account key is replaced as a whole.
        """
        pieces, pos, counts = [], 0, Counter()
        account_key_end = None
        for m in STRING.finditer(line):
            token = m.group(0)
            if KEY_END.match(line, m.end()):
                # A key. Remember where it ends if it is an account key.
                account_key_end = m.end() if token[1:-1] in ACCOUNT_KEYS else None
                continue
            if account_key_end is not None and COLON.fullmatch(line, account_key_end, m.start()):
                account_key_end = None
                if json.loads(token) != ACCOUNT:
                    pieces += [line[pos:m.start()], json.dumps(ACCOUNT)]
                    pos = m.end()
                    counts["account id"] += 1
                continue
            account_key_end = None
            if not self.any.search(token):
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
        for _, key, s in _records(text):
            counts.update(self._count(s))
            if key in ACCOUNT_KEYS + ACCOUNT_LIST_KEYS and s != ACCOUNT:
                counts["account id"] += 1
        return counts

    def words(self, text: str) -> Counter:
        """How often each word of the connector list stands in the strings, by (word, record type)."""
        found = Counter()
        for record_type, _, s in _records(text):
            for word in self.connectors["words"]:
                if word in s:
                    found[(word, record_type)] += s.count(word)
        return found

    def _count(self, s: str) -> Counter:
        rows = s.split("\n")
        return Counter({
            "home folder": len(self.home.findall(s)),
            "user name": len(self._user.findall(s)) if self._user else 0,
            "machine name": len(self._host.findall(s)) if self._host else 0,
            "e-mail address": len(self.email.findall(s)),
            "key or token": len(self.token.findall(s)),
            "connector tool": len(self.tool.findall(s)) if self.tool else 0,
            "connector name": sum(row in self.connector_names for row in rows),
            "connector instructions": sum(row in self.headings for row in rows),
        })


def _records(text: str):
    """(record type, key, string) for every string of every line, keys included.

    key is the key whose value holds the string, or the key of the list that
    holds it, and None for a key itself. A line that is not JSON gives the
    whole line, with no record type and no key.
    """
    for line in text.split("\n"):
        if not line:
            continue
        try:
            record = json.loads(line)
        except ValueError:
            yield None, None, line
            continue
        record_type = record.get("type") if isinstance(record, dict) else None
        for key, s in _keyed_strings(record):
            yield record_type, key, s


def _keyed_strings(value, key=None):
    """(key, string) for every string in a JSON value, keys included, as _records describes."""
    if isinstance(value, dict):
        for name, item in value.items():
            yield None, name
            yield from _keyed_strings(item, name)
    elif isinstance(value, list):
        for item in value:
            yield from _keyed_strings(item, key)
    elif isinstance(value, str):
        yield key, value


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
    # First pass: the account ids, so that they are found also where they
    # stand without their key.
    scrubber.set_account_values(s for _, key, s in _records(text) if key in ACCOUNT_KEYS)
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


def personal(connectors: dict | None = None) -> Scrubber:
    """The scrubber of this computer, from runlog.local_table, with the connector list."""
    table = local_table()
    homes = [s for s, p in table if p == "<home>"]
    return Scrubber(
        str(Path.home()) if not homes else homes[0],
        [s for s, p in table if p == "<user>"],
        [s for s, p in table if p == "<host>"],
        connectors,
    )


def counts_text(counts: Counter) -> str:
    return ", ".join(f"{kind} {counts[kind]}" for kind in KINDS)


def words_text(scrubber: Scrubber, found: Counter) -> str:
    """Each word of the connector list with its count, and the counts by record type."""
    parts = []
    for word in scrubber.connectors["words"]:
        by_type = {t: n for (w, t), n in found.items() if w == word}
        detail = ", ".join(f"{t} {n}" for t, n in sorted(by_type.items(), key=lambda x: str(x[0])))
        parts.append(f"{word} {sum(by_type.values())}" + (f" ({detail})" if detail else ""))
    return "; ".join(parts)


def main(argv: list[str]) -> int:
    """Scrub or check. Returns the exit code."""
    argv, connectors_file = list(argv), CONNECTORS
    if len(argv) >= 2 and argv[-2] == "--connectors":
        connectors_file = Path(argv[-1])
        argv = argv[:-2]
    usage = "usage: python scripts/scrub_trace.py SOURCE TARGET | --check FILE, each with [--connectors FILE]"
    if len(argv) != 2 or (argv[0].startswith("-") and argv[0] != "--check"):
        print(usage, file=sys.stderr)
        return 2
    connectors = load_connectors(connectors_file)
    scrubber = personal(connectors)
    print(f"connector list: {'given' if connectors else 'none, so no connector rules'}")
    if argv[0] == "--check":
        text = Path(argv[1]).read_bytes().decode("utf-8")
        left = scrubber.hits(text)
        print(f"lines: {sum(1 for line in text.split(chr(10)) if line)}")
        print(f"left: {counts_text(left)}")
        if connectors:
            print(f"words, not counted for the exit code: {words_text(scrubber, scrubber.words(text))}")
        return 1 if sum(left.values()) else 0
    lines, counts = scrub_file(Path(argv[0]), Path(argv[1]), scrubber)
    print(f"lines: {lines}")
    print(f"replaced: {counts_text(counts)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
