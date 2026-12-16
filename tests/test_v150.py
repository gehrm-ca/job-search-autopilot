"""1.5.0: one or more tests per requirement ID in the 1.5 requirements doc (made-up people and companies only).
Test names carry the ID (COACH-1 -> test_coach_1_..., or a parametrized id) so the release eval can tick each off."""
import csv
import datetime as dt
import json
import sys
from pathlib import Path

import pytest

from conftest import FIX, PLUGIN, REPO

sys.path.insert(0, str(REPO / "evals" / "coach"))
import histories  # noqa: E402

SKILLS = PLUGIN / "skills"
TODAY = dt.date.today()


def rows(ws):
    return json.loads(ws.run("tracker", "list", "--json", check=0).stdout)


def _id(ws, company):
    return next(r for r in rows(ws) if r["company"] == company)["id"]


def write_tracker(ws, rs):
    path = ws.path("data/tracker.csv")
    fields = path.read_text().splitlines()[0].split(",")
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        for r in rs:
            w.writerow(r)


def load_history(ws, name):
    h = histories.build(name)
    write_tracker(ws, h["rows"])
    ws.set_config(**h["config"])
    if h["offers"]:
        ws.path("data/offers.csv").write_text(h["offers"])
    return h


def posting(ws, text, name="p.md", company="Acme Corp"):
    p = ws.path(f"inbox/{name}")
    p.write_text(f"# Coordinator\nCompany: {company}\nURL: https://boards.greenhouse.io/acme/jobs/123\n\n{text}\n")
    return f"inbox/{name}"


def match(ws, text, **kw):
    rel = posting(ws, text, **kw)
    return json.loads(ws.run("checks", "match", rel, "--json").stdout)


def codes(m, kind):
    return [x["code"] for x in m[kind]]


# ====================================================================== Coach
def test_coach_1_funnel_counts_each_stage(ws):
    load_history(ws, "low-replies")
    f = json.loads(ws.run("coach", "funnel", "--json", check=0).stdout)["last_90"]["stages"]
    assert f["hearing_back"]["n"] == 100 and f["hearing_back"]["k"] == 1
    assert set(f) == {"finding", "applying", "hearing_back", "screens", "interviews", "offer"}


def test_coach_2_published_references_have_sources():
    bench = json.loads((SKILLS / "setup/template/tools/coach_benchmarks.json").read_text())["stages"]
    assert bench, "at least one published reference"
    for stage, b in bench.items():
        assert b.get("source") and b.get("url", "").startswith("https://") and b.get("date") and b.get("covers"), stage


@pytest.mark.parametrize("name", histories.SCENARIOS)
def test_coach_3_names_the_planted_bottleneck(ws, name):
    h = load_history(ws, name)
    b = json.loads(ws.run("coach", "bottleneck", "--json", check=0).stdout)
    assert b["bottleneck"] == h["expect"], b["why"]
    if not h["expect"]:
        assert "not enough" in b["why"], "thin data names no bottleneck and says what's missing"


def test_coach_4_levers_reference_matches_the_tool():
    sys.path.insert(0, str(SKILLS / "setup/template/tools"))
    import coach
    ref = (SKILLS / "coach/references/levers.md").read_text()
    for stage, levers in coach.LEVERS.items():
        for l in levers:
            assert f"`{l['id']}`" in ref, l["id"]


def test_coach_5_experiment_runs_and_undoes_its_setting(ws):
    load_history(ws, "hearing-back" if False else "low-replies")
    before = ws.config()["referral_first"]["tiers"]
    ws.run("coach", "propose", "--stage", "hearing_back", "--lever", "referral-first", check=0)
    assert ws.run("coach", "propose", "--stage", "finding", "--lever", "more-sources").returncode != 0, "one at a time"
    ws.run("coach", "start", "E01", check=0)
    assert ws.config()["referral_first"]["tiers"] == [1, 2]
    assert "too early to say" in ws.run("coach", "check", check=0).stdout
    ws.run("coach", "end", "E01", "--decision", "undo", check=0)
    assert ws.config()["referral_first"]["tiers"] == before
    exp = list(csv.DictReader(ws.path("data/experiments.csv").open()))
    assert exp[0]["status"] == "done" and exp[0]["decision"] == "undo" and exp[0]["baseline"]


