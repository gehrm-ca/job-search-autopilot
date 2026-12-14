#!/usr/bin/env python3
"""Numbers for the week-one review (and any later tune-up), from your own files (standard library only).

  python3 tools/review.py due                       prints a line and exits 0 when the week-one review is due
  python3 tools/review.py week [--since YYYY-MM-DD] [--json]
                                                    what the search did since a date (default: setup day,
                                                    or 7 days ago), plus plain hints on what to adjust
  python3 tools/review.py done                      records that the week-one review happened
  python3 tools/review.py pace [--json]             this week against your targets (applications, people you
                                                    reached, interviews), recent no's and skipped runs, and a
                                                    plain suggestion: keep going, ease off, or take a light week
  python3 tools/review.py light-week start|end|status
                                                    a light week: half the cold-application cap and no new
                                                    LinkedIn pages for seven days; interview prep, replies and
                                                    offers stay the same; it ends by itself
  python3 tools/review.py set-pace <N>              "N jobs a week": sets the cold-application cap, the weekly
                                                    target, the run size and the run days together
  python3 tools/review.py visibility [--appearances N] [--recruiter-messages N] [--json]
                                                    two numbers from LinkedIn, optional each week (search
                                                    appearances, recruiter messages), into data/visibility.csv;
                                                    with no numbers, the trend so far

Reads settings/config.json, data/tracker.csv, data/run-log.csv and feedback/edits.md. Changes nothing
except `review.week_one_done` (with `done`), `pace.light_week_until` (light-week) and the pace settings (set-pace). The hints are prompts for a conversation, not decisions.
"""
import datetime as dt
import json
import re
import statistics
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import is_application, responded as is_responded, ROOT, TRACKER, RUNLOG, load_config, save_config, read_csv, today  # noqa: E402

ACTIVE = ("Screening", "Interviewing", "Final round", "Offer", "Accepted")
APPLIED = ("Applied",) + ACTIVE + ("Rejected", "Ghosted", "Withdrawn", "Declined")
WAITING = ("Package ready", "Ready to submit")


def _date(s):
    try:
        return dt.date.fromisoformat((s or "")[:10])
    except ValueError:
        return None


def setup_day(cfg, runs):
    d = _date((cfg.get("review") or {}).get("setup_completed_on", ""))
    if d:
        return d
    dates = sorted(x for x in (_date(r.get("date")) for r in runs) if x)
    return dates[0] if dates else None


def is_due(cfg, runs, on=None):
    on = on or dt.date.today()
    rv = cfg.get("review") or {}
    if rv.get("week_one_done"):
        return False, "week-one review already done"
    start = setup_day(cfg, runs)
    if not start:
        return False, "no setup date or run yet"
    days = (on - start).days
    if days < 7:
        return False, f"day {days} of 7"
    return True, f"week-one review due: day {days} since setup ({start.isoformat()})"


def edit_rows(text):
    rows = []
    for line in (text or "").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) >= 5 and _date(cells[0]):
            rows.append({"date": cells[0], "tags": [t.strip(" `") for t in re.split(r"[,;·]", cells[4]) if t.strip(" `")]})
    return rows


def reason_key(note):
    """The first clause of a skip note, shortened, so similar reasons group together."""
    note = re.sub(r"^\s*\[\d{4}-\d{2}-\d{2}\]\s*", "", note or "")
    first = re.split(r"[.;:(]", note, maxsplit=1)[0].strip().lower()
    return " ".join(first.split()[:5]) or "(no reason given)"


