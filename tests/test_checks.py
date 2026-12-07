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
                          ("NEVER", "Brightwater Lending"), ("TRAP", "Harborlight"),
                          ("LEDGER", "Salesforce"), ("LEDGER", "HIPAA")]:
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


# ---------- 1.3: is this real?, apply at the source, the Not claimed list ----------

@pytest.mark.parametrize("name", sorted(EXPECTED))
def test_legit_verdict(ws_full, name):
    out = ws_full.run("checks", "legit", f"inbox/postings/{name}").stdout
    assert out.splitlines()[0].endswith(": " + EXPECTED[name]["legit"]), out


def test_legit_explains_each_signal(ws_full):
    r = json.loads(ws_full.run("checks", "legit", "inbox/postings/07-northpoint-scam-posting.md", "--json").stdout)
    assert r["verdict"] == "Possible scam" and r["scam"] >= 3
    whats = " ".join(s["what"] for s in r["signals"])
    assert "chat app" in whats and "check" in whats
    assert all(s["innocent"] for s in r["signals"]), "every signal carries its innocent reading"
    g = json.loads(ws_full.run("checks", "legit", "inbox/postings/06-brightloom-ghost-posting.md", "--json").stdout)
    assert g["verdict"] == "Likely ghost" and g["scam"] == 0
    assert any("CA requires" in s["what"] for s in g["signals"])


def test_legit_from_stdin_for_a_recruiter_email(ws):
    free_mail = "example.recruiter" + "@" + "gmail.com"   # built at run time: fixtures hold example.com addresses only
    email = ("Hi! I'm a recruiter with a great remote role. Interviews are held over Telegram. "
             f"Reply to {free_mail} to start.")
    r = ws.run("checks", "legit", "-", "--company", "Acme", "--role", "Assistant", stdin=email)
    assert r.returncode == 1 and "Possible scam" in r.stdout, r.stdout


def test_legit_counts_a_repost_from_the_tracker(ws_full):
    ws_full.run("tracker", "add-json", FIX / "data" / "matches.json", check=0)
    lid = next(r for r in json.loads(ws_full.run("tracker", "list", "--json").stdout) if r["company"] == "Lumen Pay")["id"]
    ws_full.run("tracker", "update", lid, "--url", "https://boards.greenhouse.io/lumenpay/jobs/3999001",
                "--date_found", "2026-09-01", check=0)
    r = json.loads(ws_full.run("checks", "legit", "inbox/postings/01-lumen-pay-senior-pm-payments.md", "--json").stdout)
    assert any("posted before" in s["what"] and "2026-09-01" in s["what"] for s in r["signals"]), r
    assert r["verdict"] == "Looks real", "one repost alone is a signal, not a verdict"
    r = json.loads(ws_full.run("checks", "legit", "inbox/postings/01-lumen-pay-senior-pm-payments.md", "--json",
                               "--employer", "not_found").stdout)
    assert r["verdict"] == "Likely ghost", r


def test_link_says_where_a_posting_lives(ws):
    out = ws.run("checks", "link", "https://www.linkedin.com/jobs/view/4012345678",
                 "https://boards.greenhouse.io/lumenpay/jobs/4123456", "https://careers.acme.example.com/jobs/12345").stdout
    kinds = [l.split()[1] for l in out.splitlines()]
    assert kinds == ["board", "ats", "employer"], out


def test_package_notes_point_to_the_employer(ws_full):
    build(ws_full, CLEAN)
    jd = ws_full.path(CLEAN) / "job-description.md"
    jd.write_text(jd.read_text().replace("https://boards.greenhouse.io/lumenpay/jobs/4123456",
                                         "https://www.linkedin.com/jobs/view/4012345678"))
    out = ws_full.run("checks", "package", CLEAN).stdout
    assert "job board (www.linkedin.com)" in out and "apply there" in out, out


def test_ledger_lists_terms_the_corpus_does_not_back(ws_full):
    out = ws_full.run("checks", "ledger", BROKEN).stdout
    assert "Salesforce (required)" in out and "HIPAA (required)" in out
    assert "Harborlight" not in out, "a word the AI-directed line asked for is never a requirement"
    assert "Illinois" not in out and "Harbor (" not in out, "places and the company's own name are not skills"
    out = ws_full.run("checks", "ledger", CLEAN).stdout
    assert "Mastercard (preferred): answer:" in out, out


def test_ledger_write_then_answer(ws_full):
    r = ws_full.run("checks", "ledger", BROKEN, "--write")
    assert r.returncode == 1 and "added 2 to trace.md" in r.stdout
    trace = ws_full.path(BROKEN) / "trace.md"
    assert "## Not claimed" in trace.read_text()
    assert "needs an 'if asked' answer" in ws_full.run("checks", "ledger", BROKEN).stdout
    trace.write_text(trace.read_text().replace("- HIPAA (required): If asked: ", "- HIPAA (required): If asked: I haven't owned HIPAA reviews; I worked with compliance on banking privacy rules.")
                                       .replace("- Salesforce (required): If asked: ", "- Salesforce (required): If asked: I haven't used Salesforce; I've worked from case history in other support tools."))
    r = ws_full.run("checks", "ledger", BROKEN)
    assert r.returncode == 0, r.stdout
    ws_full.run("checks", "ledger", BROKEN, "--write")   # idempotent: nothing added twice
    assert trace.read_text().count("- HIPAA") == 1