def test_coach_6_monthly_note_due_and_done(ws):
    assert ws.run("coach", "due").returncode == 0
    ws.run("coach", "done", check=0)
    assert ws.run("coach", "due").returncode == 1
    assert (SKILLS / "coach/SKILL.md").exists() and "250 words" in (SKILLS / "coach/SKILL.md").read_text()


def test_coach_7_interview_evidence_from_the_log(ws):
    log = ws.path("interviews/interview-log.md")
    entry = ("\n### 2026-11-20 · Example Co · hiring manager · interview\n\n"
             "| # | Question, as asked | Answer, in one line | You | Sub | Str | Rel | Cred | Diff | Overall | Note |\n"
             "|---|---|---|---|---|---|---|---|---|---|---|\n"
             "| 1 | Tell me about a launch | onboarding | 4 | 4 | 2 | 4 | 3 | 3 | 3 | late point |\n")
    log.write_text(log.read_text() + entry)
    d = json.loads(ws.run("coach", "note-data", check=0).stdout)
    assert d["interview_evidence"]["lowest"] == "Structure"


def test_coach_8_note_data_carries_the_pace(ws):
    d = json.loads(ws.run("coach", "note-data", check=0).stdout)
    assert "suggestion" in d["pace"] and d["max_words"] == 250


def test_coach_9_numbers_come_with_samples_and_no_cause(ws):
    load_history(ws, "screens-stall")
    b = json.loads(ws.run("coach", "bottleneck", "--json", check=0).stdout)
    assert "of 20" in b["why"] and "not proof of a cause" in b["why"]


def test_coach_10_dashboard_block(ws):
    load_history(ws, "low-replies")
    p = json.loads(ws.run("build_dashboard", "--json", check=0).stdout)
    assert p["coach"]["bottleneck"] == "hearing_back"
    ws.run("build_dashboard", check=0)
    assert "ch-coach" in ws.path("dashboard.html").read_text()


def test_coach_11_config_block(blank_ws):
    c = blank_ws.config()["coach"]
    assert {"enabled", "mature_days", "min_sample", "targets", "experiment_weeks", "last_note"} <= set(c)


# ====================================================================== Your situation
def test_sit_2_config_block(blank_ws):
    s = blank_ws.config()["situation"]
    assert {"work_authorization", "availability", "clearance", "career_break", "quiet_search", "career_change", "hours"} <= set(s)


def test_sit_3_sponsorship_knockout_and_plus(ws):
    ws.set_config(situation={"work_authorization": {"needs_sponsorship": "later", "status": "F-1 OPT"}})
    m = match(ws, "We are unable to sponsor employment visas now or in the future.")
    assert "NO SPONSORSHIP" in codes(m, "knockouts")
    m = match(ws, "We will sponsor H-1B visas for the right candidate.", name="q.md")
    assert "SPONSORS" in codes(m, "pluses") and not m["knockouts"]


def test_sit_3_clearance_part_time_and_exclude(ws):
    ws.set_config(situation={"clearance": {"level": "Secret", "status": "active", "as_of": TODAY.isoformat()},
                             "hours": {"type": "part-time"}})
    m = match(ws, "An active Secret clearance is required. This is a part-time role, 20 hours per week.")
    assert "CLEARANCE" in codes(m, "pluses") and not m["knockouts"]
    m = match(ws, "Active TS/SCI clearance required. Full-time position.", name="q.md")
    assert {"CLEARANCE", "FULL-TIME ONLY"} <= set(codes(m, "knockouts"))
    m = match(ws, "We handle confidential information daily.", name="r.md")
    assert not m["knockouts"] and not m["pluses"], "'confidential information' is not a clearance"
    ws.path("profile/match-exclude.txt").write_text("Acme Corp\n")
    assert "EXCLUDED" in codes(match(ws, "A role.", name="s.md"), "knockouts")


def test_sit_5_package_notes_show_the_situation(ws_full):
    ws_full.set_config(situation={"work_authorization": {"needs_sponsorship": "now"}})
    jd = ws_full.path("applications/Lumen_Pay_Senior_PM_Payments/job-description.md")
    jd.write_text(jd.read_text() + "\nWe are not able to sponsor visas for this role.\n")
    out = ws_full.run("checks", "package", "applications/Lumen_Pay_Senior_PM_Payments").stdout
    assert "NOTE  NO SPONSORSHIP" in out