def summarize(since, cfg, rows, runs, edits):
    runs_in = [r for r in runs if (_date(r.get("date")) or dt.date.min) >= since]
    found = [r for r in rows if (_date(r.get("date_found")) or dt.date.min) >= since]
    applied = [r for r in rows if is_application(r) and (_date(r.get("applied_date")) or dt.date.min) >= since]
    responded = [r for r in applied if is_responded(r)]
    skipped = [r for r in found if r.get("status") == "Skipped"]
    shortlisted = [r for r in found if r.get("status") not in ("Found", "Skipped")]
    waiting = [r for r in rows if r.get("status") in WAITING]
    fits = lambda rs: [int(r["fit"]) for r in rs if str(r.get("fit", "")).isdigit()]
    ed = [e for e in edits if (_date(e["date"]) or dt.date.min) >= since]
    out = {
        "since": since.isoformat(),
        "days": (dt.date.today() - since).days,
        "mode": cfg.get("mode", ""),
        "run_profile": cfg.get("run_profile", ""),
        "runs": len(runs_in),
        "found": len(found),
        "shortlisted": len(shortlisted),
        "skipped": len(skipped),
        "packages_waiting": len(waiting),
        "oldest_waiting_days": max([(dt.date.today() - (_date(r.get("status_date")) or dt.date.today())).days for r in waiting] or [0]),
        "applied": len(applied),
        "applied_from_packages": sum(1 for r in applied if (r.get("package") or "").strip()),
        "applied_by_channel": dict(Counter((r.get("channel") or "unknown") for r in applied)),
        "responses": len(responded),
        "response_rate": round(100 * len(responded) / len(applied)) if applied else 0,
        "median_fit_shortlisted": statistics.median(fits(shortlisted)) if fits(shortlisted) else None,
        "median_fit_skipped": statistics.median(fits(skipped)) if fits(skipped) else None,
        "top_skip_reasons": Counter(reason_key(r.get("notes")) for r in skipped).most_common(5),
        "edits": len(ed),
        "edit_tags": dict(Counter(t for e in ed for t in e["tags"]).most_common(5)),
    }
    out["hints"] = hints(out, cfg)
    return out


def hints(s, cfg):
    h = []
    if s["runs"] == 0:
        h.append("No runs logged since setup: check the schedule (\"check my setup\") or say \"run my job search now\".")
    if s["found"] and s["shortlisted"] / max(s["found"], 1) < 0.1:
        h.append("Fewer than 1 in 10 roles found made the shortlist: the sources or search terms may be too broad, or the bar too high. Look at the top skip reasons together.")
    if s["runs"] >= 3 and s["found"] < 5:
        h.append("Very few roles found: widen titles, locations or target companies, or add a source.")
    if s["packages_waiting"] >= 4 and s["applied"] <= 1:
        h.append("Packages are piling up unsent: a lighter run size or fewer run days may fit the time you have.")
    for reason, n in s["top_skip_reasons"][:2]:
        if n >= 3 and re.search(r"pay|salary|comp|location|remote|onsite|relocat|visa|sponsor|clearance|senior|junior|level", reason):
            h.append(f"\"{reason}\" ruled out {n} roles: confirm that line in your criteria still holds, or narrow the searches so these stop showing up.")
    if s["edits"] >= 3 and s["edit_tags"]:
        tag, n = next(iter(s["edit_tags"].items()))
        h.append(f"Most of your edits to drafts were \"{tag}\" ({n}): worth a style rule so drafts start closer to what you send.")
    if cfg.get("mode") == "copilot":
        if s.get("applied_from_packages", 0) >= 3 and s["edits"] <= 1:   # only packages the plugin built count
            h.append("You've sent several co-pilot packages with almost no edits: autopilot is an option if you want it (\"switch to autopilot\").")
        else:
            h.append("Stay in co-pilot until a few packages go out with little or no editing.")
    if s["responses"] == 0 and s["applied"] >= 5:
        h.append("Several applications and no responses yet: that is normal in week one; the lever is applications with a person attached (notes, referrals).")
    return h


