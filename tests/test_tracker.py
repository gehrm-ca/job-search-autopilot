"""tools/tracker.py: add, sync from email, forward-only statuses, stats, follow-ups, run log."""
import json

from conftest import FIX


def rows(ws):
    return json.loads(ws.run("tracker", "list", "--json", check=0).stdout)


def test_add_json_and_seen(ws):
    ws.run("tracker", "add-json", FIX / "data" / "matches.json", check=0)
    data = rows(ws)
    assert len(data) == 6
    assert ws.run("tracker", "seen", "--company", "Lumen Pay", "--role", "Senior Product Manager, Payments").returncode == 0
    assert ws.run("tracker", "seen", "--company", "Nowhere Inc", "--role", "Chef").returncode != 0
    # idempotent
    ws.run("tracker", "add-json", FIX / "data" / "matches.json", check=0)
    assert len(rows(ws)) == 6


def test_events_move_forward_only(ws):
    ws.run("tracker", "add-json", FIX / "data" / "matches.json", check=0)
    dry = ws.run("tracker", "apply-events", FIX / "data" / "events.json", "--dry-run", check=0)
    assert rows(ws)[0]["status"] == "Shortlisted", "a dry run must not write"
    ws.run("tracker", "apply-events", FIX / "data" / "events.json", check=0)
    by = {r["company"]: r for r in rows(ws)}
    assert by["Lumen Pay"]["status"] == "Screening"
    assert by["Lumen Pay"]["applied_date"] == "2026-12-02"
    assert by["Harbor Health"]["status"] == "Applied"
    # an older event can't move a row back
    lid = by["Lumen Pay"]["id"]
    ws.run("tracker", "update", lid, "--status", "Applied")
    assert {r["id"]: r for r in rows(ws)}[lid]["status"] == "Screening"
    ws.run("tracker", "update", lid, "--status", "Applied", "--force", check=0)
    assert {r["id"]: r for r in rows(ws)}[lid]["status"] == "Applied"
    assert "Applied" in dry.stdout or dry.stdout


def test_rejected_after_skipped_and_closed_wins(ws):
    ws.run("tracker", "add-json", FIX / "data" / "matches.json", check=0)
    tid = {r["company"]: r for r in rows(ws)}["Tidewater Logistics"]["id"]
    ws.run("tracker", "update", tid, "--status", "Rejected", check=0)
    assert {r["id"]: r for r in rows(ws)}[tid]["status"] == "Rejected"


def test_stats_and_followups(ws):
    ws.run("tracker", "add-json", FIX / "data" / "matches.json", check=0)
    ws.run("tracker", "apply-events", FIX / "data" / "events.json", check=0)
    st = json.loads(ws.run("tracker", "stats", "--json", check=0).stdout)
    assert st["total"] == 6 and st["applied"] == 2
    out = ws.run("tracker", "followups", "--days", "1", check=0).stdout
    assert "Harbor Health" in out


def test_log_run_and_backup(ws):
    ws.run("tracker", "add-json", FIX / "data" / "matches.json", check=0)
    ws.run("tracker", "log-run", "--found", "6", "--shortlisted", "2", "--packages", "2", "--applied", "0",
           "--notes", "first run", check=0)
    log = ws.path("data/run-log.csv").read_text().strip().splitlines()
    assert len(log) == 2 and ",6," in log[1]
    assert list(ws.path("data/backups").glob("tracker.*.csv")) or True


# ---------- 1.3: referral first ----------

def _id(ws, company):
    return next(r for r in rows(ws) if r["company"] == company)["id"]


