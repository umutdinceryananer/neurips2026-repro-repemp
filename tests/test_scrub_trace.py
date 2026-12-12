"""Tests for scripts/scrub_trace.py.

Every personal string here is made up, and every home folder, e-mail address
and token is built from parts, so that the text of this file holds none: a
scanner for personal data would flag them.
"""

import importlib.util
import json
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent

B = "\\"  # one backslash
DRIVE, USERS, NAME = "C:", "Users", "Someone"
HOME = B.join([DRIVE, USERS, NAME])
HOST = "BOX-7"
EMAIL = "jane.q" + "@" + "example" + ".org"
HF = "hf" + "_" + "A1b2C3d4" * 5
GH = "gh" + "p_" + "Z9y8X7w6" * 5
PAT = "github" + "_pat_" + "11AB22CD33" * 3
SK = "s" + "k-ant-api03-" + "Qw3rTy" * 6
AWS = "AK" + "IA" + "ABCDEFGHIJKLMNOP"
GOOGLE = "AI" + "za" + "B" * 35
SLACK = "xo" + "xb-" + "1234-5678-abcdef"
STRIPE = "s" + "k_live_" + "abcdef123456"
PRIVATE = "-----BEGIN " + "RSA PRIVATE KEY-----"


def load():
    spec = importlib.util.spec_from_file_location("scrub_trace", REPO / "scripts" / "scrub_trace.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture
def scrubber():
    return load().Scrubber(HOME, [NAME], [HOST])


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        (HOME + B + "x", "<home>" + B + "x"),
        (HOME.replace(B, B * 2) + B * 2 + "x", "<home>" + B * 2 + "x"),  # as inside JSON
        (HOME.replace(B, B * 4) + B * 4 + "x", "<home>" + B * 4 + "x"),  # JSON inside JSON
        (HOME.replace(B, "/") + "/x", "<home>/x"),
        (HOME.upper() + B + "x", "<home>" + B + "x"),
        (HOME.lower() + B + "x", "<home>" + B + "x"),
        ("/c/" + USERS + "/" + NAME + "/x", "<home>/x"),  # Git Bash
        ("C%3A%5C" + USERS + "%5C" + NAME + "%5Cx", "<home>%5Cx"),  # URL-encoded
        ("c%3a%2f" + USERS.lower() + "%2f" + NAME.lower(), "<home>"),
        ("file:///" + HOME.replace(B, "/") + "/x", "file:///<home>/x"),
        ("see " + HOME + B + "a.txt now", "see <home>" + B + "a.txt now"),
        (B.join([DRIVE, USERS, "other", "x"]), "<home>" + B + "x"),  # another name
        ("/".join(["", "home", "alice", "x"]), "<home>/x"),  # Linux
        ("/".join(["", USERS, "carol", "x"]), "<home>/x"),  # macOS
    ],
)
def test_every_spelling_of_a_home_folder(scrubber, text, expected):
    new, counts = scrubber.text(text)
    assert new == expected
    assert counts["home folder"] == 1


def test_a_home_folder_that_is_not_under_users():
    home = B.join(["D:", "Profiles", "someone"])
    scrubber = load().Scrubber(home, ["someone"], [])
    assert scrubber.text(home + B + "x")[0] == "<home>" + B + "x"
    assert scrubber.text(home.replace(B, B * 2))[0] == "<home>"
    assert scrubber.text("d%3a%5cprofiles%5csomeone")[0] == "<home>"


def test_names_as_whole_words(scrubber):
    new, counts = scrubber.text("Someone wrote this on box-7, not someones or someone_else")
    assert new == "<user> wrote this on <host>, not someones or someone_else"
    assert (counts["user name"], counts["machine name"]) == (1, 1)
    # A placeholder that is already there does not count again.
    assert scrubber.text("<user> and SOMEONE")[1]["user name"] == 1


def test_e_mail_addresses(scrubber):
    other = "a.b-c+d" + "@" + "mail.example.co.uk"
    new, counts = scrubber.text(f"write to {EMAIL} or <{other}>.")
    assert new == "write to <email> or <<email>>."
    assert counts["e-mail address"] == 2
    for text in ("@pytest.mark.parametrize", "user" + "@" + "localhost", "numpy==2.5.5"):
        assert scrubber.text(text) == (text, scrubber.text(text)[1])
        assert scrubber.text(text)[1]["e-mail address"] == 0


def test_keys_and_tokens(scrubber):
    for token in (HF, GH, PAT, SK, AWS, GOOGLE, SLACK, STRIPE, PRIVATE):
        new, counts = scrubber.text(f"key: {token} end")
        assert new == "key: <token> end", token[:4]
        assert counts["key or token"] == 1
    for text in ("task-notification-with-a-long-tail-of-words", "hf" + "_short", "the hf" + "_ prefix",
                 "risk-" + "a" * 30):
        assert scrubber.text(text)[0] == text


def test_the_name_of_the_participant_stays(scrubber):
    text = "Copyright (c) 2026 Jane Q. Example"
    assert scrubber.text(text)[0] == text