def pace(cfg, rows, runs, contacts, today=None):
    """Inputs you control this week, against settings "pace". Never a judgment: a suggestion to keep going or ease off.
    More applications isn't more interviews: the per-application interview rate falls as volume climbs (Huntr, 2026)."""
    today = today or dt.date.today()
    p = cfg.get("pace", {})
    t_apps, t_people = int(p.get("weekly_target_applications", 8)), int(p.get("weekly_target_people", 5))
    streak = int(p.get("rejection_streak_light", 5))
    monday = today - dt.timedelta(days=today.weekday())
    week = lambda s: (_date(s) or dt.date.min) >= monday
    applied = [r for r in rows if week(r.get("applied_date"))]
    people = [c for c in contacts if week(c.get("last_contact"))]
    asks = [r for r in rows if week(r.get("referral_date"))]
    interviews = [r for r in rows if r.get("status") in ("Screening", "Interviewing", "Final round")
                  and week(r.get("next_step_due")) and (_date(r.get("next_step_due")) or dt.date.max) <= monday + dt.timedelta(days=6)]
    two_weeks = today - dt.timedelta(days=14)
    nos = [r for r in rows if r.get("status") in ("Rejected", "Ghosted") and (_date(r.get("status_date")) or dt.date.min) >= two_weeks]
    sch = cfg.get("schedule", {})
    run_dates = sorted(d for d in (_date(r.get("date")) for r in runs) if d)
    start = _date(cfg.get("review", {}).get("setup_completed_on")) or (run_dates[0] if run_dates else today)
    days = [today - dt.timedelta(days=i) for i in range(1, 8)]  # the last seven days, not counting today
    expected = sum(1 for d in days if d >= start and d.strftime("%a") in sch.get("days", [])) if sch.get("enabled") else 0
    ran = len({r.get("date", "")[:10] for r in runs if (_date(r.get("date")) or dt.date.min) in days})
    skipped = max(0, expected - ran)
    out = {"week_of": monday.isoformat(), "applications": len(applied), "target_applications": t_apps,
           "people": len(people) + len(asks), "target_people": t_people, "interviews": len(interviews),
           "nos_14d": len(nos), "skipped_runs_7d": skipped, "suggestion": ""}
    lw = _date(p.get("light_week_until"))
    if lw and lw >= today:
        out["light_week_until"] = lw.isoformat()
        out["suggestion"] = f"Light week until {lw.isoformat()}: half the applications, the same care for interviews and replies."
        return out
    if len(nos) >= streak:
        out["suggestion"] = (f"{len(nos)} no's or silences in two weeks. That's common in this market: many searches run for months. "
                             "A light week can help: half the applications for seven days, with interview prep and replies as "
                             "they are (say 'take a light week').")
    elif len(applied) > 1.5 * t_apps:
        out["suggestion"] = (f"{len(applied)} applications this week, well past your target of {t_apps}. Past a point, more "
                             "applications bring fewer interviews each; spend the extra time on notes to people instead.")
    elif len(applied) >= t_apps and out["people"] >= t_people:
        out["suggestion"] = "This week's targets are met. Anything more is a bonus; it's fine to stop here."
    elif skipped >= 3:
        out["suggestion"] = f"{skipped} scheduled runs didn't happen in the last week: fewer run days or a light week may fit the time you have."
    elif out["people"] < t_people and len(applied) >= t_apps:
        out["suggestion"] = (f"Applications are on track; people reached {out['people']} of {t_people}. A referral ask or a note "
                             "to a former colleague is the best next step.")
    else:
        out["suggestion"] = "On your way. The daily digest has the next steps."
    return out


def light_week(cfg, action, today=None):
    """start: until today + 7 days. end: clear it. status: the date or ''. Returns (cfg, message)."""
    today = today or dt.date.today()
    p = cfg.setdefault("pace", {})
    if action == "start":
        p["light_week_until"] = (today + dt.timedelta(days=7)).isoformat()
        return cfg, (f"Light week until {p['light_week_until']}: half the cold-application cap, no new LinkedIn pages; "
                     "interview prep, replies and offers as usual. It ends by itself.")
    if action == "end":
        p["light_week_until"] = ""
        return cfg, "Light week ended: back to your usual pace."
    lw = _date(p.get("light_week_until"))
    if lw and lw < today:
        return cfg, f"The light week ended on {lw.isoformat()}: ask how it went, then 'review.py light-week end'."
    return cfg, (f"Light week until {lw.isoformat()}" if lw else "No light week.")