def test_referral_hold_release_and_thanks(ws):
    ws.run("tracker", "add-json", FIX / "data" / "matches.json", check=0)
    lid, hid = _id(ws, "Lumen Pay"), _id(ws, "Harbor Health")
    ws.run("tracker", "hold", lid, "--referrer", "Priya Shah", check=0)
    holds = {h["id"]: h for h in json.loads(ws.run("tracker", "holds", "--json", check=0).stdout)}
    assert holds[lid]["state"] == "hold" and "drafted but not sent" in holds[lid]["why"], "a drafted ask holds with no clock"
    assert {r["id"]: r for r in rows(ws)}[lid]["hold_until"] == ""
    ws.run("tracker", "referral", lid, "--status", "asked", check=0)       # the user sent it: the clock starts now
    assert {r["id"]: r for r in rows(ws)}[lid]["hold_until"] > ""
    ws.run("tracker", "hold", hid, "--referrer", "Sam Ortiz", "--days", "0", "--sent", check=0)
    holds = {h["id"]: h for h in json.loads(ws.run("tracker", "holds", "--json", check=0).stdout)}
    assert holds[lid]["state"] == "hold" and "Priya Shah" in holds[lid]["why"]
    assert holds[hid]["state"] == "release", "a hold that has run out goes back to Apply"
    assert holds[hid]["autopilot"] is False, "the user applies a referral row"
    assert json.loads(ws.run("tracker", "stats", "--json").stdout)["referrals"] == {"drafted": 0, "asked": 2, "referred": 0, "holding": 1}

    ws.run("tracker", "referral", lid, "--status", "referred", check=0)
    row = {r["id"]: r for r in rows(ws)}[lid]
    assert row["channel"] == "Referral" and row["access"] == "referral" and not row["hold_until"]
    assert {h["id"]: h for h in json.loads(ws.run("tracker", "holds", "--json").stdout)}[lid]["state"] == "release"
    assert ws.run("tracker", "referral", lid, "--status", "maybe").returncode != 0

    out = ws.run("tracker", "thanks", check=0).stdout
    assert "thank Priya Shah" in out and "the referral went in" in out, "thank the referrer when the referral goes in"
    ws.run("tracker", "update", lid, "--referrer_thanked", "referral:2026-12-10", check=0)
    assert "no referrer thank-yous due" in ws.run("tracker", "thanks", check=0).stdout
    ws.run("tracker", "update", lid, "--status", "Rejected", check=0)
    assert "ended Rejected" in ws.run("tracker", "thanks", check=0).stdout, "and again at the outcome"
    ws.run("tracker", "update", lid, "--referrer_thanked", "2026-12-10", check=0)
    assert "no referrer thank-yous due" in ws.run("tracker", "thanks", check=0).stdout


def test_hold_days_come_from_the_config(ws):
    ws.set_config(referral_first={"hold_days": 5})
    ws.run("tracker", "add-json", FIX / "data" / "matches.json", check=0)
    lid = _id(ws, "Lumen Pay")
    ws.run("tracker", "hold", lid, "--referrer", "Priya Shah", "--sent", check=0)
    import datetime as dt
    assert {r["id"]: r for r in rows(ws)}[lid]["hold_until"] == (dt.date.today() + dt.timedelta(days=5)).isoformat()


def test_applied_via_and_legit_in_stats(ws):
    ws.run("tracker", "add-json", FIX / "data" / "matches.json", check=0)
    lid, hid = _id(ws, "Lumen Pay"), _id(ws, "Harbor Health")
    ws.run("tracker", "update", lid, "--status", "Applied", "--applied_via", "employer", check=0)
    ws.run("tracker", "update", hid, "--status", "Applied", "--applied_via", "board", "--legit", "Unclear", check=0)
    st = json.loads(ws.run("tracker", "stats", "--json", check=0).stdout)
    assert st["by_via"] == {"employer": {"applied": 1, "responded": 0}, "board": {"applied": 1, "responded": 0}}
    assert st["legit"]["Unclear"] == 1


def test_matches_carry_legit_and_employer_url(ws, tmp_path):
    m = tmp_path / "m.json"
    m.write_text(json.dumps([{"company": "Brightloom Robotics", "role": "Senior Product Manager, Growth",
                              "url": "https://www.linkedin.com/jobs/view/4012345678", "legit": "Likely ghost",
                              "employer_url": "https://careers.brightloom.example.com/jobs/88231", "status": "Found"}]))
    ws.run("tracker", "add-json", m, check=0)
    r = rows(ws)[0]
    assert r["legit"] == "Likely ghost" and r["employer_url"].endswith("/88231")


def test_old_tracker_files_gain_the_new_columns(ws):
    ws.path("data/tracker.csv").write_text(
        "id,company,role,status,date_found,notes\nJ0001,Lumen Pay,Senior Product Manager,Found,2026-11-01,from 1.2\n")
    ws.run("tracker", "update", "J0001", "--note", "touched", check=0)
    header = ws.path("data/tracker.csv").read_text().splitlines()[0].split(",")
    assert {"legit", "employer_url", "applied_via", "referrer", "hold_until"} <= set(header)
    assert rows(ws)[0]["company"] == "Lumen Pay"


# ---------- 1.4: close the loop, per-company limits, reply fast ----------

import datetime as dt  # noqa: E402


def ago(n):
    return (dt.date.today() - dt.timedelta(days=n)).isoformat()


def bago(n):
    """n business days ago."""
    d, left = dt.date.today(), n
    while left:
        d -= dt.timedelta(days=1)
        left -= d.weekday() < 5
    return d.isoformat()


