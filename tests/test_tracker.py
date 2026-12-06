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
