#!/usr/bin/env python3
"""Build dashboard.html (a self-contained page: no internet needed) from the tracker and settings.

  python3 tools/build_dashboard.py            writes dashboard.html in the job-search folder
  python3 tools/build_dashboard.py --demo     writes dashboard-demo.html with made-up data (a preview)
  python3 tools/build_dashboard.py --json     print the data payload instead

Reads settings/config.json, data/tracker.csv, data/run-log.csv, data/today.json (written by the daily
run) and the digests/ folder. Open the result in any browser; it works offline and on a phone.
"""
import datetime as dt, json, random, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import is_application, responded, ROOT, TRACKER, RUNLOG, load_config, read_csv  # noqa: E402

TEMPLATE = Path(__file__).resolve().parent / "dashboard_template.html"
DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]

SETUP_PHASES = [
    ("basics", "Your details and application answers", "continue setup"),
    ("criteria", "Roles, companies and deal-breakers", "update my job criteria"),
    ("resume", "Master resume and career story bank", "work on my master resume"),
    ("voice", "Writing voice from your samples", "update my writing voice"),
    ("linkedin", "LinkedIn, job alerts and your network map", "set up my LinkedIn"),
    ("mode", "Co-pilot or autopilot", "change my automation mode"),
    ("notifications", "Email, Telegram and phone alerts", "change my notifications"),
    ("schedule", "Daily run scheduled", "schedule my daily job search"),
    ("first_run", "First run completed", "run my job search now"),
]


def next_run(schedule):
    days = schedule.get("days") or []
    hhmm = schedule.get("time") or ""
    if not days or not hhmm or not schedule.get("enabled", True):
        return ""
    try:
        h, m = (int(x) for x in hhmm.split(":"))
    except ValueError:
        return ""
    now = dt.datetime.now()
    for i in range(0, 8):
        d = now + dt.timedelta(days=i)
        cand = d.replace(hour=h, minute=m, second=0, microsecond=0)
        if DAYS[d.weekday()] in days and cand > now:
            return cand.isoformat(timespec="minutes")
    return ""


def company_slug(name):
    import re
    return re.sub(r"_+", "_", re.sub(r"[^A-Za-z0-9]+", "_", name or "")).strip("_")


def find_guide(company):
    """Newest round guide (.html, not the company prep sheet) in interviews/<Company>/, as a relative path."""
    d = ROOT / "interviews" / company_slug(company)
    if not d.is_dir():
        return ""
    guides = sorted((p for p in d.glob("*.html") if p.name != "company-prep.html"), reverse=True)
    return f"interviews/{d.name}/{guides[0].name}" if guides else ""


def derive_today(rows):
    """Fallback when the daily run has not written data/today.json."""
    ready = [r for r in rows if r.get("status") in ("Package ready", "Ready to submit", "Shortlisted")
             and not r.get("referral_status") == "drafted"
             and not (r.get("referral_status") == "asked" and (r.get("hold_until") or "") > dt.date.today().isoformat())]
    ready.sort(key=lambda r: -float(r.get("score") or r.get("fit") or 0))
    apply = [{"id": r["id"], "company": r["company"], "role": r["role"], "fit": r.get("fit", ""),
              "access": r.get("access", ""), "url": r.get("url", ""), "package": r.get("package", ""),
              "location": r.get("location", ""), "salary": r.get("salary", ""), "status": r["status"],
              "why": ""} for r in ready[:8]]
    soon = (dt.date.today() + dt.timedelta(days=7)).isoformat()
    live = [{"company": r["company"], "role": r["role"], "what": r.get("next_step") or r["status"],
             "when": r.get("next_step_due", "")}
            for r in rows if r.get("next_step_due") and r["next_step_due"] <= soon
            and r.get("status") not in ("Skipped", "Rejected", "Withdrawn", "Closed", "Ghosted", "Declined")]
    return {"date": dt.date.today().isoformat(), "apply": apply, "send": [], "live": live, "derived": True}