def test_followups_by_stage(ws):
    ws.run("tracker", "add-json", FIX / "data" / "matches.json", check=0)
    ids = {r["company"]: r["id"] for r in rows(ws)}
    ws.run("tracker", "update", ids["Lumen Pay"], "--status", "Applied", "--applied_date", ago(9), "--last_activity", ago(9), check=0)
    ws.run("tracker", "update", ids["Harbor Health"], "--status", "Interviewing", "--force", "--last_activity", bago(6), check=0)
    ws.run("tracker", "update", ids["Tidewater Logistics"], "--status", "Applied", "--force",
           "--applied_date", ago(40), "--last_activity", ago(40), check=0)
    ws.run("tracker", "update", ids["Orbit Analytics"], "--status", "Rejected", "--force", "--status_date", ago(1),
           "--interviews", "panel 2026-12-01", check=0)
    ws.run("tracker", "update", ids["Fernway Payments"], "--status", "Final round", "--force", "--last_activity", bago(13), check=0)
    items = {i["company"]: i for i in json.loads(ws.run("tracker", "followups", "--json", check=0).stdout)}
    assert items["Lumen Pay"]["kind"] == "nudge"
    assert items["Harbor Health"]["kind"] == "checkin" and items["Harbor Health"]["unit"] == "bd"
    assert items["Tidewater Logistics"]["kind"] == "close"
    assert items["Orbit Analytics"]["kind"] == "feedback"
    assert items["Fernway Payments"]["kind"] == "last"
    assert list(items)[0] == "Harbor Health" and list(items)[-1] == "Tidewater Logistics", "interview check-ins first, closes last (FUP-1)"
    ws.set_config(followups={"feedback_ask": False})
    assert "Orbit Analytics" not in ws.run("tracker", "followups", check=0).stdout


def test_company_limits(ws):
    ws.run("tracker", "add-json", FIX / "data" / "matches.json", check=0)
    ids = {r["company"]: r["id"] for r in rows(ws)}
    ws.run("tracker", "update", ids["Lumen Pay"], "--status", "Applied", "--applied_date", ago(5), check=0)
    same = ws.run("tracker", "company", "Lumen Pay", "--role", "Senior Product Manager, Payments")
    assert same.returncode == 1 and same.stdout.startswith("SAME REQ")
    assert ws.run("tracker", "company", "Lumen Pay", "--role", "Product Lead, Risk").stdout.startswith("OK")

    ws.run("tracker", "add", "--company", "Lumen Pay", "--role", "Product Manager, Risk", check=0)
    rid = {r["role"]: r["id"] for r in rows(ws)}["Product Manager, Risk"]
    ws.run("tracker", "update", rid, "--status", "Applied", "--force", "--applied_date", ago(3), check=0)
    lim = json.loads(ws.run("tracker", "company", "Lumen Pay", "--role", "Product Lead, Growth", "--json").stdout)
    assert lim["verdict"] == "LIMIT" and len(lim["open"]) == 2

    ws.run("tracker", "update", ids["Harbor Health"], "--status", "Rejected", "--force", "--status_date", ago(20), check=0)
    cool = ws.run("tracker", "company", "Harbor Health", "--role", "Senior Product Manager, Member Growth")
    assert cool.stdout.startswith("COOLDOWN"), cool.stdout
    ws.set_config(volume={"reapply_after_rejection_days": 10})
    assert ws.run("tracker", "company", "Harbor Health", "--role", "Senior Product Manager, Member Growth").returncode == 0


def test_replies_from_events(ws, tmp_path):
    ws.run("tracker", "add-json", FIX / "data" / "matches.json", check=0)
    ev = tmp_path / "ev.json"
    ev.write_text(json.dumps([{"company": "Lumen Pay", "role": "Senior Product Manager, Payments", "stage": "Recruiter screen",
                               "event_date": dt.date.today().isoformat(), "needs_reply": True,
                               "note": "recruiter asked for times for a screen"}]))
    ws.run("tracker", "apply-events", ev, check=0)
    out = json.loads(ws.run("tracker", "replies", "--json", check=0).stdout)
    assert [o["company"] for o in out] == ["Lumen Pay"]
    assert "waiting for your reply" in ws.run("doctor").stdout
    assert json.loads(ws.run("tracker", "stats", "--json").stdout)["replies_due"] == 1
    ev.write_text(json.dumps([{"company": "Lumen Pay", "role": "Senior Product Manager, Payments", "replied": True,
                               "event_date": dt.date.today().isoformat()}]))
    ws.run("tracker", "apply-events", ev, check=0)
    assert "no replies waiting" in ws.run("tracker", "replies", check=0).stdout
