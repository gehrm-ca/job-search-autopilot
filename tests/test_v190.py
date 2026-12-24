"""1.9.0: know when to change something. The Coach's bad-luck check, the typical timeline, reply rates by channel,
two new levers, a thank-you that does work, and learning from roles the user passes on (made-up companies only)."""
import csv
import datetime as dt
import json
import sys

import pytest

from conftest import PLUGIN, REPO

sys.path.insert(0, str(REPO / "evals" / "coach"))
import histories  # noqa: E402

SKILLS = PLUGIN / "skills"
TOOLS = SKILLS / "setup" / "template" / "tools"
TODAY = dt.date.today()


def write_tracker(ws, rs):
    path = ws.path("data/tracker.csv")
    fields = path.read_text().splitlines()[0].split(",")
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        for r in rs:
            w.writerow(r)


def apps(n, days_ago_first, days_ago_last, status="Applied", start=1, **kw):
    """n applications spread between two ages, all made-up."""
    out = []
    for j in range(n):
        ago = days_ago_first - (j * (days_ago_first - days_ago_last)) // max(1, n - 1)
        d = (TODAY - dt.timedelta(days=ago)).isoformat()
        out.append(dict({"id": f"J{start + j:04d}", "company": f"Example Co {start + j}", "role": "Product Manager",
                         "date_found": d, "applied_date": d, "status": status, "status_date": d, "channel": "Cold"}, **kw))
    return out


def week(ws):
    return json.loads(ws.run("coach", "week", "--json", check=0).stdout)


# ---------------------------------------------------------------- bad luck or a problem
def test_luck_math_matches_the_guide():
    sys.path.insert(0, str(TOOLS))
    import coach
    rows = apps(20, 30, 8)
    l = coach.luck(rows, {"pace": {"weekly_target_applications": 8}}, TODAY)
    assert l["chance"] == round(0.95 ** 20, 3) and "about 1 time in 3" in l["line"]
    rows = apps(40, 13, 8)
    l = coach.luck(rows, {}, TODAY)
    assert "about 1 time in 8" in l["line"] and l["verdict"] == "luck"
    rows = apps(45, 13, 8)
    assert coach.luck(rows, {}, TODAY)["verdict"] == "change"


def test_one_quiet_week_is_luck_two_mean_change(ws):
    write_tracker(ws, apps(12, 12, 7))
    l = week(ws)["luck"]
    assert l["verdict"] == "luck" and "keep going" in l["line"] and l["quiet_weeks"] == 1
    write_tracker(ws, apps(12, 20, 7))
    l = week(ws)["luck"]
    assert l["verdict"] == "change" and "fit, resume or how you apply" in l["line"] and l["quiet_weeks"] == 2


def test_few_applications_point_to_pace_not_luck(ws):
    write_tracker(ws, apps(3, 25, 10))
    l = week(ws)["luck"]
    assert l["verdict"] == "pace" and "too few to judge" in l["line"]
    write_tracker(ws, apps(3, 10, 8))
    assert week(ws)["luck"]["verdict"] == "early"


def test_a_reply_resets_the_count_and_own_rate_takes_over(ws):
    old = apps(30, 80, 40, start=1)
    for r in old[::6] + [old[-1]]:
        r["status"] = "Screening"
    recent = apps(6, 20, 8, start=100)
    write_tracker(ws, old + recent)
    l = week(ws)["luck"]
    assert l["quiet_applications"] == 6, "only applications since the last reply count"
    assert l["rate_basis"].startswith("your own rate, 6 of 33")


def test_no_applications_says_nothing(ws):
    l = week(ws)["luck"]
    assert l["line"] == "" and l["verdict"] == "early"


# ---------------------------------------------------------------- timeline and channels
def test_timeline_against_the_typical_search(ws):
    write_tracker(ws, apps(10, 39, 8))
    t = week(ws)["timeline"]
    assert t["day"] == 40 and "day 52" in t["line"] and "day 102" in t["line"] and "three to four months" in t["line"]
    ws.set_config(coach={"search_started": (TODAY - dt.timedelta(days=99)).isoformat()})
    assert week(ws)["timeline"]["day"] == 100