def test_sit_6_quiet_search(ws, tmp_path):
    ws.set_config(situation={"quiet_search": {"enabled": True, "current_employer": "Cedarline Credit",
                                              "notification_text": "Your daily job search update is ready"}})
    assert "EXCLUDED" in codes(match(ws, "A role.", company="Cedarline Credit"), "knockouts"), "its postings are skipped"
    r = ws.path("resume/master-resume.md")
    assert "NEVER" not in ws.run("checks", "resume", r).stdout, "the resume still names the current employer"
    digest = (PLUGIN / "skills" / "daily-run" / "references" / "digest.md").read_text()
    assert "notification_text" in digest, "in a quiet search the phone sees only the generic line"


def test_sit_8_clearance_staleness_and_acronyms(ws, tmp_path):
    ws.set_config(situation={"clearance": {"level": "Secret", "status": "active", "as_of": "2024-01-15"}})
    items = json.loads(ws.run("doctor", "--json", check=0).stdout)
    assert any(i["area"] == "Situation" and "more than a year" in i["message"] for i in items)
    ws.path("profile/acronyms.md").write_text("# Acronyms\n\n## Use as is\n\n## Explain or replace\n\n- NCOIC: led a team of 12\n")
    f = tmp_path / "r.md"
    f.write_text("- NCOIC for a supply support activity.\n")
    out = ws.run("checks", "resume", f).stdout
    assert "ACRONYM" in out and "led a team of 12" in out


def test_sit_10_feedback_leaves_the_situation_out(ws):
    ws.set_config(situation={"quiet_search": {"enabled": True, "current_employer": "Northwind Example"}})
    out = ws.run("feedback", "redact", "-", stdin="It flagged Northwind Example in my note.").stdout
    assert "Northwind Example" not in out


# ====================================================================== Honest packages
def test_hon_1_names_without_a_cue_word_and_lowercase_tools(ws_full):
    d = ws_full.path("applications/Lumen_Pay_Senior_PM_Payments")
    jd = d / "job-description.md"
    jd.write_text(jd.read_text().replace("- A record of experiments that changed a product decision.",
                                         "- A record of experiments that changed a product decision.\n"
                                         "- Built courses in Storyline, Captivate or Rise\n- Modeling in dbt", 1))
    out = ws_full.run("checks", "ledger", "applications/Lumen_Pay_Senior_PM_Payments").stdout
    for term in ("Storyline", "Captivate", "dbt"):
        assert term in out, out


def test_hon_2_padded_bullet(ws_full):
    d = ws_full.path("applications/Lumen_Pay_Senior_PM_Payments")
    rc = d / "resume-content.md"
    rc.write_text(rc.read_text().replace("- Partnered with compliance on dispute and chargeback flows for card payments.",
                                         "- Partnered with compliance on dispute flows in Salesforce, Zendesk and Tableau for Visa."))
    out = ws_full.run("checks", "package", "applications/Lumen_Pay_Senior_PM_Payments").stdout
    assert "PADDED" in out and "Zendesk" in out


def test_hon_2_clean_package_has_no_padding(ws_full):
    out = ws_full.run("checks", "package", "applications/Lumen_Pay_Senior_PM_Payments").stdout
    assert "PADDED" not in out


def test_hon_4_learning_stays_off_the_resume(ws, tmp_path):
    c = ws.path("resume/career-corpus.md")
    c.write_text(c.read_text() + "\n## Learning\n\n- dbt (since 2026-10): online course\n")
    r = tmp_path / "resume.md"
    r.write_text("## CORE CAPABILITIES\nSQL • dbt • Amplitude\n")
    assert "LEARNING" in ws.run("checks", "resume", r).stdout
    letter = tmp_path / "cover-letter.md"
    letter.write_text("I'm currently learning dbt to model payment data.\n")
    assert "LEARNING" not in ws.run("checks", "resume", letter).stdout


def test_hon_5_age_coded_note(ws):
    m = match(ws, "We want a digital native who thrives on a young, energetic team.")
    assert "AGE-CODED" in codes(m, "notes") and not m["knockouts"]


def test_hon_6_autopilot_needs_a_review_dated_today(ws_full):
    pkg = "applications/Lumen_Pay_Senior_PM_Payments"
    ws_full.run("build_docs", "resume", pkg, check=0)
    ws_full.run("build_docs", "letter", pkg, check=0)
    out = ws_full.run("checks", "ready", pkg).stdout
    assert "NOT READY" in out and "fresh-eyes review" in out
    t = ws_full.path(pkg) / "trace.md"
    t.write_text(t.read_text() + f"\n## Review {TODAY.isoformat()}\n- tightened the profile\n")
    r = ws_full.run("checks", "ready", pkg)
    assert "fresh-eyes review" not in r.stdout