def test_claimed_when_the_resume_uses_a_not_claimed_term(ws_full):
    pkg = ws_full.path(CLEAN)
    rc = pkg / "resume-content.md"
    rc.write_text(rc.read_text() + "\n- Ran dispute flows under Mastercard network rules for card programs.\n")
    build(ws_full, CLEAN)
    out = ws_full.run("checks", "package", CLEAN).stdout
    assert "CLAIMED" in out and "'mastercard'" in out.lower(), out


def test_scam_posting_blocks_a_package(ws_full):
    pkg = ws_full.path("applications/Northpoint_Supply_Assistant")
    pkg.mkdir(parents=True)
    (pkg / "job-description.md").write_text((FIX / "postings" / "07-northpoint-scam-posting.md").read_text())
    (pkg / "trace.md").write_text("# Trace\n")
    out = ws_full.run("checks", "package", "applications/Northpoint_Supply_Assistant").stdout
    assert "LEGIT      Possible scam" in out, out


REAL_LOOKING = """# Senior Product Manager, Payouts
Company: Fernway Payments
URL: https://boards.greenhouse.io/fernway/jobs/5550101
Location: Denver, CO
Pay: $160,000 - $185,000
Posted: 2 days ago

Fernway is committed to building with the broadest talent pool possible.

What you bring
- 5+ years of product management; experience with KPIs, APIs and SaaS products.
- Experience with ServiceNow and the PMBOK.
- AI-enabled and data-driven product sense.

A note on recruiting scams: scammers sometimes pose as our recruiters. We will never ask for your Social Security
number or bank account details while you interview. We'll never ask you to pay a fee, deposit a check, or purchase
equipment such as a laptop. Our recruiters email only from fernway.example.com.
"""


def test_an_employers_scam_warning_is_not_a_scam(ws, tmp_path):
    p = tmp_path / "Fernway_Senior_PM_Payouts"
    p.mkdir()
    (p / "job-description.md").write_text(REAL_LOOKING)
    r = json.loads(ws.run("checks", "legit", p, "--json").stdout)
    assert r["verdict"] == "Looks real" and r["scam"] == 0 and r["ghost"] == 0, r


def test_ledger_skips_everyday_shorthand_but_keeps_tools(ws, tmp_path):
    p = tmp_path / "Fernway_Senior_PM_Payouts"
    p.mkdir()
    (p / "job-description.md").write_text(REAL_LOOKING)
    out = ws.run("checks", "ledger", p).stdout
    assert "ServiceNow" in out and "PMBOK" in out, out
    for noise in ("KPIs", "APIs", "SaaS", "AI-enabled", "Denver", "Fernway"):
        assert f"- {noise} " not in out, f"{noise} is not a claim\n{out}"


# ---------- 1.4: AI TELL and GRAD YEAR ----------

def test_ai_tell_in_a_note(ws, tmp_path):
    n = tmp_path / "n.txt"
    n.write_text("Hi Sam,\n\nI'm thrilled to apply. My proven track record in today's fast-paced world of payments "
                 "aligns seamlessly with your team.\n\nJordan\n")
    r = ws.run("checks", "note", n, "--channel", "email")
    tells = [l for l in r.stdout.splitlines() if "AI TELL" in l]
    assert r.returncode == 1 and len(tells) >= 3, r.stdout


def test_ai_tell_in_a_package(ws_full):
    cl = ws_full.path(CLEAN) / "cover-letter.md"
    cl.write_text(cl.read_text() + "\nFurthermore, I would love to delve into your roadmap.\n")
    build(ws_full, CLEAN)
    out = ws_full.run("checks", "package", CLEAN).stdout
    assert "AI TELL" in out and "'delve'" in out, out


@pytest.mark.parametrize("mode,year,flag", [("auto", 2004, True), ("auto", 2019, False), ("hide", 2019, True), ("show", 2004, False)])
def test_grad_year(ws_full, mode, year, flag):
    ws_full.set_config(resume={"graduation_year": mode})
    rc = ws_full.path(CLEAN) / "resume-content.md"
    rc.write_text(rc.read_text().replace("BS Industrial Engineering", f"BS Industrial Engineering | {year}"))
    build(ws_full, CLEAN)
    out = ws_full.run("checks", "package", CLEAN).stdout
    assert ("GRAD YEAR" in out) == flag, out


def test_a_reply_may_name_days(ws, tmp_path):
    n = tmp_path / "02-dana-reply-email.txt"
    n.write_text("Subject: Re: Screen times\n\nHi Dana,\n\nTue Dec 15, 10:00 to 12:00 Central works, or Wednesday afternoon.\n\nJordan\n")
    assert ws.run("checks", "note", n, "--channel", "email").returncode == 0
    cold = tmp_path / "03-sam-email.txt"
    cold.write_text("Subject: Payments role\n\nHi Sam, I applied on Monday for the payments role. Open to a short call?\n\nJordan\n")
    assert "STALE DAY" in ws.run("checks", "note", cold, "--channel", "email").stdout