def payload():
    cfg = load_config()
    _, rows = read_csv(TRACKER)
    _, runs = read_csv(RUNLOG)
    today_file = ROOT / "data" / "today.json"
    today = json.loads(today_file.read_text(encoding="utf-8")) if today_file.exists() else derive_today(rows)
    if today.get("date") and today["date"] < (dt.date.today() - dt.timedelta(days=3)).isoformat():
        today = derive_today(rows)
    for item in today.get("live", []):
        if not item.get("guide"):
            item["guide"] = find_guide(item.get("company", ""))
    digests = sorted((ROOT / "digests").glob("*.md"), reverse=True)[:10] if (ROOT / "digests").exists() else []
    setup = cfg.get("setup", {})
    owner = cfg.get("owner", {})
    return {
        "generated": dt.datetime.now().isoformat(timespec="minutes"),
        "owner": {"name": owner.get("name", ""), "first": owner.get("first_name", "")},
        "mode": cfg.get("mode", "copilot"),
        "autopilot": cfg.get("autopilot", {}),
        "volume": cfg.get("volume", {}),
        "schedule": cfg.get("schedule", {}),
        "next_run": next_run(cfg.get("schedule", {})),
        "last_run": runs[-1]["date"] if runs else cfg.get("last_run", ""),
        "notifications": cfg.get("notifications", {}),
        "setup": [{"key": k, "label": label, "say": say, "done": bool(setup.get(k))} for k, label, say in SETUP_PHASES],
        "rows": [dict(r, responded=responded(r), is_app=is_application(r)) for r in rows],
        "runs": runs[-60:],
        "today": today,
        "digests": [{"name": p.stem, "path": f"digests/{p.name}"} for p in digests],
        "followups": next_steps(rows),
        "coach": coach_summary(rows),
        "conversations": conversations_summary(),
    }


def conversations_summary():
    """The leading measure (1.7): conversations started this week, and tier-1 companies with a way in (tools/paths.py)."""
    try:
        from coach import conversations_started
        return conversations_started() or None
    except Exception:
        return None


def coach_summary(rows):
    """The Coach block: each stage against its reference, the bottleneck, the running experiment (tools/coach.py)."""
    try:
        from coach import bottleneck, check
        b = bottleneck(rows)
        exp = check(rows)
        return {"stages": b["stages"], "bottleneck": b["bottleneck"], "name": b["name"], "why": b["why"],
                "experiment": exp[0] if exp else None}
    except Exception:
        return None


def next_steps(rows):
    """Replies waiting, then follow-ups by stage (tracker.py), for the Follow-ups block."""
    try:
        from tracker import reply_items
        out = [{"company": i["company"], "role": i["role"], "kind": "reply", "days": i["days"], "unit": "d",
                "text": "message waiting for your reply: " + i["when"]} for i in reply_items(rows)]
    except Exception:
        out = []
    try:
        from tracker import followup_items
        short = {"nudge": "since applying: a nudge is drafted if you have a contact",
                 "checkin": "since the interview: a check-in is drafted",
                 "last": "quiet: one last short note, then close it",
                 "close": "quiet: mark it ghosted to close the loop",
                 "feedback": "after a no: an optional feedback ask"}
        for i in followup_items(rows):
            r = i["row"]
            unit = " business days " if i["unit"] == "bd" else " days "
            out.append({"company": r["company"], "role": r["role"], "kind": i["kind"], "days": i["days"], "unit": i["unit"],
                        "text": ("" if i["kind"] == "feedback" else str(i["days"]) + unit) + short[i["kind"]]})
    except Exception:
        pass  # follow-ups are a convenience; never let them break the dashboard
    return out