def test_hon_7_acronym_in_a_package(ws_full):
    ws_full.path("profile/acronyms.md").write_text("# Acronyms\n\n## Use as is\n\n## Explain or replace\n\n- OKR: quarterly goals\n")
    pkg = "applications/Lumen_Pay_Senior_PM_Payments"
    ws_full.run("build_docs", "resume", pkg, check=0)
    assert "ACRONYM" in ws_full.run("checks", "package", pkg).stdout


# ====================================================================== Digest and follow-ups
def test_dig_2_skipped_with_reasons_and_notable(ws):
    ws.run("tracker", "add-json", FIX / "data" / "matches.json", check=0)
    s = json.loads(ws.run("tracker", "skipped", "--since", "2000-01-01", "--json").stdout)
    assert s["total"] >= 3 and s["reasons"]
    assert "Skipped" in ws.run("tracker", "skipped", "--since", "2000-01-01").stdout


def test_dig_3_plain_style_flags_jargon(ws, tmp_path):
    d = tmp_path / "d.md"
    d.write_text("# Job search\n\n## Apply\n1. **Lumen Pay** Fit 84. Access: cold. Not claimed: Mastercard\n")
    assert ws.run("checks", "digest", d).returncode == 0
    ws.set_config(notifications={"digest_style": "plain"})
    out = ws.run("checks", "digest", d).stdout
    assert "JARGON" in out and "'Access:'" in out


def test_dig_4_html_email(ws):
    ws.path("digests/2026-12-08.md").write_text("# Job search\n\n## Apply\n1. **Lumen Pay** https://example.com/jobs/1\n\n## Drafts\n```\nHi Dana\n```\n")
    ws.run("render_digest", "digests/2026-12-08.md", check=0)
    h = ws.path("digests/2026-12-08.html").read_text()
    assert "<strong>Lumen Pay</strong>" in h and 'href="https://example.com/jobs/1"' in h and "Hi Dana" in h and "<img" not in h


def test_dig_5_drafts_below_the_fold(ws, tmp_path):
    d = tmp_path / "d.md"
    d.write_text("# Job search\n\nShort.\n\n## Drafts\n\n" + "word " * 600 + "\n")
    assert ws.run("checks", "digest", d).returncode == 0


def test_fup_1_check_ins_first_closes_last(ws):
    ws.run("tracker", "add-json", FIX / "data" / "matches.json", check=0)
    old = (TODAY - dt.timedelta(days=60)).isoformat()
    lid, hid = _id(ws, "Lumen Pay"), _id(ws, "Harbor Health")
    ws.run("tracker", "update", lid, "--status", "Applied", "--applied_date", old, "--last_activity", old, check=0)
    ws.run("tracker", "update", hid, "--status", "Interviewing", "--last_activity", (TODAY - dt.timedelta(days=9)).isoformat(), check=0)
    items = json.loads(ws.run("tracker", "followups", "--json", check=0).stdout)
    assert items[0]["company"] == "Harbor Health" and items[-1]["kind"] == "close"


def test_fup_2_close_quiet(ws):
    ws.run("tracker", "add-json", FIX / "data" / "matches.json", check=0)
    old = (TODAY - dt.timedelta(days=60)).isoformat()
    lid = _id(ws, "Lumen Pay")
    ws.run("tracker", "update", lid, "--status", "Applied", "--applied_date", old, "--last_activity", old, check=0)
    assert "would close" in ws.run("tracker", "close-quiet", "--dry-run", check=0).stdout
    assert {r["id"]: r for r in rows(ws)}[lid]["status"] == "Applied"
    ws.run("tracker", "close-quiet", check=0)
    row = {r["id"]: r for r in rows(ws)}[lid]
    assert row["status"] == "Ghosted" and "close-quiet" in row["notes"]


# ====================================================================== Autopilot, pace, insights
def test_auto_2_answers_checked_like_a_note(ws, tmp_path):
    a = tmp_path / "answers.md"
    a.write_text("Why this role? I grew revenue 55% at my last job and want to do it again on Monday.\n")
    out = ws.run("checks", "note", a, "--channel", "answer").stdout
    assert "55%" in out and "STALE DAY" not in out


