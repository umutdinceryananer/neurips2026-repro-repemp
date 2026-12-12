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
                            "e-mail address": 1, "key or token": 1, "account id": 0,
                            "connector tool": 0, "connector name": 0, "connector instructions": 0,
                            "connector word": 0}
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
    # No local connector list, whatever this computer has.
    monkeypatch.setattr(module, "CONNECTORS", tmp_path / "missing.json")
    source, target = tmp_path / "s.jsonl", tmp_path / "t.jsonl"
    made_up_session(source)
    assert module.main([str(source), str(target)]) == 0
    assert module.main(["--check", str(target)]) == 0
    assert module.main(["--check", str(source)]) == 1
    out = capsys.readouterr().out
    rest = ", account id 0, connector tool 0, connector name 0, connector instructions 0, connector word 0"
    assert out.splitlines() == [
        "connector list: none, so no connector rules",
        "lines: 3",
        "replaced: home folder 2, user name 0, machine name 1, e-mail address 1, key or token 1" + rest,
        "connector list: none, so no connector rules",
        "lines: 3",
        "left: home folder 0, user name 0, machine name 0, e-mail address 0, key or token 0" + rest,
        "left by record type: none",
        "connector list: none, so no connector rules",
        "lines: 3",
        # The user name inside the two home folders counts for both patterns.
        "left: home folder 2, user name 2, machine name 1, e-mail address 1, key or token 1" + rest,
        "left by record type: home folder (tool 1, user 1); user name (tool 1, user 1); machine name (tool 1); "
        "e-mail address (user 1); key or token (tool 1)",
    ]
    for secret in (NAME.lower(), HOST.lower(), EMAIL, HF, str(tmp_path).lower()):
        assert secret.lower() not in out.lower()
    assert module.main([]) == 2 and module.main(["--check"]) == 2


# Account ids and connectors. The connectors here are made up.

CONNECTORS = {
    "tool_servers": ["claude_ai_Acme_Mail", "acme-stats", "claude_ai_Acme_Office"],
    "names": ["claude.ai Acme Mail", "acme-stats", "claude.ai Acme Office"],
    # mcp__acmeco is a listed form, acmeco alone is not: it is part of the
    # made-up account name janeacmeco.
    "words": ["Acme", "acme-stats", "acme.page", "mcp__acmeco"],
    "tools": ["post_letter", "visit_count", "page_views"],
}
ORG = "0f1e2d3c-4b5a-6978-8796-a5b4c3d2e1f0"
ACCOUNT_ID = "9a8b7c6d-5e4f-4a3b-8c2d-1e0f9a8b7c6d"
ACCOUNT_HASH = "ab" * 32


@pytest.fixture
def connector_scrubber():
    return load().Scrubber(HOME, [NAME], [HOST], CONNECTORS)


def test_tool_names_of_listed_connectors(connector_scrubber):
    text = "use mcp__claude_ai_Acme_Mail__post_letter, mcp__acme-stats__visit_count and mcp__claude_ai_alphaXiv__get_paper"
    new, counts = connector_scrubber.text(text)
    assert new == "use <connector tool>, <connector tool> and mcp__claude_ai_alphaXiv__get_paper"
    assert counts["connector tool"] == 2
    # A prefix without a tool name is no tool name, but its server part is a
    # name of the connector. Another server stays.
    new, counts = connector_scrubber.text("names that start with mcp__claude_ai_Acme_Mail__ go")
    assert new == "names that start with mcp__<connector>__ go"
    assert (counts["connector tool"], counts["connector word"]) == (0, 1)
    assert connector_scrubber.text("mcp__claude-artifacts__guide")[0] == "mcp__claude-artifacts__guide"


def test_connector_names_in_lists(connector_scrubber):
    assert connector_scrubber.text("claude.ai Acme Office") == ("<connector>", connector_scrubber.text("claude.ai Acme Office")[1])
    newline = chr(10)
    listing = newline.join(["Servers that need a login:", "claude.ai Other", "claude.ai Acme Office", "plugin:x:y"])
    new, counts = connector_scrubber.text(listing)
    assert new == newline.join(["Servers that need a login:", "claude.ai Other", "<connector>", "plugin:x:y"])
    assert counts["connector name"] == 1
    # A name inside a sentence is not a list. The rule for words replaces it there.
    new, counts = connector_scrubber.text("remove the claude.ai Acme Office connector")
    assert new == "remove the <connector> connector"
    assert (counts["connector name"], counts["connector word"]) == (0, 1)