def demo_payload():
    rnd = random.Random(7)
    companies = ["Northwind Health", "Lumen Pay", "Brightline Logistics", "Orbit Analytics", "Cedar Bank",
                 "Harbor Learning", "Pinecrest Energy", "Atlas Robotics", "Juniper Retail", "Summit Insurance",
                 "Keystone Software", "Riverstone Labs", "Bluebird Travel", "Meridian Foods", "Quarry Security"]
    roles = ["Senior Product Manager", "Product Manager, Growth", "Senior Program Manager", "Group Product Manager",
             "Principal Product Manager", "Product Lead, Payments", "Technical Program Manager"]
    sources = ["LinkedIn alert", "Career page", "Referral", "Web search", "Recruiter inbound"]
    channels = ["Cold", "Cold", "Cold", "Referral", "Warm intro", "Inbound"]
    order = ["Found", "Shortlisted", "Package ready", "Applied", "Screening", "Interviewing", "Final round", "Offer"]
    rows, today = [], dt.date.today()
    for i in range(64):
        d = today - dt.timedelta(days=rnd.randint(0, 70))
        ch = rnd.choice(channels)
        reach = rnd.random()
        boost = 0.35 if ch != "Cold" else 0.0
        if reach < 0.25:
            st = rnd.choice(["Found", "Shortlisted", "Package ready", "Skipped"])
        elif reach < 0.62 - boost:
            st = rnd.choice(["Applied", "Applied", "Rejected", "Ghosted"])
        elif reach < 0.85:
            st = rnd.choice(["Screening", "Rejected"])
        elif reach < 0.97:
            st = rnd.choice(["Interviewing", "Final round"])
        else:
            st = "Offer"
        was_applied = (st in order and order.index(st) >= 3) or st in ("Rejected", "Ghosted")
        applied = min(today, d + dt.timedelta(days=rnd.randint(0, 3))).isoformat() if was_applied else ""
        fit = rnd.randint(55, 96)
        rows.append({
            "id": f"J{i + 1:04d}", "company": rnd.choice(companies), "role": rnd.choice(roles),
            "location": rnd.choice(["Remote (US)", "Hybrid, Chicago", "Remote", "Hybrid, Denver", "On-site, Austin"]),
            "work_model": "", "salary": rnd.choice(["$150-180K", "$165-205K", "", "$140-170K"]),
            "source": rnd.choice(sources), "url": "https://example.com/jobs/" + str(1000 + i), "date_found": d.isoformat(),
            "fit": str(fit), "access": "referral" if ch == "Referral" else ("1st-degree" if ch == "Warm intro" else ("inbound" if ch == "Inbound" else "none")),
            "score": str(fit), "status": st, "status_date": "", "applied_date": applied,
            "channel": ch if applied else "", "contact": "", "next_step": "Prep: product sense case" if st == "Interviewing" else "",
            "next_step_due": (today + dt.timedelta(days=rnd.randint(1, 6))).isoformat() if st in ("Interviewing", "Final round") else "",
            "last_activity": (today - dt.timedelta(days=rnd.randint(0, 25))).isoformat(), "interviews": "",
            "package": f"applications/Demo_{i}" if st == "Package ready" else "", "outcome": "", "notes": "", "updated": ""})
        rows[-1]["status_date"] = rows[-1]["last_activity"]
    ready = [r for r in rows if r["status"] in ("Package ready", "Shortlisted")][:4]
    p = {
        "generated": dt.datetime.now().isoformat(timespec="minutes"),
        "owner": {"name": "Alex Morgan", "first": "Alex"}, "mode": "copilot",
        "autopilot": {"max_submits_per_day": 3, "min_fit": 75}, "volume": {"cold_apps_per_week": 10},
        "schedule": {"days": ["Mon", "Tue", "Wed", "Thu", "Fri"], "time": "07:00", "enabled": True},
        "next_run": next_run({"days": ["Mon", "Tue", "Wed", "Thu", "Fri"], "time": "07:00"}),
        "last_run": (dt.datetime.now() - dt.timedelta(hours=3)).isoformat(timespec="minutes"),
        "notifications": {"email_digest": True, "telegram": True},
        "setup": [{"key": k, "label": lab, "say": say, "done": k not in ("first_run",)} for k, lab, say in SETUP_PHASES],
        "rows": rows, "runs": [],
        "today": {"date": today.isoformat(), "apply": [
            {"id": r["id"], "company": r["company"], "role": r["role"], "fit": r["fit"], "access": r["access"],
             "url": r["url"], "package": r["package"] or "applications/" + r["company"].replace(" ", ""),
             "location": r["location"], "salary": r["salary"], "status": r["status"],
             "why": "Meets 7 of 8 stated requirements; gap: insurance domain"} for r in ready],
            "send": [{"to": "Priya Shah", "company": ready[0]["company"] if ready else "Cedar Bank", "channel": "LinkedIn message",
                      "relationship": "Former colleague (2019-2021)",
                      "text": "Hi Priya, hope all's well! I'm applying for the Senior PM role on your team. Would you be open to passing my name along? No worries if not. Thanks, Alex"}],
            "live": [{"company": "Orbit Analytics", "role": "Group Product Manager", "what": "Hiring manager interview", "when": (today + dt.timedelta(days=2)).isoformat(),
                      "guide": "interviews/Orbit_Analytics/hiring-manager.html"}]},
        "digests": [],
        "conversations": {"week": {"days": 7, "asks_answered": 2, "employer_replies": 1, "total": 3, "asks_sent": 5},
                          "month": {"days": 30, "asks_answered": 6, "employer_replies": 3, "total": 9, "asks_sent": 17},
                          "tier1_paths": {"companies": 6, "with_path": 4, "warm": 3}},
    }
    return p


def main(argv):
    demo = "--demo" in argv
    data = demo_payload() if demo else payload()
    if "--json" in argv:
        print(json.dumps(data, indent=1)); return 0
    html = TEMPLATE.read_text(encoding="utf-8")
    blob = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    html = html.replace("/*__DATA__*/{}", blob)
    out = ROOT / ("dashboard-demo.html" if demo else "dashboard.html")
    out.write_text(html, encoding="utf-8")
    n = len(data["rows"])
    print(f"wrote {out.name} ({n} role{'s' if n != 1 else ''} tracked)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