def test_auto_3_no_double_submits(ws):
    ws.run("tracker", "submit-intent", "J0001", "--dir", "applications/X", check=0)
    assert "J0001" in ws.run("tracker", "submits", "--open", check=0).stdout
    items = json.loads(ws.run("doctor", "--json", check=0).stdout)
    assert any(i["area"] == "Autopilot" and "J0001" in i["message"] for i in items)
    ws.run("tracker", "submit-outcome", "J0001", "--result", "submitted", "--confirmation", "Thanks for applying", check=0)
    assert "no open submits" in ws.run("tracker", "submits", "--open", check=0).stdout


def test_pace_1_light_week(ws):
    ws.set_config(volume={"cold_apps_per_week": 10})
    before = json.loads(ws.run("run_plan", "--json", check=0).stdout)
    ws.run("review", "light-week", "start", check=0)
    p = json.loads(ws.run("run_plan", "--json", check=0).stdout)
    assert p["light_week"] and p["linkedin_page_budget"] == 0 and p["interview_prep"] == before["interview_prep"]
    assert p.get("cold_room", 0) <= 5
    ws.set_config(pace={"light_week_until": (TODAY - dt.timedelta(days=1)).isoformat()})
    p = json.loads(ws.run("run_plan", "--json", check=0).stdout)
    assert not p["light_week"] and p["light_week_ended"], "it ends by itself"


def test_pace_2_n_jobs_a_week(ws):
    out = ws.run("review", "set-pace", "2", check=0).stdout
    c = ws.config()
    assert c["volume"]["cold_apps_per_week"] == 2 and c["pace"]["weekly_target_applications"] == 2
    assert c["run_profile"] == "light" and c["schedule"]["days"] == ["Mon", "Thu"] and "->" in out


def test_pace_3_autopilot_hint_only_from_plugin_packages(ws):
    ws.run("tracker", "add-json", FIX / "data" / "matches.json", check=0)
    for c in ("Lumen Pay", "Harbor Health", "Tidewater Logistics"):
        ws.run("tracker", "update", _id(ws, c), "--status", "Applied", check=0)
    s = json.loads(ws.run("review", "week", "--since", "2000-01-01", "--json", check=0).stdout)
    assert s["applied_from_packages"] == 0
    assert not any("autopilot is an option" in h for h in s["hints"])


def _ins(apps):
    sys.path.insert(0, str(SKILLS / "setup/template/tools"))
    import insights
    return insights


def test_ins_1_2_3_dedupe_repeats_and_wording(ws):
    rs = []
    for i in range(24):
        li = i < 12
        rs.append({"id": f"J{i:03d}", "company": f"Co {i % 20}", "role": "PM", "status": "Screening" if (li and i < 2) or (not li and i < 20) else "Ghosted",
                   "applied_date": (TODAY - dt.timedelta(days=30)).isoformat(), "date_found": (TODAY - dt.timedelta(days=31)).isoformat(),
                   "channel": "Cold", "applied_via": "linkedin" if li else "employer", "source": "LinkedIn" if li else "Career site"})
    write_tracker(ws, rs)
    out = json.loads(ws.run("insights", "--json", check=0).stdout)
    s = out["suggestions"]
    assert sum("Where you applied" in x or "Where it was found" in x for x in s) == 1, s   # INS-1
    assert any(d["name"] == "First or repeat at the company" for d in out["dimensions"])     # INS-2
    assert any("(a pattern)" in x or "(a hint)" in x for x in s)                             # INS-3


def test_ins_4_insights_feed_the_coach(ws):
    d = json.loads(ws.run("coach", "note-data", check=0).stdout)
    assert "insights" in d


# ====================================================================== Interview prep and smaller gaps
def test_int_4_guide_allows_posting_numbers_and_reminders(ws_full):
    g = ws_full.path("interviews/Lumen_Pay/guide.md")
    g.parent.mkdir(parents=True, exist_ok=True)
    g.write_text("# Guide\n\n## Walk-in card\n- Your 40,000 merchants are why I'm here.\n- Don't mention Brightwater Lending.\n")
    out = ws_full.run("checks", "guide", g).stdout
    assert "40,000" not in out and "Brightwater" not in out, out


def test_int_5_process_burden_note(ws):
    m = match(ws, "Our process has six rounds. It includes a take-home assignment of about 8 hours.")
    assert {"PROCESS", "TAKE-HOME"} <= set(codes(m, "notes"))