def test_channel_rates_sit_beside_published_ones(ws):
    rows = apps(10, 60, 30, applied_via="employer", start=1) + apps(10, 60, 30, applied_via="board", start=50)
    rows[0]["status"] = "Screening"
    write_tracker(ws, rows)
    c = week(ws)["channels"]
    groups = {g["group"]: g for g in c["groups"]}
    assert groups["employer site"]["k"] == 1 and groups["employer site"]["typical"] == 0.060
    assert groups["job boards"]["n"] == 10 and groups["job boards"]["typical"] == 0.034
    assert any("5% to 10%" in line for line in c["lines"]) and any("By channel" in line for line in c["lines"])


def test_new_references_are_sourced():
    b = json.loads((TOOLS / "coach_benchmarks.json").read_text())
    for group in ("by_via", "by_source", "by_work_model"):
        for name, d in b["rates"][group].items():
            assert d["source"] and d["url"].startswith("https://") and d["covers"] and 0 < d["value"] < 1, name
    assert b["timeline"]["days_to_first_interview"] == 52 and b["timeline"]["days_to_first_offer"] == 102


# ---------------------------------------------------------------- levers
def test_widen_location_only_for_a_remote_only_search(ws):
    sys.path.insert(0, str(TOOLS))
    import coach
    remote = apps(20, 80, 20, work_model="remote")
    ids = [l["id"] for l in coach.levers_for("hearing_back", remote, {}, TODAY)]
    assert "widen-location" in ids
    mixed = apps(10, 80, 20, work_model="remote") + apps(10, 80, 20, work_model="hybrid", start=50)
    assert "widen-location" not in [l["id"] for l in coach.levers_for("hearing_back", mixed, {}, TODAY)]


def test_apply_then_note_moves_the_first_follow_up_to_day_3(ws):
    write_tracker(ws, apps(1, 4, 4))
    before = ws.run("tracker", "followups", check=0).stdout
    assert "Example Co 1" not in before, "day 4 is too early at the default 7 days"
    ws.set_config(followups={"note_on_apply": True})
    assert "Example Co 1" in ws.run("tracker", "followups", check=0).stdout
    assert json.loads((SKILLS / "setup/template/settings/config.json").read_text())["followups"]["note_on_apply"] is False
    assert "followups.note_on_apply" in (SKILLS / "apply/SKILL.md").read_text()


def test_new_levers_are_documented():
    ref = (SKILLS / "coach/references/levers.md").read_text()
    assert "`widen-location`" in ref and "`apply-then-note`" in ref


# ---------------------------------------------------------------- the thank-you
def test_thank_you_carries_the_better_answer():
    shape = (SKILLS / "outreach/references/note-shapes.md").read_text()
    assert "Weakest answer, rewritten" in shape and "One thing they didn't get to say" in shape and "A work sample" in shape
    assert "never more than one of the three" in shape
    debrief = (SKILLS / "interview-prep/references/drills-and-debrief.md").read_text()
    assert "step 2 rewrite as the clearer answer" in debrief


# ---------------------------------------------------------------- learning from passes
def lead_rows(n, reason_attrs=None):
    rs = []
    for j in range(n):
        d = (TODAY - dt.timedelta(days=2)).isoformat()
        rs.append(dict({"id": f"J{j + 1:04d}", "company": f"Example Co {j + 1}", "role": "Product Manager",
                        "date_found": d, "status": "Shortlisted", "status_date": d}, **(reason_attrs or {})))
    return rs


def test_a_pass_records_the_reason_and_skips_the_role(ws):
    write_tracker(ws, lead_rows(1, {"work_model": "onsite"}))
    r = ws.run("passes", "pass", "J0001", "--reason", "Location!")
    assert "Skipped (passed: location" in r.stdout
    row = json.loads(ws.run("tracker", "list", "--json", check=0).stdout)[0]
    assert row["status"] == "Skipped" and "passed by you: location" in row["notes"]
    assert "location" in ws.path("data/passes.csv").read_text()


def test_passing_on_an_application_is_refused(ws):
    write_tracker(ws, apps(1, 5, 5))
    r = ws.run("passes", "pass", "J0001", "--reason", "pay", check=None)
    assert r.returncode != 0 and "Withdrawn" in (r.stdout + r.stderr)


