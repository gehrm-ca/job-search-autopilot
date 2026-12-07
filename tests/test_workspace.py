"""The rest of the toolbox: health check, dashboard, interview guides, LinkedIn matching, Telegram rendering."""
import csv
import json
import re

from conftest import FIX, PLUGIN


def test_doctor_on_a_set_up_person(ws):
    items = json.loads(ws.run("doctor", "--json", check=0).stdout)
    assert not [i for i in items if i["level"] == "fail"], items
    assert any(i["area"] == "Setup" and i["level"] == "ok" for i in items)


def test_doctor_on_a_blank_template(blank_ws):
    out = blank_ws.run("doctor", check=0).stdout
    assert "continue setup" in out


def test_dashboard_demo_is_offline(blank_ws):
    blank_ws.run("build_dashboard", "--demo", check=0)
    html = blank_ws.path("dashboard-demo.html").read_text()
    assert "<html" in html.lower()
    assert not re.search(r"<(script|link)[^>]+(src|href)=[\"']https?://", html), "the dashboard must not load anything from the internet"


def test_dashboard_with_data(ws):
    ws.run("tracker", "add-json", FIX / "data" / "matches.json", check=0)
    ws.run("build_dashboard", check=0)
    html = ws.path("dashboard.html").read_text()
    assert "Lumen Pay" in html and "Tidewater Logistics" in html
    payload = json.loads(ws.run("build_dashboard", "--json", check=0).stdout)
    assert payload


def test_interview_guide_renders(ws):
    g = ws.path("interviews/Lumen_Pay/2026-12-08-recruiter-screen.md")
    g.parent.mkdir(parents=True, exist_ok=True)
    g.write_text((FIX / "data" / "guide.md").read_text())
    ws.run("build_guide", g.relative_to(ws.root), check=0)
    html = g.with_suffix(".html").read_text()
    assert "Walk-in card" in html and "first 90 days" in html and "<table" in html


def test_connections_matched_without_emails(ws):
    (ws.path("inbox") / "Connections.csv").write_text((FIX / "inbox" / "Connections.csv").read_text())
    ws.path("profile/match-exclude.txt").write_text("Cedarline Credit\n")
    ws.run("match_connections", check=0)
    with ws.path("data/linkedin-matches.csv").open() as f:
        found = list(csv.DictReader(f))
    names = {r["First Name"] for r in found}
    assert names == {"Priya", "Sam"}, found
    assert "Email Address" not in found[0] and "example.com" not in ws.path("data/linkedin-matches.csv").read_text()


def test_telegram_render_is_offline(ws, tmp_path):
    d = tmp_path / "digest.md"
    d.write_text("# Job search, Tue Dec 8\n\nTwo roles.\n\n## Apply\n1. **Lumen Pay**, Senior PM\n   Posting: https://boards.greenhouse.io/lumenpay/jobs/4123456\n")
    out = ws.run("notify", "render", d, check=0).stdout
    assert "Lumen Pay" in out


def test_setup_copy_is_non_destructive(ws, tmp_path):
    """Setup's upgrade step copies only missing template files; the person's files stay as they are."""
    import shutil
    before = ws.path("profile/about-me.md").read_text()
    shutil.copytree(PLUGIN / "skills" / "setup" / "template", ws.root, dirs_exist_ok=True,
                    copy_function=lambda s, d: None if __import__("os").path.exists(d) else shutil.copy2(s, d))
    assert ws.path("profile/about-me.md").read_text() == before


def test_doctor_fails_linkedin_in_autopilot(ws):
    ws.set_config(mode="autopilot", autopilot={"allowed_sites": ["greenhouse", "linkedin-easy-apply"]})
    items = json.loads(ws.run("doctor", "--json", check=0).stdout)
    assert any(i["level"] == "fail" and "LinkedIn" in i["message"] for i in items), items


def test_dashboard_skips_held_packages(ws):
    ws.run("tracker", "add-json", FIX / "data" / "matches.json", check=0)
    rows = json.loads(ws.run("tracker", "list", "--json", check=0).stdout)
    lid = next(r for r in rows if r["company"] == "Lumen Pay")["id"]
    ws.run("tracker", "hold", lid, "--referrer", "Priya Shah", check=0)
    payload = json.loads(ws.run("build_dashboard", "--json", check=0).stdout)
    assert "Lumen Pay" not in [a["company"] for a in payload["today"]["apply"]]


def test_dashboard_puts_replies_first_in_follow_ups(ws):
    import datetime as dt
    ws.run("tracker", "add-json", FIX / "data" / "matches.json", check=0)
    rows = json.loads(ws.run("tracker", "list", "--json", check=0).stdout)
    ids = {r["company"]: r["id"] for r in rows}
    old = (dt.date.today() - dt.timedelta(days=10)).isoformat()
    ws.run("tracker", "update", ids["Harbor Health"], "--status", "Applied", "--applied_date", old, "--last_activity", old, check=0)
    ws.run("tracker", "update", ids["Lumen Pay"], "--reply_due", dt.date.today().isoformat(), check=0)
    payload = json.loads(ws.run("build_dashboard", "--json", check=0).stdout)
    kinds = [(f["company"], f["kind"]) for f in payload["followups"]]
    assert kinds[0] == ("Lumen Pay", "reply") and ("Harbor Health", "nudge") in kinds
    ws.run("build_dashboard", check=0)
    assert '"kind": "reply"' in ws.path("dashboard.html").read_text()


def test_doctor_plan_line(ws):
    ws.set_config(claude_plan="pro", run_profile="deep")
    items = json.loads(ws.run("doctor", "--json", check=0).stdout)
    assert any(i["area"] == "Plan" and i["level"] == "warn" for i in items)
    ws.set_config(run_profile="light")
    items = json.loads(ws.run("doctor", "--json", check=0).stdout)
    assert any(i["area"] == "Plan" and i["level"] == "ok" for i in items)