def test_gap_2_interview_ready_reminder(ws):
    ws.run("tracker", "add-json", FIX / "data" / "matches.json", check=0)
    ws.run("tracker", "update", _id(ws, "Lumen Pay"), "--status", "Screening", check=0)
    items = json.loads(ws.run("doctor", "--json", check=0).stdout)
    assert any(i["area"] == "Interviews" and "checklist" in i["message"] for i in items)


def test_gap_6_file_names_use_the_resume_name(ws):
    ws.set_config(owner={"first_name": "Jo", "last_name": "Lee"})
    out = ws.run("build_docs", "filename", "Lumen Pay", "Senior PM", check=0).stdout
    assert out.startswith("Jordan_Lee_"), out


def test_gap_7_cooldown_by_team(ws):
    ws.run("tracker", "add-json", FIX / "data" / "matches.json", check=0)
    lid = _id(ws, "Lumen Pay")
    ws.run("tracker", "update", lid, "--status", "Applied", check=0)
    ws.run("tracker", "update", lid, "--status", "Rejected", check=0)
    assert "OK" in ws.run("tracker", "company", "Lumen Pay", "--role", "Senior Product Manager, Growth").stdout
    assert "COOLDOWN" in ws.run("tracker", "company", "Lumen Pay", "--role", "Product Manager, Payments Platform").stdout


def test_gap_8_updates_keep_reasons_and_flag_reposts(ws, tmp_path):
    ws.run("tracker", "add-json", FIX / "data" / "matches.json", check=0)
    m = json.loads((FIX / "data" / "matches.json").read_text())
    items = m if isinstance(m, list) else (m.get("roles") or m.get("matches"))
    first = dict(items[0], notes="still a strong match; posted again this week")
    f = tmp_path / "m.json"
    f.write_text(json.dumps([first]))
    ws.run("tracker", "add-json", f, check=0)
    row = next(r for r in rows(ws) if r["company"] == first["company"])
    assert "posted again this week" in row["notes"]
    old = (TODAY - dt.timedelta(days=20)).isoformat()
    ws.run("tracker", "update", row["id"], "--date_found", old, check=0)
    out = ws.run("tracker", "seen", "--company", first["company"], "--role", first["role"], check=0).stdout
    assert "REPOST?" in out


# ====================================================================== rules that live in the skills
DOC_RULES = [
    ("SIT-1", "setup/references/02-criteria.md", "## 2b. Your situation (one card)"),
    ("SIT-4", "apply/SKILL.md", "config's `situation` block"),
    ("SIT-7", "setup/references/02-criteria.md", "propose three adjacent titles"),
    ("SIT-7", "daily-run/references/scoring.md", "cap fit at 70"),
    ("SIT-9", "tailor/references/career-break.md", "one honest line"),
    ("SIT-8", "tailor/references/federal.md", "hours per week"),
    ("SIT-8", "tailor/references/veterans.md", "Starter acronym list"),
    ("HON-3", "tailor/references/resume-rules.md", "## Length that fits the career"),
    ("DIG-1", "daily-run/references/digest.md", "Offer, Reply today, Interviews coming up, Ask, Apply, Submitted (autopilot), Send, Follow up, Skipped, Coming up, Drafts"),
    ("DIG-6", "daily-run/references/digest.md", "## The closing line"),
    ("FUP-3", "dashboard/SKILL.md", "ask which one by role or id"),
    ("AUTO-1", "apply/SKILL.md", "submitted.md"),
    ("AUTO-4", "daily-run/references/digest.md", "## Submitted"),
    ("INT-1", "interview-prep/SKILL.md", "Deadline-bound invites"),
    ("INT-2", "interview-prep/references/drills-and-debrief.md", "| AI interviewer |"),
    ("INT-3", "interview-prep/references/drills-and-debrief.md", "A story bank that fits the corpus"),
    ("GAP-1", "setup/SKILL.md", "Plain words first."),
    ("GAP-3", "outreach/references/note-shapes.md", "**Alumni**"),
    ("GAP-4", "apply/SKILL.md", "## No browser"),
    ("GAP-5", "setup/SKILL.md", "criteria-change checklist"),
    ("COACH-6", "daily-run/SKILL.md", "**The Coach.**"),
    ("PACE-1", "review/SKILL.md", "## Light week and pace"),
]


@pytest.mark.parametrize("rid,rel,needle", DOC_RULES, ids=[f"{r[0]}:{Path(r[1]).name}" for r in DOC_RULES])
def test_doc_rules(rid, rel, needle):
    assert needle in (SKILLS / rel).read_text(), f"{rid}: {rel} lacks {needle!r}"