def test_three_alike_propose_a_rule_kept_only_on_a_yes(ws):
    write_tracker(ws, lead_rows(4, {"work_model": "onsite", "location": "Example City"}))
    for i in (1, 2):
        ws.run("passes", "pass", f"J000{i}", "--reason", "location")
    assert json.loads(ws.run("passes", "suggest", "--json").stdout) == [], "two passes aren't enough"
    ws.run("passes", "pass", "J0003", "--reason", "location")
    s = json.loads(ws.run("passes", "suggest", "--json").stdout)
    assert s[0]["reason"] == "location" and s[0]["passes"] == 3 and s[0]["common"]["work_model"] == "onsite"
    assert "Learned from roles" not in ws.path("profile/criteria.md").read_text(), "nothing changes without a yes"
    ws.run("passes", "keep", "--reason", "location", "--kind", "skip", "--rule", "Skip onsite roles in Example City")
    crit = ws.path("profile/criteria.md").read_text()
    assert "## Learned from roles you passed on" in crit and "- L1 · skip · location" in crit
    assert json.loads(ws.run("passes", "suggest", "--json").stdout) == [], "a reason with a rule isn't proposed again"
    assert json.loads(ws.run("passes", "rules", "--json").stdout)[0]["id"] == "L1"


def test_declined_reasons_wait_30_days(ws):
    write_tracker(ws, lead_rows(3))
    for i in (1, 2, 3):
        ws.run("passes", "pass", f"J000{i}", "--reason", "pay")
    ws.run("passes", "decline", "--reason", "pay")
    assert json.loads(ws.run("passes", "suggest", "--json").stdout) == []


def test_forget_removes_the_rule_and_reopens_what_it_skipped(ws):
    write_tracker(ws, lead_rows(4))
    for i in (1, 2, 3):
        ws.run("passes", "pass", f"J000{i}", "--reason", "travel")
    ws.run("passes", "keep", "--reason", "travel", "--kind", "skip", "--rule", "Skip roles with more than 25% travel")
    ws.run("tracker", "update", "J0004", "--status", "Skipped", "--note", "rule L1: Skip roles with more than 25% travel")
    r = ws.run("passes", "forget", "l1")
    assert "1 role it skipped" in r.stdout and "J0004" in r.stdout
    rows = {x["id"]: x for x in json.loads(ws.run("tracker", "list", "--json", check=0).stdout)}
    assert rows["J0004"]["status"] == "Found" and rows["J0001"]["status"] == "Skipped", "your own passes stay passed"
    assert "L1 ·" not in ws.path("profile/criteria.md").read_text()


def test_learned_rules_reach_scoring_and_the_user():
    scoring = (SKILLS / "daily-run/references/scoring.md").read_text()
    assert "Learned from roles you passed on" in scoring and "rule L<n>" in scoring
    assert "passes.py pass" in (SKILLS / "apply/SKILL.md").read_text()
    assert "passes.py suggest" in (SKILLS / "daily-run/references/weekly.md").read_text()
    assert "pass on <company>" in (SKILLS / "setup/template/START-HERE.md").read_text()


# ---------------------------------------------------------------- the weekly read and expectations
def test_friday_digest_and_setup_use_it():
    weekly = (SKILLS / "daily-run/references/weekly.md").read_text()
    assert "python3 tools/coach.py week" in weekly
    assert "three to four months" in (SKILLS / "setup/SKILL.md").read_text()
    assert "three to four months" in (SKILLS / "setup/references/00-quick-start.md").read_text()
    coach_skill = (SKILLS / "coach/SKILL.md").read_text()
    assert "week.luck.verdict" in coach_skill and "Quiet stretch" in coach_skill


@pytest.mark.parametrize("name", histories.SCENARIOS)
def test_the_planted_bottlenecks_still_hold(ws, name):
    """Replay: the 1.9.0 Coach still names every planted bottleneck, and its weekly read never crashes."""
    h = histories.build(name)
    write_tracker(ws, h["rows"])
    ws.set_config(**h["config"])
    if h["offers"]:
        ws.path("data/offers.csv").write_text(h["offers"])
    b = json.loads(ws.run("coach", "bottleneck", "--json", check=0).stdout)
    assert b["bottleneck"] == h["expect"]
    assert set(week(ws)) == {"luck", "timeline", "channels"}
