"""tools/review.py: when the week-one review is due, what it reports, and recording it."""
import datetime as dt
import json

from conftest import FIX


def setup_days_ago(ws, n):
    ws.set_config(review={"setup_completed_on": (dt.date.today() - dt.timedelta(days=n)).isoformat()})


def test_not_due_before_day_seven(ws):
    setup_days_ago(ws, 3)
    r = ws.run("review", "due")
    assert r.returncode == 1 and "day 3 of 7" in r.stdout


def test_due_on_day_seven_and_doctor_says_so(ws):
    setup_days_ago(ws, 8)
    r = ws.run("review", "due")
    assert r.returncode == 0 and "due" in r.stdout
    assert "review my first week" in ws.run("doctor").stdout


def test_done_stops_it(ws):
    setup_days_ago(ws, 9)
    ws.run("review", "done", check=0)
    assert ws.config()["review"]["week_one_done"] is True
    assert ws.run("review", "due").returncode == 1
    assert "review my first week" not in ws.run("doctor").stdout


def test_falls_back_to_first_run_date(ws):
    first = (dt.date.today() - dt.timedelta(days=10)).isoformat()
    ws.path("data/run-log.csv").write_text(f"date,mode,found,shortlisted,packages,applied,notes_drafted,notes\n{first},copilot,6,2,2,0,1,\n")
    assert ws.run("review", "due").returncode == 0


def test_week_summary_and_hints(ws):
    setup_days_ago(ws, 7)
    since = (dt.date(2026, 11, 30)).isoformat()
    ws.run("tracker", "add-json", FIX / "data" / "matches.json", check=0)
    ws.run("tracker", "apply-events", FIX / "data" / "events.json", check=0)
    ws.path("feedback/edits.md").write_text(ws.path("feedback/edits.md").read_text() +
        "| 2026-12-02 | Sam / Lumen Pay | draft | sent | tone |\n| 2026-12-03 | Priya / Lumen Pay | draft | sent | tone, length |\n"
        "| 2026-12-04 | Dana / Harbor | draft | sent | tone |\n")
    s = json.loads(ws.run("review", "week", "--since", since, "--json", check=0).stdout)
    assert s["found"] == 6 and s["skipped"] == 4 and s["applied"] == 2 and s["responses"] == 1
    assert s["top_skip_reasons"][0] == ["requires an active security clearance", 3]
    assert s["edits"] == 3 and s["edit_tags"]["tone"] == 3
    text = " ".join(s["hints"])
    assert "security clearance" in text and "\"tone\"" in text
    plain = ws.run("review", "week", "--since", since, check=0).stdout
    assert "Hints:" in plain
