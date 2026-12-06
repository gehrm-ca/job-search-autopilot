"""tools/checks.py on the sample postings and the clean and broken packages."""
import json
import re

import pytest

from conftest import FIX

EXPECTED = json.loads((FIX / "postings" / "expected.json").read_text())["postings"]
CLEAN = "applications/Lumen_Pay_Senior_PM_Payments"
BROKEN = "applications/Harbor_Health_Senior_PM_Member_Experience"


def build(ws, pkg):
    ws.run("build_docs", "resume", pkg, check=0)
    ws.run("build_docs", "letter", pkg, check=0)


@pytest.mark.parametrize("name", sorted(EXPECTED))
def test_posting_link_class(ws_full, name):
    text = (FIX / "postings" / name).read_text()
    url = re.search(r"^URL:\s*(\S+)", text, re.M).group(1)
    out = ws_full.run("checks", "link", url).stdout
    assert out.split()[0] == EXPECTED[name]["link"], out


@pytest.mark.parametrize("name", sorted(EXPECTED))
def test_posting_notes(ws_full, name):
    out = ws_full.run("checks", "posting", f"inbox/postings/{name}").stdout
    want = EXPECTED[name]["posting_notes"]
    if not want:
        assert "posting clean" in out, out
    for w in want:
        assert w in out, f"{name}: expected a note about {w!r}\n{out}"


def test_clean_package_is_clean(ws_full):
    build(ws_full, CLEAN)
    r = ws_full.run("checks", "package", CLEAN)
    assert r.returncode == 0 and "CLEAN" in r.stdout, r.stdout


def test_broken_package_trips_every_check(ws_full):
    build(ws_full, BROKEN)
    r = ws_full.run("checks", "package", BROKEN)
    assert r.returncode == 1
    for label, needle in [("UNSOURCED", "55%"), ("GENERIC", "passionate about"), ("UNBACKED", "Salesforce"),
                          ("JD ECHO", "turn what you learn into clear problem statements"),
                          ("NEVER", "Brightwater Lending"), ("TRAP", "Harborlight")]:
        assert any(label in l and needle in l for l in r.stdout.splitlines()), f"missing {label} for {needle!r}\n{r.stdout}"


def test_allowed_line_lifts_one_never_phrase(ws_full):
    build(ws_full, BROKEN)
    trace = ws_full.path(BROKEN) / "trace.md"
    trace.write_text(trace.read_text() + "\nAllowed: Brightwater Lending (the hiring manager asked about it)\n")
    out = ws_full.run("checks", "package", BROKEN).stdout
    assert "'Brightwater Lending' is on your never-say list" not in out
    assert "TRAP" in out


def test_date_dash_in_a_hand_made_resume(ws_full):
    docx = pytest.importorskip("docx")
    pkg = ws_full.path(CLEAN)
    build(ws_full, CLEAN)
    d = docx.Document()
    d.add_paragraph("Cedarline Credit | Senior Product Manager | Jan 2021 – Present")
    d.save(pkg / "Jordan_Lee_Lumen_Pay_Hand_Made.docx")
    out = ws_full.run("checks", "package", CLEAN).stdout
    assert "DATE DASH" in out, out


def test_numbers_check(ws, tmp_path):
    ok = tmp_path / "ok.md"
    ok.write_text("Cut onboarding time 40% for 2M applicants a year, about $3M in annual savings.")
    bad = tmp_path / "bad.md"
    bad.write_text("Grew revenue 55% and saved $7M.")
    assert ws.run("checks", "numbers", ok).returncode == 0
    r = ws.run("checks", "numbers", bad)
    assert r.returncode == 1 and "55%" in r.stdout and "$7M" in r.stdout


def test_note_lint(ws_full):
    r = ws_full.run("checks", "note", f"{BROKEN}/notes/01-recruiter-message.txt", "--channel", "message")
    assert r.returncode == 1
    for label in ("PLACEHOLDER", "DOUBLED"):
        assert label in r.stdout, r.stdout
    r = ws_full.run("checks", "note", f"{CLEAN}/notes/01-hiring-team-email.txt", "--channel", "email")
    assert r.returncode == 0, r.stdout


def test_connection_note_length(ws, tmp_path):
    n = tmp_path / "n.txt"
    n.write_text("Hi Sam, " + "I lead card onboarding at Cedarline Credit and would like to connect. " * 6)
    r = ws.run("checks", "note", n, "--channel", "connection")
    assert r.returncode == 1


def test_digest_limit(ws, tmp_path):
    short = tmp_path / "short.md"
    short.write_text("# Job search, Tue Dec 8\n\nTwo roles to apply to.\n\n## Apply\n1. **Lumen Pay**, Senior PM\n")
    long = tmp_path / "long.md"
    long.write_text("# Job search\n\n" + "word " * 450)
    assert ws.run("checks", "digest", short).returncode == 0
    assert ws.run("checks", "digest", long).returncode == 1


def test_guide_check(ws, tmp_path):
    g = tmp_path / "guide.md"
    g.write_text((FIX / "data" / "guide.md").read_text())
    r = ws.run("checks", "guide", g)
    assert r.returncode == 0, r.stdout
    g.write_text(g.read_text().replace("- **Ask:**", "- **Proof:** grew activation 63% in a year.\n- **Ask:**"))
    r = ws.run("checks", "guide", g)
    assert r.returncode == 1, r.stdout
