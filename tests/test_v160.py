"""1.6.0: set it up first (a frameworks reference, the user's own frameworks file, setups in guides and drills), the
depth ladder, the How line, a 60-second debrief, and a stricter generic-question check. Made-up people only."""
import datetime as dt
import json

from conftest import PLUGIN

PREP = PLUGIN / "skills" / "interview-prep"
TEMPLATE = PLUGIN / "skills" / "setup" / "template"
YESTERDAY = (dt.date.today() - dt.timedelta(days=1)).isoformat()
TOMORROW = (dt.date.today() + dt.timedelta(days=1)).isoformat()


def write(ws, rel, text):
    p = ws.path(rel)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text)
    return p


# ---------- the stricter question check
GUIDE = """# Lumen Pay: hiring manager round

## Who you're meeting
Dana Reyes leads the dispute rebuild that went live in October (company blog, 2026-10-14).

## Questions to ask
1. What does success look like in the first 90 days?
2. Now that the dispute rebuild is live, which step still loses the most merchants? Then: "Which part would you hand me first?"
3. What are the next steps and the timing?

| Who | Question | Why |
|---|---|---|
| Dana Reyes | How does the team work? | culture |
"""


def test_time_spans_and_shared_phrases_are_not_anchors(ws_full):
    out = ws_full.run("checks", "guide", write(ws_full, "interviews/Lumen_Pay/notes.md", GUIDE)).stdout
    assert "GENERIC QUESTION 'What does success look like in the first 90 days?'" in out, out
    assert "GENERIC QUESTION 'What are the next steps and the timing?'" in out
    assert "GENERIC QUESTION 'How does the team work?'" in out, "a table cell is checked on its own, not with the name beside it"
    assert "dispute rebuild" not in out, "an anchor from the guide's own research counts"
    assert "hand me first" not in out, "a follow-up goes with the question before it"


# ---------- setups in guides
def test_case_and_product_rounds_need_a_setup_section(ws_full):
    body = "# Lumen Pay: case round\n\n## Walk-in card\n- **When and who:** tomorrow\n"
    out = ws_full.run("checks", "guide", write(ws_full, f"interviews/Lumen_Pay/{TOMORROW}-case.md", body)).stdout
    assert "MISSING SECTION  'Set it up first'" in out, out
    ok = body + "\n## Set it up first\n1. Split merchants by size and by card or bank transfer.\n"
    out = ws_full.run("checks", "guide", write(ws_full, f"interviews/Lumen_Pay/{TOMORROW}-case.md", ok)).stdout
    assert "Set it up first" not in out
    out = ws_full.run("checks", "guide", write(ws_full, f"interviews/Lumen_Pay/{TOMORROW}-recruiter-screen.md", body)).stdout
    assert "Set it up first" not in out, "a recruiter screen needs no setup"


def test_framework_names_are_flagged_in_what_the_user_will_say(ws_full):
    text = ("# Lumen Pay: product sense round\n\n## Set it up first\n- Depth ladder on each insight (we use RICE for the cut line)\n\n"
            "## Likely questions, with answer outlines\n- \"I'll use the CIRCLES method here.\"\n"
            "- Don't name a framework like STAR out loud.\n")
    out = ws_full.run("checks", "guide", write(ws_full, f"interviews/Lumen_Pay/{TOMORROW}-product-sense.md", text)).stdout
    assert "FRAMEWORK NAMED [Likely questions" in out and "CIRCLES method" in out, out
    assert "STAR" not in out, "a reminder not to name one is fine"
    assert "RICE" not in out, "the setup section itself can say what the setup is"


# ---------- the 60-second debrief
def test_quick_debrief_finds_the_interview_logs_it_and_grows_the_frameworks_file(ws_full):
    write(ws_full, f"interviews/Lumen_Pay/{YESTERDAY}-hiring-manager.md", "# guide\n")
    write(ws_full, "interviews/Lumen_Pay/company-prep.md", "# sheet\n")
    log = ws_full.path("interviews/interview-log.md")
    log.write_text(log.read_text().replace("|---|---|---|---|---|---|\n",
                   f"|---|---|---|---|---|---|\n| {YESTERDAY} 10:00 PT | Lumen Pay | hiring manager | Dana Reyes | x | |\n", 1))
    due = json.loads(ws_full.run("coach", "debriefs", "--json", check=0).stdout)
    assert [(d["company"], d["date"], d["round"]) for d in due] == [("Lumen Pay", YESTERDAY, "hiring manager")]

    out = ws_full.run("coach", "quick-debrief", "Lumen Pay", "--read", "2", "--question", "How would you size the backlog?",
                      "--setup", "Split disputes by type and amount first", check=0).stdout
    assert "schedule row ticked" in out and "offer the full debrief" in out
    text = log.read_text()
    assert f"### {YESTERDAY} · Lumen Pay · hiring manager · quick debrief" in text
    assert "quick " + dt.date.today().isoformat() in text
    fw = ws_full.path("interviews/frameworks.md").read_text()
    assert fw.index("## Yours") < fw.index("Split disputes by type and amount first")
    assert json.loads(ws_full.run("coach", "debriefs", "--json", check=0).stdout) == []
    assert ws_full.run("coach", "quick-debrief", "Lumen Pay", "--read", "7").returncode == 2


def test_quick_debriefs_dont_count_as_rubric_evidence(ws_full):
    import sys
    sys.path.insert(0, str(ws_full.path("tools")))
    import coach
    log = ws_full.path("interviews/interview-log.md")
    log.write_text(log.read_text() + f"\n### {YESTERDAY} · Lumen Pay · screen · quick debrief\nYour read: 4 of 5\n")
    assert coach.interview_evidence(log) == {}
    assert coach.logged_debriefs(log) == [(YESTERDAY, "lumenpay")]


# ---------- docs and template
def test_frameworks_reference_template_and_wiring():
    ref = (PREP / "references" / "frameworks.md").read_text()
    for name in ("## Segment grid", "## Answer line", "## Root-cause branches", "## Depth ladder", "## Tech sketch",
                 "## Enabler and one screen", "## The cut line", "## How line, story, learning line", "## Meet-and-greet plan",
                 "## The debrief question"):
        assert name in ref, name
    assert "Never reach level 4 by inventing the link" in ref
    # the worked example adds up: 0.30 x -0.40 + 0.20 x 2.60 + 0.35 x 2.10 + 0.15 x 5.10 = 1.90; 2,000 x 1.90 - 3,000 = 800
    assert abs(0.30 * -0.40 + 0.20 * 2.60 + 0.35 * 2.10 + 0.15 * 5.10 - 1.90) < 1e-9 and "$800" in ref
    skill = (PREP / "SKILL.md").read_text()
    assert "references/frameworks.md" in skill and "coach.py quick-debrief" in skill
    guide = (PREP / "references" / "round-guide.md").read_text()
    assert "## Set it up first" in guide and "**Set up first:**" in guide and "- How line:" in guide and "- Learning line:" in guide
    drills = (PREP / "references" / "drills-and-debrief.md").read_text()
    assert "No setup caps Structure at 3" in drills and "caps Relevance at 3" in drills and "## Quick debrief" in drills
    assert (TEMPLATE / "interviews" / "frameworks.md").read_text().count("## Yours") == 1
    run = (PLUGIN / "skills" / "daily-run" / "SKILL.md").read_text()
    assert "coach.py debriefs --json" in run