def test_instruction_blocks(connector_scrubber):
    n = chr(10)
    text = n.join([
        "# MCP Server Instructions", "", "Intro:", "",
        "## claude-artifacts", "keep this", "",
        "## claude.ai Acme Mail", "line a", "line b", "",
        "## acme-stats", "stats text", "</system-reminder>",
    ])
    new, counts = connector_scrubber.text(text)
    assert new == n.join([
        "# MCP Server Instructions", "", "Intro:", "",
        "## claude-artifacts", "keep this", "",
        "<connector instructions>", "",
        "<connector instructions>", "</system-reminder>",
    ])
    assert counts["connector instructions"] == 2
    # A block alone, to the end of the string, with or without a line end.
    assert connector_scrubber.text("## acme-stats" + n + "text")[0] == "<connector instructions>"
    assert connector_scrubber.text("## acme-stats" + n + "text" + n)[0] == "<connector instructions>" + n
    # Without a connector list nothing of this changes.
    plain = load().Scrubber(HOME, [NAME], [HOST])
    assert plain.text(text)[0] == text


def test_connector_words_inside_sentences(connector_scrubber):
    text = "Remove ACME, acme-stats and claude.ai Acme Mail; see acme.page, mcp__acmeco and claude_ai_Acme_Office."
    new, counts = connector_scrubber.text(text)
    assert new == "Remove <connector>, <connector> and <connector>; see <connector>, <connector> and <connector>."
    assert counts["connector word"] == 6
    # An underscore or a sign is a gap between words.
    assert connector_scrubber.text("my_Acme_tool (acme)")[0] == "my_<connector>_tool (<connector>)"


def test_only_whole_words_and_the_listed_forms(connector_scrubber):
    # The name of an account that holds a word as a part stays, and so does
    # a longer word. acmeco alone is not a listed form.
    for kept in ("github.com/janeacmeco/repo", "Acmes, AcmeCorp, x2acme", "acmeco alone"):
        new, counts = connector_scrubber.text(kept)
        assert new == kept and counts["connector word"] == 0


def test_bare_tool_names(connector_scrubber):
    new, counts = connector_scrubber.text("call visit_count, then post_letter(x) and `page_views`.")
    assert new == "call <connector tool>, then <connector tool>(x) and `<connector tool>`."
    assert counts["connector tool"] == 3
    # Only whole names, in their letter case. The same name after the server
    # of another connector is a tool of that connector and stays.
    for kept in ("visit_counts", "my_visit_count", "Visit_Count", "mcp__claude-artifacts__visit_count"):
        assert connector_scrubber.text(kept)[0] == kept


def test_an_address_that_holds_a_word_goes_as_a_whole(connector_scrubber):
    address = "jane.q" + "@" + "acme" + ".org"
    new, counts = connector_scrubber.text(f"write to {address} now")
    assert new == "write to <email> now"
    assert (counts["e-mail address"], counts["connector word"]) == (1, 0)


def account_session(path):
    lines = [
        {"type": "session-owner", "accountUuid": ACCOUNT_ID, "organizationUuid": ORG, "other": "x"},
        {"type": "api-request", "account": ACCOUNT_HASH, "credential": "oauth-label", "n": 1},
        {"type": "attachment", "attachment": {"type": "credential_org", "organizationUuid": ORG}},
        {"type": "system", "preCompactOrganizations": [ORG], "note": f"org {ORG} in a sentence"},
        {"type": "attachment", "attachment": {"addedNames": ["mcp__claude_ai_Acme_Mail__post_letter", "Read"],
                                              "needsAuthMcpServers": ["claude.ai Acme Office", "claude.ai Other"]}},
        {"type": "user", "message": {"content": "please remove Acme and acme-stats from the trace, and stop calling visit_count"}},
        {"type": "assistant", "message": {"content": [{"type": "text", "text": "I ran page_views"}]}},
    ]
    text = "\n".join(json.dumps(x, separators=(",", ":")) for x in lines) + "\n"
    path.write_bytes(text.encode("utf-8"))
    return text


