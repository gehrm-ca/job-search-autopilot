"""tools/insights.py (the monthly learning loop) and review.py pace (the weekly check on load)."""
import csv
import datetime as dt
import io
import json


def ago(n):
    return (dt.date.today() - dt.timedelta(days=n)).isoformat()


def write_rows(ws, rows):
    header = ws.path("data/tracker.csv").read_text().splitlines()[0].split(",")
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=header)
    w.writeheader()
    for i, r in enumerate(rows, 1):
        w.writerow({k: "" for k in header} | {"id": f"J{i:04d}"} | r)
    ws.path("data/tracker.csv").write_text(buf.getvalue())


def app(company, via, status, applied=30, found=None, **kw):
    return {"company": company, "role": "Senior Product Manager", "status": status, "applied_via": via,
            "applied_date": ago(applied), "date_found": ago(found if found is not None else applied + 1),
            "status_date": ago(applied - 5), **kw}


def test_too_few_to_judge(ws):
    write_rows(ws, [app(f"Co{i}", "employer", "Applied") for i in range(4)])
    res = json.loads(ws.run("insights", "--json", check=0).stdout)
    assert res["applications"] == 4
    assert "Check back" in res["suggestions"][0]


def test_finds_what_works_and_ignores_young_applications(ws):
    rows = []
    for i in range(10):
        rows.append(app(f"Emp{i}", "employer", "Screening" if i < 4 else "Applied", fit="88"))
    for i in range(10):
        rows.append(app(f"Board{i}", "board", "Rejected" if i < 2 else "Applied", fit="78"))
    rows.append(app("Brandnew", "board", "Screening", applied=3))          # too young to count
    rows.append(app("Talked", "board", "Rejected", interviews="panel 2026-11-20"))  # a no after interviews is still an answer
    write_rows(ws, rows)
    res = json.loads(ws.run("insights", "--json", check=0).stdout)
    assert res["applications"] == 21 and res["responses"] == 5
    via = {g["group"]: g for g in next(d for d in res["dimensions"] if d["name"] == "Where you applied")["groups"]}
    assert via["employer"]["rate"] == 40.0 and via["board"]["responses"] == 1
    text = " ".join(res["suggestions"])
    assert "'employer'" in text and "Lean toward the first" in text
    assert "nothing changes until you say so" in ws.run("insights", check=0).stdout


def test_low_rate_suggests_people_and_adjacent_titles(ws):
    write_rows(ws, [app(f"Co{i}", "board", "Applied" if i else "Screening") for i in range(32)])
    text = " ".join(json.loads(ws.run("insights", "--json", check=0).stdout)["suggestions"])
    assert "adjacent titles" in text


def test_pace_suggests_a_light_week_after_a_run_of_nos(ws):
    write_rows(ws, [app(f"Co{i}", "board", "Rejected", applied=20, status_date=ago(i)) for i in range(6)])
    p = json.loads(ws.run("review", "pace", "--json", check=0).stdout)
    assert p["nos_14d"] == 6 and "light week" in p["suggestion"]


def test_pace_says_stop_when_targets_are_met(ws):
    ws.set_config(pace={"weekly_target_applications": 2, "weekly_target_people": 1})
    write_rows(ws, [app(f"Co{i}", "employer", "Applied", applied=0, referral_date=ago(0)) for i in range(2)])
    p = json.loads(ws.run("review", "pace", "--json", check=0).stdout)
    assert p["applications"] == 2 and p["people"] == 2
    assert "fine to stop here" in p["suggestion"]
    assert "applications 2 of 2" in ws.run("review", "pace", check=0).stdout


def test_monthly_look_due_and_done(ws):
    write_rows(ws, [app(f"Co{i}", "board", "Applied") for i in range(9)])
    assert ws.run("insights", "due").returncode == 0
    ws.run("insights", "done", check=0)
    r = ws.run("insights", "due")
    assert r.returncode == 1 and "done 0 day(s) ago" in r.stdout


def test_pace_counts_skipped_runs_only_after_setup(ws):
    ws.set_config(schedule={"enabled": True, "days": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]},
                  review={"setup_completed_on": ""})
    ws.path("data/run-log.csv").write_text("date,mode,found,shortlisted,packages,applied,notes_drafted,notes\n")
    assert json.loads(ws.run("review", "pace", "--json", check=0).stdout)["skipped_runs_7d"] == 0
    ws.set_config(review={"setup_completed_on": ago(4)})
    assert json.loads(ws.run("review", "pace", "--json", check=0).stdout)["skipped_runs_7d"] == 4
