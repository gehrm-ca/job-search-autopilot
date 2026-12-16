#!/usr/bin/env python3
"""Health check for your job-search folder: what's set up, what's missing, and what to say to fix it.

  python3 tools/doctor.py            plain report
  python3 tools/doctor.py --json     the same as data

Checks Python and the resume builder, the folder layout, settings, how complete your profile and
career story are, notifications, and when the search last ran. Changes nothing.
"""
import datetime as dt, importlib.util, json, re, shutil, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ROOT, load_config, read_csv, today  # noqa: E402

results = []


def add(level, area, msg, fix=""):
    results.append({"level": level, "area": area, "message": msg, "fix": fix})


def text(rel):
    p = ROOT / rel
    return p.read_text(encoding="utf-8", errors="ignore") if p.exists() else None


def main(argv):
    # environment
    v = sys.version_info
    add("ok" if v >= (3, 9) else "fail", "Python", f"Python {v.major}.{v.minor}", "" if v >= (3, 9) else "Install Python 3.9 or newer")
    if importlib.util.find_spec("docx"):
        add("ok", "Python", "python-docx installed (resumes and letters)")
    else:
        add("fail", "Python", "python-docx is missing, so resumes can't be built", "pip install python-docx")
    add("ok" if shutil.which("soffice") or shutil.which("libreoffice") else "info", "Python",
        "LibreOffice found (PDF copies)" if shutil.which("soffice") or shutil.which("libreoffice") else "No LibreOffice: resumes are Word files only (fine; Word or Pages export PDFs)")

    # layout
    for rel in ("settings/config.json", "profile/about-me.md", "profile/criteria.md", "resume/career-corpus.md",
                "resume/approved-numbers.md", "data/tracker.csv", "tools/checks.py", "interviews/interview-log.md"):
        if not (ROOT / rel).exists():
            add("fail", "Folder", f"{rel} is missing", 'say "continue setup" (it restores missing files without touching yours)')
    cfg = load_config()

    # settings
    setup = cfg.get("setup", {})
    todo = [k for k, done in setup.items() if not done and k not in ("interview_ready",)]   # a checklist, not a phase
    if not (cfg.get("quick_start") or {}).get("on"):      # after a quick start, the short steps below say it instead
        add("ok" if not todo else "warn", "Setup", "all setup steps done" if not todo else f"setup steps not done yet: {', '.join(todo)}",
            "" if not todo else 'say "continue setup"')
    try:                                   # 1.7: after a ten-minute start, the rest of setup is short daily steps
        from quickstart import remaining
        left = remaining(cfg)
        if left:
            add("info", "Setup", f"{len(left)} short step(s) left after the quick start, about "
                f"{sum(x['minutes'] for x in left)} minutes: " + "; ".join(x["do"] for x in left),
                f'say "continue setup" for the next one ({left[0]["minutes"]} minutes)')
    except Exception:
        pass
    prof = cfg.get("run_profile", "standard")
    add("ok" if prof in cfg.get("profiles", {}) else "warn", "Settings", f"run size: {prof}; mode: {cfg.get('mode', 'copilot')}",
        "" if prof in cfg.get("profiles", {}) else 'say "switch to standard mode"')
    if cfg.get("mode") == "autopilot" and any("linkedin" in s.lower() for s in cfg.get("autopilot", {}).get("allowed_sites", [])):
        add("fail", "Settings", "autopilot is allowed to submit on LinkedIn, which LinkedIn's rules prohibit for automated tools",
            'say "switch to autopilot" to pick sites again (LinkedIn roles wait for you, or go through the employer\'s own site)')
    try:
        from offer_compare import CSV as OFFERS, load as load_offers, summary, settings as offer_settings
        if OFFERS.exists():
            st = offer_settings()
            rows, errs = load_offers(OFFERS, st["discount"])
            for o in summary(rows, st, dt.date.today()):
                if o["open"] and o["days_left"] is not None and 0 <= o["days_left"] <= 3:
                    add("warn", "Offers", f"{o['company']}: decision deadline in {o['days_left']} day(s)", 'say "help me decide"')
            if errs:
                add("warn", "Offers", f"data/offers.csv has {len(errs)} problem(s)", "python3 tools/offer_compare.py --check")
    except Exception:
        pass  # the offer check is a convenience; never let it break the health check
    plan = str(cfg.get("claude_plan", "")).lower()
    sizes = {"light": "2 packages, 2 notes, no LinkedIn pages", "standard": "4 packages, 4 notes, 15 LinkedIn pages",
             "deep": "8 packages, 8 notes, 25 LinkedIn pages"}
    if plan == "pro" and prof == "deep":
        add("warn", "Plan", f"deep runs ({sizes['deep']} each) on the Pro plan can hit the usage limit partway through a run",
            'say "switch to standard mode", or keep deep for days you aren\'t using Claude much otherwise')
    elif plan == "pro":
        add("ok", "Plan", f"{prof} runs ({sizes.get(prof, 'see the config')}) fit the Pro plan; if a run stops on a usage limit, say \"switch to light mode\"")
    elif plan:
        add("ok", "Plan", f"Claude {plan}: any run size fits")
    else:
        add("info", "Plan", "Claude plan not recorded (helps size the daily run)", 'say "I\'m on the Pro plan" (or Max, Team)')
    try:
        _, trows = read_csv(ROOT / "data" / "tracker.csv")
        waiting = [r for r in trows if r.get("reply_due")]
        if waiting:
            add("warn", "Replies", f"{len(waiting)} message(s) from employers waiting for your reply", "python3 tools/tracker.py replies")
    except Exception:
        pass
    sch = cfg.get("schedule", {})
    if sch.get("enabled"):
        add("ok", "Schedule", f"{'automatic' if sch.get('mode') != 'reminder' else 'reminder'}: {', '.join(sch.get('days', []))} at {sch.get('time', '?')}")
    else:
        add("warn", "Schedule", "no daily run scheduled", 'say "schedule my daily job search"')

    # profile completeness
    about = text("profile/about-me.md") or ""
    blanks = len(re.findall(r"^- [^:\n]+:\s*$", about, re.M)) + about.lower().count("ask me")
    add("ok" if blanks <= 3 else "warn", "Profile", f"about-me.md: {blanks} application answer(s) still blank",
        "" if blanks <= 3 else 'say "continue setup" or fill them in profile/about-me.md; forms with those questions wait for you')
    if not re.search(r"^- Portfolio[^:]*:\s*\S", about, re.M | re.I):
        add("info", "Profile", "no portfolio or website on file (matters most for design, engineering and writing roles)")
    crit = text("profile/criteria.md") or ""
    lanes = [l for l in crit.splitlines() if re.match(r"^\|\s*[A-Z]\s*\|\s*[^|\s]", l)]
    add("ok" if lanes else "warn", "Criteria", f"{len(lanes)} role lane(s) defined", "" if lanes else 'say "update my job criteria"')
    _, companies = read_csv(ROOT / "profile" / "target-companies.csv")
    add("ok" if len(companies) >= 10 else "warn", "Criteria", f"{len(companies)} target companies",
        "" if len(companies) >= 10 else 'say "suggest more target companies"')

    corpus = text("resume/career-corpus.md") or ""
    gaps = corpus.count("❓")
    roles = len([l for l in re.findall(r"^### .*$", corpus, re.M) if "YYYY" not in l and "Company | Title" not in l
                 and re.search(r"\b(19|20)\d{2}\b", l)
                 and not re.match(r"^###\s+(education|projects?|certifications?|awards|volunteer|publications|skills)\b", l, re.I)])
    add("ok" if roles and gaps <= 10 else "warn", "Resume", f"career corpus: {roles} role(s), {gaps} open gap(s)",
        "" if roles and gaps <= 10 else 'say "next role" for a 15-minute session')
    nums = len(re.findall(r"^\|\s*[A-Z]{1,3}\d+\s*\|", text("resume/approved-numbers.md") or "", re.M))
    add("ok" if nums >= 5 else "warn", "Resume", f"{nums} approved number(s)", "" if nums >= 5 else 'say "work on my master resume"')
    if not list((ROOT / "resume").glob("*Master_Resume*.docx")):
        add("warn", "Resume", "no master resume built yet", 'say "work on my master resume"')
    add("ok" if (ROOT / "data" / "linkedin-matches.csv").exists() else "info", "LinkedIn",
        "connections matched to target companies" if (ROOT / "data" / "linkedin-matches.csv").exists() else "LinkedIn connections not matched yet",
        "" if (ROOT / "data" / "linkedin-matches.csv").exists() else "request Connections.csv from LinkedIn, drop it in inbox, say \"process my inbox\"")
    try:                                   # 1.6.1: LinkedIn's export drops companies and titles on Dec 20, 2026
        import match_connections
        code, line = match_connections.status()
        add("warn" if code else "info", "LinkedIn", line.replace("LinkedIn: ", ""),
            'drop Connections.csv in inbox, say "process my inbox"' if code else "")
    except Exception:
        pass
    try:                                   # 1.7.1: safety (tools/safety.py)
        import safety
        c = safety.check()
        f = c["fingerprints"]
        problems = [x for x in (
            "tools differ from the release" if (f.get("changed") or f.get("missing")) else "",
            "a tool other than notify.py can reach the internet" if [n for n in c["network_files"] if n != "notify.py"] else "",
            "a Telegram token sits outside settings" if c["stray_secrets"] else "") if x]
        if problems:
            add("fail", "Safety", "; ".join(problems), 'say "check my safety"')
        elif c["gmail_send_blocked"] is not True and not c["local_only"]:
            add("warn", "Safety", "tools match the release; Gmail's send tool isn't confirmed Blocked",
                'say "check my safety" (two clicks in Customize, Connectors)')
        else:
            add("ok", "Safety", "tools match the release; only Telegram can be reached; Gmail can't send"
                + ("; a background job is installed" if c["background_job"] else ""))
    except Exception:
        pass
    try:                                   # 1.7: the network map (tools/paths.py)
        import paths
        if not paths.NETWORK.exists():
            add("warn", "Network", "no network map yet: the daily run can't put asks before applications",
                'say "build my network map"')
        else:
            meta = json.loads(paths.NETMETA.read_text()) if paths.NETMETA.exists() else {}
            age = paths.days_ago(meta.get("built", ""), today()) if meta else None
            c = paths.coverage(1)
            if not meta.get("people"):
                add("info", "Network", "no one in the map yet", 'drop your LinkedIn export in inbox, or say "who do I know at <company>?"')
            else:
                add("warn" if age is not None and age > 14 else "ok", "Network",
                    f"{meta.get('people', '?')} people; a way in at {c['with_path']} of {c['companies']} tier-1 companies "
                    f"({c['warm']} warm)" + (f"; built {age} days ago" if age is not None and age > 7 else ""),
                    'say "build my network map"' if age is not None and age > 14 else "")
    except Exception:
        pass
    voice = text("profile/voice.md") or ""
    add("ok" if re.search(r"^## In one line\s*\n+[^#\s]", voice, re.M) else "warn", "Voice",
        "writing voice on file" if re.search(r"^## In one line\s*\n+[^#\s]", voice, re.M) else "writing voice not set up",
        "" if re.search(r"^## In one line\s*\n+[^#\s]", voice, re.M) else 'say "update my writing voice"')

    # notifications
    n = cfg.get("notifications", {})
    chans = [c for c, on in (("email draft", n.get("email_digest")), ("Telegram", n.get("telegram")), ("phone", n.get("push"))) if on]
    add("ok" if chans else "warn", "Notifications", "digest by " + (", ".join(chans) if chans else "no channel"), "" if chans else 'say "change my notifications"')
    if n.get("telegram") and not (ROOT / "settings" / "telegram.json").exists():
        add("fail", "Notifications", "Telegram is on but not connected", "double-click tools/setup-telegram.command")
    queued = list((ROOT / "outbox" / "telegram").glob("*.txt")) if (ROOT / "outbox" / "telegram").exists() else []
    if queued:
        add("warn", "Notifications", f"{len(queued)} Telegram message(s) waiting in the outbox", "python3 tools/notify.py flush")

    # activity
    last = cfg.get("last_run", "")
    try:
        _, logged = read_csv(ROOT / "data" / "run-log.csv")
    except Exception:
        logged = []
    if not last and logged:
        last = max((r.get("date") or "")[:19] for r in logged)    # last_run is set at the end of a run; the log is the fallback
    rest = (cfg.get("pace") or {}).get("rest_days") or []
    if rest:
        add("info", "Runs", f"rest days: {', '.join(rest)} (sync and replies only, no new search)")
    try:
        from run_plan import plan as run_plan
        rp = run_plan(cfg, logged)
        cp_days = [d for d in ((cfg.get("profiles") or {}).get(prof, {}).get("career_pages_days") or [])]
        if cp_days and not [d for d in cp_days if d in rp["run_days"]]:
            add("info", "Runs", f"career pages are set for {', '.join(cp_days)} but you run {', '.join(rp['run_days'])}: "
                "the first run of each week reads them instead")
    except Exception:
        pass
    if last:
        try:
            age = (dt.datetime.now() - dt.datetime.fromisoformat(last[:19].replace("T", " "))).days
        except ValueError:
            age = 99
        add("ok" if age <= 3 else "warn", "Runs", f"last run {age} day(s) ago", "" if age <= 3 else 'say "run my job search now"')
    else:
        add("info", "Runs", "no run yet", 'say "run my job search now"')
    try:
        from review import is_due
        _, runs = read_csv(ROOT / "data" / "run-log.csv")
        due, why = is_due(cfg, runs)
        if due:
            add("warn", "Review", why, 'say "review my first week" (about 10 minutes)')
    except Exception:
        pass  # the review check is a convenience; never let it break the health check
    try:
        from insights import is_due as insights_due
        _, trows = read_csv(ROOT / "data" / "tracker.csv")
        due, why = insights_due(cfg, trows)
        if due:
            add("info", "Review", why, 'say "what\'s working in my search?"')
    except Exception:
        pass

    # 1.5: the situation, the Coach, autopilot's submit log, the interview-ready checklist
    sit = cfg.get("situation") or {}
    cl = sit.get("clearance") or {}
    if cl.get("level"):
        try:
            as_of = dt.date.fromisoformat((cl.get("as_of") or "")[:10])
            if (dt.date.today() - as_of).days > 365:
                add("warn", "Situation", f"clearance ({cl.get('level')}, {cl.get('status') or 'status not set'}) last confirmed {as_of}: "
                    "more than a year ago", 'say "update my situation" with its current status')
        except ValueError:
            add("info", "Situation", f"clearance {cl.get('level')} has no as-of date", 'say "update my situation"')
        av = sit.get("availability") or {}
        end = (av.get("window_end") or "")[:10]
        if end and end < dt.date.today().isoformat() and (cl.get("status") or "").lower() == "active":
            add("warn", "Situation", "your transition window has ended: a clearance can go inactive after separation",
                'say "update my situation"')
    q = sit.get("quiet_search") or {}
    if q.get("enabled") and not (q.get("current_employer") or "").strip():
        add("warn", "Situation", "quiet search is on but no current employer is set", 'say "update my situation"')
    try:
        from coach import is_due as coach_due
        due, why = coach_due(cfg)
        if due:
            add("info", "Coach", why, 'say "coach me"')
    except Exception:
        pass
    try:
        from tracker import open_intents
        oi = open_intents()
        if oi:
            add("warn", "Autopilot", f"{len(oi)} submit(s) started but not confirmed: {', '.join(e['id'] for e in oi)}",
                "the next run settles them from the confirmation email; never submit them again blind")
    except Exception:
        pass
    try:
        _, trows2 = read_csv(ROOT / "data" / "tracker.csv")
        if not (cfg.get("setup") or {}).get("interview_ready") and any(r.get("status") in ("Screening", "Interviewing", "Final round") for r in trows2):
            add("info", "Interviews", "the interview-ready checklist hasn't been done yet", 'say "interview-ready checklist"')
    except Exception:
        pass
    try:
        from checks import never_unchecked
        loose = never_unchecked()
        if loose:
            add("warn", "Profile", f"{len(loose)} never-say line(s) no check can catch, e.g. \"{loose[0][0][:60]}\" ({loose[0][1]})",
                'put the exact words in quotes ("never say \"turnaround\""), or start the line with "Never claim"')
    except Exception:
        pass

    if "--json" in argv:
        print(json.dumps(results, indent=1)); return 0
    mark = {"ok": "OK  ", "info": "note", "warn": "FIX ", "fail": "FIX!"}
    for r in results:
        print(f"{mark[r['level']]}  {r['area']:<14}{r['message']}" + (f"\n{'':20}-> {r['fix']}" if r["fix"] and r["level"] in ("warn", "fail") else ""))
    bad = sum(r["level"] in ("warn", "fail") for r in results)
    print(f"\n{'All good.' if not bad else str(bad) + ' thing(s) to fix.'}")
    if bad:
        print("Stuck? \"When setup gets stuck\" in the setup guide and the plugin's README answers the common problems; "
              "\"send feedback\" reaches whoever shared the plugin with you.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
