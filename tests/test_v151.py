"""1.5.1: questions to ask tailored to the role, team and each interviewer; fresh, dated sources; a prep sheet that
opens with a one-page company overview, the role summary and the interview process. Made-up people only."""
import datetime as dt

from conftest import PLUGIN

PREP = PLUGIN / "skills" / "interview-prep"
PKG = "applications/Lumen_Pay_Senior_PM_Payments"
YEAR = dt.date.today().year

GUIDE = """# Lumen Pay: hiring manager round

## Questions to ask
**Dana Reyes (hiring manager)**
1. The posting says the team owns card acceptance and disputes. A year from now, what would tell you that work went well?
   Why: shows what she'll measure. Follow-up: which number does she look at first each week?
2. What does a typical day look like in this role?
3. What is the culture like?

**Closing**
- Is there anything in my background you'd want to understand better before the next step?
"""

PREP_OK = f"""# Lumen Pay: company prep sheet

## Company at a glance
- What they do: card payments for small merchants (company site, {YEAR})

## Role summary
- The job in one line: own the dispute and chargeback flows (posting, {YEAR})

## Interview process
- Recruiter: three rounds, then a panel (recruiter email, {YEAR})

## Sources
1. https://example.com/lumen/how-we-hire (updated {YEAR}-10-02; read {YEAR}-12-08)
"""


def write(ws, rel, text):
    p = ws.path(rel)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text)
    return p


def test_generic_questions_are_flagged_and_anchored_ones_pass(ws_full):
    g = write(ws_full, "interviews/Lumen_Pay/round-2-guide.md", GUIDE)
    out = ws_full.run("checks", "guide", g).stdout
    assert "GENERIC QUESTION 'What does a typical day look like in this role?'" in out
    assert "GENERIC QUESTION 'What is the culture like?'" in out
    assert "card acceptance" not in out, "a question anchored to the posting passes"
    assert "anything in my background" not in out, "the closing question is fine as it is"
    assert "which number does she look at" not in out, "follow-up lines aren't questions to check"


def test_prep_sheet_needs_overview_role_and_process(ws_full):
    ok = write(ws_full, "interviews/Lumen_Pay/company-prep.md", PREP_OK)
    assert "MISSING SECTION" not in ws_full.run("checks", "guide", ok).stdout
    bad = write(ws_full, "interviews/Lumen_Pay/company-prep.md", "# Lumen Pay: company prep sheet\n\n## In one minute\n- x\n")
    out = ws_full.run("checks", "guide", bad).stdout
    for name in ("Company at a glance", "Role summary", "Interview process", "Sources"):
        assert f"MISSING SECTION  {name!r}" in out, out


def test_sources_need_dates_and_process_reports_must_be_recent(ws_full):
    text = PREP_OK.replace(f"(updated {YEAR}-10-02; read {YEAR}-12-08)", "") \
        .replace(f"(recruiter email, {YEAR})", f"(Glassdoor, {YEAR - 4})")
    out = ws_full.run("checks", "guide", write(ws_full, "interviews/Lumen_Pay/company-prep.md", text)).stdout
    assert "UNDATED SOURCE 1 source(s)" in out and f"STALE REPORT  the interview process cites {YEAR - 4}" in out


def test_the_skill_uses_the_new_references():
    skill = (PREP / "SKILL.md").read_text()
    for ref in ("references/questions-to-ask.md", "references/sources.md", "references/company-prep-sheet.md"):
        assert ref in skill and (PREP / ref).exists(), ref
    sheet = (PREP / "references/company-prep-sheet.md").read_text()
    assert sheet.index("## Company at a glance") < sheet.index("## Role summary") < sheet.index("## Interview process") < sheet.index("## The business")
    qs = (PREP / "references/questions-to-ask.md").read_text()
    for who in ("Recruiter", "Hiring manager", "Peer", "Skip-level", "Cross-functional", "Direct reports", "Panel"):
        assert f"**{who}" in qs, who
    src = (PREP / "references/sources.md").read_text()
    assert "last 12 months" in src and "Generic text is not a report" in src
    assert "questions to ask tailored to the role, the team and each interviewer" in skill