RUN_DAYS = {2: ["Mon", "Thu"], 3: ["Mon", "Wed", "Fri"], 5: ["Mon", "Tue", "Wed", "Thu", "Fri"]}


def set_pace(cfg, n: int):
    """'N jobs a week': one phrase sets the cap, the weekly target, the run size and the run days. Returns (cfg, changes)."""
    if n < 1 or n > 40:
        raise SystemExit("a weekly pace between 1 and 40 applications")
    prof = "light" if n <= 5 else "standard" if n <= 12 else "deep"
    days = RUN_DAYS[2] if n <= 2 else RUN_DAYS[3] if n <= 8 else RUN_DAYS[5]
    changes = []

    def put(path, value):
        cur = cfg
        for k in path[:-1]:
            cur = cur.setdefault(k, {})
        if cur.get(path[-1]) != value:
            changes.append(f"{'.'.join(path)}: {cur.get(path[-1])!r} -> {value!r}")
            cur[path[-1]] = value
    put(["volume", "cold_apps_per_week"], n)
    put(["pace", "weekly_target_applications"], n)
    put(["run_profile"], prof)
    put(["schedule", "days"], days)
    return cfg, changes


def load_all():
    cfg = load_config()
    _, rows = read_csv(TRACKER)
    _, runs = read_csv(RUNLOG)
    ef = ROOT / "feedback" / "edits.md"
    edits = edit_rows(ef.read_text(encoding="utf-8", errors="ignore")) if ef.exists() else []
    return cfg, rows, runs, edits


def print_week(s):
    print(f"Since {s['since']} ({s['days']} days) · {s['mode'] or 'mode not set'} · {s['run_profile'] or 'profile not set'} runs")
    print(f"  runs {s['runs']} · found {s['found']} · shortlisted {s['shortlisted']} · skipped {s['skipped']}")
    print(f"  applied {s['applied']} {s['applied_by_channel'] or ''} · responses {s['responses']} ({s['response_rate']}%)")
    print(f"  packages waiting {s['packages_waiting']} (oldest {s['oldest_waiting_days']} days)")
    if s["median_fit_shortlisted"] is not None or s["median_fit_skipped"] is not None:
        print(f"  median fit: shortlisted {s['median_fit_shortlisted']} · skipped {s['median_fit_skipped']}")
    if s["top_skip_reasons"]:
        print("  top skip reasons: " + "; ".join(f"{r} ({n})" for r, n in s["top_skip_reasons"]))
    print(f"  edits to drafts {s['edits']} {s['edit_tags'] or ''}")
    if s["hints"]:
        print("Hints:")
        for x in s["hints"]:
            print(f"  - {x}")


VISIBILITY = ROOT / "data" / "visibility.csv"


