"""1.4.1: the user panel's "Now" fixes (evals/panel). Made-up people and companies only."""
import datetime as dt
import json

from conftest import FIX


def _id(ws, company):
    return next(r for r in json.loads(ws.run("tracker", "list", "--json", check=0).stdout) if r["company"] == company)["id"]


def rows(ws):
    return json.loads(ws.run("tracker", "list", "--json", check=0).stdout)


def legit(ws, text, *args):
    r = ws.run("checks", "legit", "-", "--company", "Acme", "--role", "Coordinator", *args, stdin=text)
    return r.stdout.splitlines()[0]


# ---------- honest packages (P01, P03, P08) ----------

def test_spelled_out_counts_and_small_numbers_are_checked(ws, tmp_path):
    f = tmp_path / "r.md"
    f.write_text("- Led twelve direct reports across 3 regions.\n")
    out = ws.run("checks", "numbers", f).stdout
    assert "twelve" in out and "3" in out, out


def test_visa_and_grade_codes_are_not_numbers(ws, tmp_path):
    f = tmp_path / "r.md"
    f.write_text("- Supported H-1B and GS-12 hiring paperwork for the team of 6 engineers.\n")
    assert ws.run("checks", "numbers", f).returncode == 0


def test_posting_numbers_only_about_the_employer(ws_full):
    from test_checks import CLEAN, build
    build(ws_full, CLEAN)
    letter = ws_full.path(CLEAN) / "cover-letter.md"
    n = "40,000"   # "about 40,000 merchants" in the posting
    base = letter.read_text()
    letter.write_text(base + f"\nI grew our merchant base to {n} merchants at my last company.\n")
    build(ws_full, CLEAN)
    out = ws_full.run("checks", "package", CLEAN).stdout
    assert "UNSOURCED" in out and n in out, out
    letter.write_text(base + f"\nYour {n} merchants are why this role interests me.\n")
    build(ws_full, CLEAN)
    assert n not in "".join(l for l in ws_full.run("checks", "package", CLEAN).stdout.splitlines() if "UNSOURCED" in l)


def test_credentials_the_user_does_not_hold(ws, tmp_path):
    f = tmp_path / "r.md"
    f.write_text("## CERTIFICATIONS\n- PMP, Project Management Professional\n- Certified Scrum Master\n")
    r = ws.run("checks", "resume", f)
    assert r.returncode == 1 and "CRED" in r.stdout and "PMP" in r.stdout, r.stdout


def test_graduation_year_and_old_roles(ws, tmp_path):
    ws.set_config(resume={"graduation_year": "hide", "years_of_history": 15})
    f = tmp_path / "r.md"
    f.write_text("## EXPERIENCE\n### Acme Corp | Analyst | 2001 - 2004\n- Built the weekly report.\n\n"
                 "## EDUCATION\nBS Economics, Example State University, 1999\n")
    out = ws.run("checks", "resume", f).stdout
    assert "GRAD YEAR" in out and "OLD ROLE" in out, out


def test_confidential_section_is_always_checked(ws, tmp_path):
    about = ws.path("profile/about-me.md")
    about.write_text(about.read_text() + "\n## Confidential (always checked)\n\n- Project Falcon\n")
    n = tmp_path / "n.txt"
    n.write_text("Hi Sam, I led Project Falcon at my current company and would love to compare notes. Best, Jordan\n")
    r = ws.run("checks", "note", n, "--channel", "message")
    assert r.returncode == 1 and "project falcon" in r.stdout.lower(), r.stdout


def test_never_claim_rules_catch_close_wording(ws, tmp_path):
    about = ws.path("profile/about-me.md")
    about.write_text(about.read_text().replace("- Brightwater Lending", "- Brightwater Lending\n- Never claim P&L ownership"))
    f = tmp_path / "r.md"
    f.write_text("- Full P&L ownership for the card business.\n")
    out = ws.run("checks", "resume", f).stdout
    assert "NEVER" in out, out


def test_banned_phrase_is_word_bounded_in_notes(ws, tmp_path):
    n = tmp_path / "n.txt"
    n.write_text("Hi Sam, I'd value your view on the platform roadmap. Best, Jordan\n")
    out = ws.run("checks", "note", n, "--channel", "message").stdout
    assert "BANNED" not in out, out


# ---------- is this real? (P02) ----------

def test_new_scam_patterns(ws):
    assert legit(ws, "Welcome aboard! A one-time fee of $49 covers your starter kit.").endswith("Possible scam")
    assert legit(ws, "You will receive packages at your home, relabel them and forward packages to our clients.").endswith("Possible scam")
    assert legit(ws, "Please send a scan of your CAC and your date of birth to finish onboarding.").endswith("Possible scam")


def test_ordinary_postings_are_not_scams(ws):
    real = ("Senior Product Manager. You will grow a team of product managers and own the payments roadmap. "
            "We never ask for payment or your bank details during hiring. Requirements: 7+ years in product.")
    assert not legit(ws, real).endswith("Possible scam")


# ---------- referral holds (P05) and skipped overrides (P06) ----------

def test_skipped_role_can_be_brought_back_with_a_note(ws):
    ws.run("tracker", "add-json", FIX / "data" / "matches.json", check=0)
    lid = _id(ws, "Lumen Pay")
    ws.run("tracker", "update", lid, "--status", "Skipped", check=0)
    ws.run("tracker", "update", lid, "--status", "Shortlisted", check=0)
    row = {r["id"]: r for r in rows(ws)}[lid]
    assert row["status"] == "Shortlisted" and "override: was Skipped" in row["notes"]