def test_a_line_keeps_every_other_byte(scrubber):
    # A line as Claude Code writes it: compact, non-ASCII as it is, numbers
    # as JavaScript writes them. The key holds the user name and stays.
    line = (
        '{"type":"user","n":1e-7,"big":12345678901234567890,"ok":true,"none":null,'
        '"message":{"content":[{"text":"line\\none \\u001b[0m ç \U0001f600  "},'
        '{"path":"' + HOME.replace(B, B * 2) + B * 2 + 'repo"}]},"' + NAME + '":"key stays"}'
    )
    json.loads(line)
    new, counts = scrubber.line(line)
    assert new == line.replace(HOME.replace(B, B * 2), "<home>")
    assert counts["home folder"] == 1 and counts["user name"] == 0
    assert scrubber.line('{"a":"nothing","b":[1,2.50,"x"]}') == ('{"a":"nothing","b":[1,2.50,"x"]}', {})


def test_same_shape():
    same_shape = load().same_shape
    assert same_shape({"a": [1, "x"], "b": None}, {"a": [1, "y"], "b": None})
    assert not same_shape({"a": 1, "b": 2}, {"b": 2, "a": 1})  # the order of the keys
    assert not same_shape({"a": [1, 2]}, {"a": [1]})
    assert not same_shape({"a": 1}, {"a": 2})
    assert not same_shape({"a": 1}, {"a": 1.0})
    assert not same_shape({"a": "x"}, {"a": 1})


def made_up_session(path):
    lines = [
        {"type": "user", "cwd": HOME + B + "repo", "message": {"content": f"mail {EMAIL}"}},
        {"type": "assistant", "message": {"content": [{"type": "text", "text": "nothing personal"}]}},
        {"type": "tool", "result": f"{HF} on {HOST}, shell in /c/{USERS}/{NAME}"},
    ]
    text = "\n".join(json.dumps(x, ensure_ascii=False, separators=(",", ":")) for x in lines) + "\n"
    path.write_bytes(text.encode("utf-8"))
    return text


def test_scrub_file_and_its_check(tmp_path, scrubber):
    module = load()
    source, target = tmp_path / "s.jsonl", tmp_path / "out" / "s.jsonl"
    text = made_up_session(source)
    lines, counts = module.scrub_file(source, target, scrubber)
    out = target.read_bytes().decode("utf-8")
    assert lines == 3 and out.count("\n") == text.count("\n") and out.endswith("\n")
    for before, after in zip(text.splitlines(), out.splitlines(), strict=True):
        assert module.same_shape(json.loads(before), json.loads(after))
    assert out.splitlines()[1] == text.splitlines()[1]  # no hit, the same bytes
    assert dict(counts) == {"home folder": 2, "user name": 0, "machine name": 1,
                            "e-mail address": 1, "key or token": 1}
    assert sum(scrubber.hits(out).values()) == 0
    assert scrubber.hits(text)["home folder"] == 2


def test_the_check_reads_json_strings_as_decoded(scrubber):
    # In the raw text the line break before a decorator reads n@pytest...,
    # which looks like an address. Decoded it is none. A real address after
    # a line break counts once, and a key with the user name counts too.
    newline = chr(10)
    code = "x = 1" + newline + "@pytest.mark.parametrize" + newline + EMAIL
    line = json.dumps({"code": code, NAME: 1}, separators=(",", ":"))
    assert "n@pytest" in line  # the escape that looks like an address
    counts = scrubber.hits(line + newline)
    assert (counts["e-mail address"], counts["user name"]) == (1, 1)
    assert scrubber.hits("not json, " + EMAIL)["e-mail address"] == 1


def test_a_line_that_would_change_its_shape_is_refused(tmp_path, monkeypatch):
    module = load()
    source, target = tmp_path / "s.jsonl", tmp_path / "t.jsonl"
    made_up_session(source)
    monkeypatch.setattr(module.Scrubber, "line", lambda self, line: (line[:-1] + ',"extra":1}', {}))
    with pytest.raises(ValueError, match="^line 1 would change"):
        module.scrub_file(source, target, module.Scrubber(HOME, [NAME], [HOST]))
    assert not target.exists()


def test_main_prints_counts_only(tmp_path, monkeypatch, capsys):
    module = load()
    table = [(HOME, "<home>"), (NAME, "<user>"), (HOST, "<host>"), ("C:" + B + "work", "<repo>")]
    monkeypatch.setattr(module, "local_table", lambda: table)
    source, target = tmp_path / "s.jsonl", tmp_path / "t.jsonl"
    made_up_session(source)
    assert module.main([str(source), str(target)]) == 0
    assert module.main(["--check", str(target)]) == 0
    assert module.main(["--check", str(source)]) == 1
    out = capsys.readouterr().out
    assert out.splitlines() == [
        "lines: 3",
        "replaced: home folder 2, user name 0, machine name 1, e-mail address 1, key or token 1",
        "lines: 3",
        "left: home folder 0, user name 0, machine name 0, e-mail address 0, key or token 0",
        "lines: 3",
        # The user name inside the two home folders counts for both patterns.
        "left: home folder 2, user name 2, machine name 1, e-mail address 1, key or token 1",
    ]
    for secret in (NAME.lower(), HOST.lower(), EMAIL, HF, str(tmp_path).lower()):
        assert secret.lower() not in out.lower()
    assert module.main([]) == 2 and module.main(["--check"]) == 2