def visibility(weeks: int = 8) -> dict:
    """FOUND-7: the last few weekly LinkedIn numbers and whether they're rising (needs three weeks)."""
    _, rows = read_csv(VISIBILITY)
    rows = rows[-weeks:]

    def trend(key):
        vals = [int(r[key]) for r in rows if (r.get(key) or "").isdigit()]
        if len(vals) < 3:
            return {"values": vals, "trend": "not enough yet"}
        first, last = statistics.mean(vals[:len(vals) // 2]), statistics.mean(vals[len(vals) // 2:])
        word = "rising" if last > first * 1.15 else "falling" if last < first * 0.85 else "flat"
        return {"values": vals, "trend": word}
    return {"weeks": [r["week_of"] for r in rows], "appearances": trend("appearances"),
            "recruiter_messages": trend("recruiter_messages")}


def record_visibility(appearances, messages):
    fields = ["week_of", "appearances", "recruiter_messages"]
    _, rows = read_csv(VISIBILITY)
    d = dt.date.fromisoformat(today())
    week = (d - dt.timedelta(days=d.weekday())).isoformat()
    rows = [r for r in rows if r.get("week_of") != week]
    rows.append({"week_of": week, "appearances": "" if appearances is None else str(appearances),
                 "recruiter_messages": "" if messages is None else str(messages)})
    VISIBILITY.parent.mkdir(parents=True, exist_ok=True)
    with VISIBILITY.open("w", newline="", encoding="utf-8") as f:
        import csv
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(sorted(rows, key=lambda r: r["week_of"]))
    return week


def main(argv):
    if len(argv) > 1 and argv[1] == "visibility":
        def num(flag):
            if flag in argv:
                try:
                    return int(argv[argv.index(flag) + 1])
                except (IndexError, ValueError):
                    raise SystemExit(f"{flag} needs a whole number")
            return None
        a, m = num("--appearances"), num("--recruiter-messages")
        if a is not None or m is not None:
            print(f"Saved for the week of {record_visibility(a, m)}.")
        v = visibility()
        if "--json" in argv:
            print(json.dumps(v, indent=1)); return 0
        if not v["weeks"]:
            print("No LinkedIn numbers yet. Each Friday, optionally: search appearances and recruiter messages "
                  "(LinkedIn: your profile, then Analytics)."); return 0
        print(f"Search appearances: {', '.join(map(str, v['appearances']['values'])) or '-'} ({v['appearances']['trend']}); "
              f"recruiter messages: {', '.join(map(str, v['recruiter_messages']['values'])) or '-'} "
              f"({v['recruiter_messages']['trend']})")
        return 0
    if len(argv) < 2 or argv[1] not in ("due", "week", "done", "pace", "light-week", "set-pace"):
        print(__doc__)
        return 2
    cfg, rows, runs, edits = load_all()
    if argv[1] == "due":
        due, why = is_due(cfg, runs)
        print(why)
        return 0 if due else 1
    if argv[1] == "pace":
        _, contacts = read_csv(ROOT / "data" / "contacts.csv")
        s = pace(cfg, rows, runs, contacts)
        if "--json" in argv:
            print(json.dumps(s, indent=1))
        else:
            print(f"Week of {s['week_of']}: applications {s['applications']} of {s['target_applications']} · people reached "
                  f"{s['people']} of {s['target_people']} · interviews {s['interviews']} · no's in 2 weeks {s['nos_14d']}"
                  + (f" · skipped runs {s['skipped_runs_7d']}" if s["skipped_runs_7d"] else ""))
            print(s["suggestion"])
        return 0
    if argv[1] == "light-week":
        action = argv[2] if len(argv) > 2 else "status"
        if action not in ("start", "end", "status"):
            print("light-week start | end | status"); return 2
        cfg, msg = light_week(cfg, action)
        if action != "status":
            save_config(cfg)
        print(msg)
        return 0
    if argv[1] == "set-pace":
        try:
            n = int(argv[2])
        except (IndexError, ValueError):
            print("set-pace <N>: applications a week"); return 2
        cfg, changes = set_pace(cfg, n)
        save_config(cfg)
        print(f"{n} applications a week:" if changes else f"already set for {n} a week")
        for c in changes:
            print("  " + c)
        if changes and cfg.get("schedule", {}).get("scheduled_task"):
            print("  the scheduled task's days need the same change: update it to run on " + ", ".join(cfg["schedule"]["days"]))
        return 0
    if argv[1] == "done":
        cfg.setdefault("review", {})
        cfg["review"]["week_one_done"] = True
        cfg["review"]["last_review"] = today()
        save_config(cfg)
        print("recorded: week-one review done")
        return 0
    since = None
    if "--since" in argv:
        since = _date(argv[argv.index("--since") + 1])
        if not since:
            print("--since needs a date like 2026-12-01")
            return 2
    since = since or setup_day(cfg, runs) or (dt.date.today() - dt.timedelta(days=7))
    s = summarize(since, cfg, rows, runs, edits)
    if "--json" in argv:
        print(json.dumps(s, indent=1, default=str))
    else:
        print_week(s)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