def test_account_ids_and_connectors_in_a_file(tmp_path, connector_scrubber):
    module = load()
    source, target = tmp_path / "s.jsonl", tmp_path / "t.jsonl"
    text = account_session(source)
    lines, counts = module.scrub_file(source, target, connector_scrubber)
    out = target.read_bytes().decode("utf-8")
    assert lines == 7 and out.count("\n") == text.count("\n")
    for before, after in zip(text.splitlines(), out.splitlines(), strict=True):
        assert module.same_shape(json.loads(before), json.loads(after))
    records = [json.loads(x) for x in out.splitlines()]
    assert (records[0]["accountUuid"], records[0]["organizationUuid"]) == ("<account id>", "<account id>")
    assert (records[1]["account"], records[1]["credential"]) == ("<account id>", "oauth-label")
    assert records[2]["attachment"]["organizationUuid"] == "<account id>"
    assert records[3]["preCompactOrganizations"] == ["<account id>"]
    assert records[3]["note"] == "org <account id> in a sentence"
    assert records[4]["attachment"] == {"addedNames": ["<connector tool>", "Read"],
                                        "needsAuthMcpServers": ["<connector>", "claude.ai Other"]}
    # The prompt, and a message with nothing but a bare tool name.
    assert records[5]["message"]["content"] == (
        "please remove <connector> and <connector> from the trace, and stop calling <connector tool>")
    assert records[6]["message"]["content"][0]["text"] == "I ran <connector tool>"
    assert (counts["account id"], counts["connector tool"], counts["connector name"], counts["connector word"]) == (
        6, 3, 1, 2)
    assert sum(connector_scrubber.hits(out).values()) == 0
    before = connector_scrubber.hits_by_type(text)
    assert connector_scrubber.hits(text)["account id"] == 5
    # In the full tool name the server part counts as a word too.
    assert {k: n for k, n in before.items() if k[0].startswith("connector")} == {
        ("connector tool", "attachment"): 1, ("connector tool", "user"): 1, ("connector tool", "assistant"): 1,
        ("connector name", "attachment"): 1,
        ("connector word", "attachment"): 2, ("connector word", "user"): 2,
    }


def test_load_connectors(tmp_path):
    module = load()
    assert module.load_connectors(tmp_path / "missing.json") is None
    good = tmp_path / "c.json"
    good.write_text(json.dumps(CONNECTORS), encoding="utf-8")
    assert module.load_connectors(good) == CONNECTORS
    no_tools = {k: v for k, v in CONNECTORS.items() if k != "tools"}
    for bad in ({"tool_servers": [], "names": []}, no_tools, {**CONNECTORS, "words": "Acme"}, {**CONNECTORS, "names": [""]}):
        good.write_text(json.dumps(bad), encoding="utf-8")
        with pytest.raises(ValueError, match="connector file"):
            module.load_connectors(good)


def test_main_with_a_connector_list(tmp_path, monkeypatch, capsys):
    module = load()
    monkeypatch.setattr(module, "local_table", lambda: [(HOME, "<home>"), (NAME, "<user>")])
    listing = tmp_path / "c.json"
    listing.write_text(json.dumps(CONNECTORS), encoding="utf-8")
    source, target = tmp_path / "s.jsonl", tmp_path / "t.jsonl"
    account_session(source)
    assert module.main([str(source), str(target), "--connectors", str(listing)]) == 0
    assert module.main(["--check", str(target), "--connectors", str(listing)]) == 0
    assert module.main(["--check", str(source), "--connectors", str(listing)]) == 1
    out = capsys.readouterr().out.splitlines()
    assert out[0] == "connector list: given"
    assert out[2].endswith("account id 6, connector tool 3, connector name 1, connector instructions 0, connector word 2")
    assert out[3:7] == [
        "connector list: given",
        "lines: 7",
        "left: home folder 0, user name 0, machine name 0, e-mail address 0, key or token 0, account id 0, "
        "connector tool 0, connector name 0, connector instructions 0, connector word 0",
        "left by record type: none",
    ]
    # What is left makes the check fail. It shows by record type, never itself.
    assert out[-1].endswith(
        "connector tool (assistant 1, attachment 1, user 1); connector name (attachment 1); "
        "connector word (attachment 2, user 2)")
    printed = "".join(out)
    assert ORG not in printed and ACCOUNT_ID not in printed and "acme" not in printed.lower()


def test_the_value_of_an_account_key_on_its_own(connector_scrubber):
    # Without the first pass of scrub_file: the key alone decides.
    assert connector_scrubber.line('{"accountUuid":"' + ACCOUNT_ID + '","x":"' + ACCOUNT_ID + '"}') == (
        '{"accountUuid":"<account id>","x":"' + ACCOUNT_ID + '"}', {"account id": 1})
    assert connector_scrubber.line('{"account" : "' + ACCOUNT_HASH + '"}')[0] == '{"account" : "<account id>"}'
    for kept in ('{"credential":"label"}', '{"account":null}', '{"accountUuid":"<account id>"}', '{"accounts":"x"}'):
        assert connector_scrubber.line(kept) == (kept, {})