def test_queued_packages_count_toward_the_company_limit(ws):
    ws.set_config(volume={"cold_apps_per_week": 10, "max_open_per_company": 1, "company_window_days": 60,
                          "reapply_after_rejection_days": 90})
    ws.run("tracker", "add-json", FIX / "data" / "matches.json", check=0)
    lid = _id(ws, "Lumen Pay")
    ws.run("tracker", "update", lid, "--status", "Package ready", check=0)
    r = ws.run("tracker", "company", "Lumen Pay", "--role", "Staff PM Risk")
    assert r.returncode == 1 and "LIMIT" in r.stdout and "eases" in r.stdout, r.stdout


# ---------- one response rate (P11) and reply due dates (P12) ----------

def test_one_response_rate_and_inbound_left_out(ws):
    ws.run("tracker", "add-json", FIX / "data" / "matches.json", check=0)
    lid, hid = _id(ws, "Lumen Pay"), _id(ws, "Harbor Health")
    ws.run("tracker", "update", lid, "--status", "Applied", "--channel", "Cold", check=0)
    ws.run("tracker", "update", lid, "--status", "Screening", check=0)
    ws.run("tracker", "update", hid, "--status", "Applied", "--channel", "Inbound", check=0)
    st = json.loads(ws.run("tracker", "stats", "--json").stdout)
    assert st["response_rate"] == 100, st   # 1 of 1: the inbound row isn't an application the user sent
    payload = json.loads(ws.run("build_dashboard", "--json", check=0).stdout)
    by = {r["company"]: r for r in payload["rows"]}
    assert by["Lumen Pay"]["responded"] and by["Lumen Pay"]["is_app"] and not by["Harbor Health"]["is_app"]


def test_reply_by_is_a_deadline_not_a_start(ws, tmp_path):
    ws.run("tracker", "add-json", FIX / "data" / "matches.json", check=0)
    soon = (dt.date.today() + dt.timedelta(days=3)).isoformat()
    ev = [{"company": "Lumen Pay", "role": "Senior Product Manager, Payments", "event_date": dt.date.today().isoformat(),
           "needs_reply": True, "reply_by": soon, "note": "asked for times"}]
    f = tmp_path / "ev.json"
    f.write_text(json.dumps(ev))
    ws.run("tracker", "apply-events", f, check=0)
    out = ws.run("tracker", "replies", check=0).stdout
    assert "due in 3 day(s)" in out and "-3" not in out, out
    row = next(r for r in rows(ws) if r["company"] == "Lumen Pay")
    assert row["reply_by"] == soon and row["reply_due"] == dt.date.today().isoformat()


# ---------- run plan (P09) and run bookkeeping (P28, P29) ----------

def test_career_pages_fall_back_to_the_first_run_of_the_week(ws):
    ws.set_config(run_profile="light", setup={"first_run": True},
                  schedule={"enabled": True, "days": ["Mon", "Wed", "Fri"], "time": "07:00", "mode": "", "scheduled_task": ""})
    p = json.loads(ws.run("run_plan", "--json", check=0).stdout)
    assert p["run_days"] == ["Mon", "Wed", "Fri"]
    if p["weekday"] in ("Mon", "Wed", "Fri") and not p["rest_day"]:
        assert p["career_pages"], "no run day is Tuesday, so the first run of the week reads career pages"
        assert "first run of the week" in p["career_pages_why"]


def test_lookback_uses_the_run_log(ws):
    ws.set_config(last_run="", setup={"first_run": True})
    two = (dt.datetime.now() - dt.timedelta(days=2)).strftime("%Y-%m-%dT%H:%M:%S")
    log = ws.path("data/run-log.csv")
    log.write_text(log.read_text() + f"{two},copilot,standard,5,2,2,0,1,no,\n")
    p = json.loads(ws.run("run_plan", "--json", check=0).stdout)
    assert p["lookback_since"] == (dt.date.today() - dt.timedelta(days=2)).isoformat()


def test_log_run_validates_and_records_profile(ws):
    assert ws.run("tracker", "log-run", "--found", "x").returncode != 0
    ws.run("tracker", "log-run", "--mode", "copilot", "--found", "4", "--career-pages", "yes", check=0)
    last = ws.path("data/run-log.csv").read_text().strip().splitlines()[-1]
    assert ",copilot," in last and ",4," in last and last.endswith(",yes,"), last


# ---------- insights (P19) ----------

def test_one_reply_is_not_a_pattern(ws):
    import sys
    sys.path.insert(0, str(ws.path("tools")))
    from insights import suggest
    res = {"applications": 20, "responses": 1, "rate": 5.0, "min_sample": 8, "dimensions": [
        {"name": "Where you applied", "groups": [
            {"group": "employer", "n": 10, "responses": 1, "rate": 10.0, "enough": True},
            {"group": "board", "n": 10, "responses": 0, "rate": 0.0, "enough": True}]}]}
    assert not any("Where you applied" in s for s in suggest(res))


def test_bullet_dash_and_years_are_read_right(ws, tmp_path):
    f = tmp_path / "r.md"
    f.write_text("Engineer with 9+ years building payment systems.\n- cut onboarding time 40% for 2M applicants a year\n")
    assert ws.run("checks", "numbers", f).returncode == 0, ws.run("checks", "numbers", f).stdout
