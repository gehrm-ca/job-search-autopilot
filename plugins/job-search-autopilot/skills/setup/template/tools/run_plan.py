#!/usr/bin/env python3
"""Today's plan for the daily run: limits, rest day, career pages and the lookback, in one place.

  python3 tools/run_plan.py           the plan in plain lines
  python3 tools/run_plan.py --json    the same as JSON (the daily run reads this at the start)

Career pages: read on the run profile's career_pages_days. When none of the user's run days is one of those
days (a Mon/Wed/Fri schedule with career pages on Tuesday), the first run of each week reads them instead, so
the best source is never skipped. Tier 2 companies are read on the last career-page run of the week.

Lookback: from last_run in the config, else the last run in data/run-log.csv, else 14 days (the first run).
At most 14 days either way.
"""
from __future__ import annotations

import datetime as dt
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import RUNLOG, load_config, read_csv  # noqa: E402

DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
DEFAULT_PROFILES = {
    "light": {"packages_per_run": 2, "notes_per_run": 2, "linkedin_page_budget": 0, "career_pages_days": ["Tue"],
              "web_searches": 1, "fresh_eyes": "none", "interview_prep": "card"},
    "standard": {"packages_per_run": 4, "notes_per_run": 4, "linkedin_page_budget": 15, "career_pages_days": ["Tue", "Fri"],
                 "web_searches": 3, "fresh_eyes": "top", "interview_prep": "full"},
    "deep": {"packages_per_run": 8, "notes_per_run": 8, "linkedin_page_budget": 25, "career_pages_days": ["Mon", "Wed", "Fri"],
             "web_searches": 5, "fresh_eyes": "all", "interview_prep": "full+drills"},
}


def _date(s):
    try:
        return dt.datetime.fromisoformat((s or "").strip()[:19].replace("T", " ")) if s else None
    except ValueError:
        try:
            return dt.datetime.fromisoformat((s or "").strip()[:10])
        except ValueError:
            return None


def run_days(cfg, runs, today):
    """The weekdays the user runs on: the schedule when one is set, else what the run log shows, else weekdays."""
    sched = cfg.get("schedule") or {}
    if sched.get("enabled") and sched.get("days"):
        return [d for d in DAYS if d in sched["days"]], "your schedule"
    seen = sorted({_date(r.get("date")).weekday() for r in runs
                   if _date(r.get("date")) and (today - _date(r.get("date")).date()).days <= 28})
    if len(seen) >= 2:
        return [DAYS[i] for i in seen], "your last four weeks of runs"
    return DAYS[:5], "weekdays (no schedule yet)"


def plan(cfg=None, runs=None, today=None, stats=None):
    cfg = load_config() if cfg is None else cfg
    if runs is None:
        _, runs = read_csv(RUNLOG)
    today = today or dt.date.today()
    wd = DAYS[today.weekday()]
    name = cfg.get("run_profile") or "standard"
    prof = dict(DEFAULT_PROFILES.get(name, DEFAULT_PROFILES["standard"]))
    prof.update((cfg.get("profiles") or {}).get(name, {}))
    first = not (cfg.get("setup") or {}).get("first_run")
    rest = wd in ((cfg.get("pace") or {}).get("rest_days") or [])

    # lookback
    log_dates = [d for d in (_date(r.get("date")) for r in runs) if d]
    last = _date(cfg.get("last_run")) or (max(log_dates) if log_dates else None)
    if first or not last:
        since, why_since = today - dt.timedelta(days=14), "first run: the last 14 days"
    else:
        since = max(last.date(), today - dt.timedelta(days=14))
        why_since = f"since the last run ({last.date().isoformat()})" + (", capped at 14 days" if since != last.date() else "")

    # career pages
    days, days_from = run_days(cfg, runs, today)
    cp_days = [d for d in prof.get("career_pages_days") or [] if d in DAYS]
    monday = today - dt.timedelta(days=today.weekday())
    done_this_week = any((r.get("career_pages") or "").lower() in ("yes", "tier1", "tier1+2")
                         and _date(r.get("date")) and _date(r.get("date")).date() >= monday
                         and _date(r.get("date")).date() < today for r in runs)
    matching = [d for d in cp_days if d in days]
    if first:
        cp, tiers, why_cp = True, [1, 2], "first run: tier 1 and 2 career pages"
    elif rest:
        cp, tiers, why_cp = False, [], "rest day: no new search"
    elif wd in cp_days:
        last_cp = matching[-1] if matching else wd
        tiers = [1, 2] if wd == last_cp else [1]
        cp, why_cp = True, f"{wd} is a career-page day for {name} runs"
    elif not matching and not done_this_week:
        cp, tiers = True, [1, 2]
        why_cp = (f"none of your run days ({', '.join(days)}, from {days_from}) is a career-page day "
                  f"({', '.join(cp_days) or 'none set'}), so the first run of the week reads them")
    else:
        cp, tiers = False, []
        nxt = next((d for d in DAYS[today.weekday() + 1:] if d in matching), None)
        why_cp = f"next career-page run: {nxt}" if nxt else ("already read this week" if done_this_week else "next week")

    lw_until = (cfg.get("pace") or {}).get("light_week_until") or ""
    light = bool(lw_until) and lw_until >= today.isoformat()
    lw_ended = bool(lw_until) and lw_until < today.isoformat()
    out = {"date": today.isoformat(), "weekday": wd, "profile": name, "first_run": first, "rest_day": rest,
           "light_week": light, "light_week_until": lw_until if light else "", "light_week_ended": lw_ended,
           "search": not rest, "lookback_since": since.isoformat(), "lookback_why": why_since,
           "packages": 0 if rest else (min(3, int(prof.get("packages_per_run", 4))) if first else int(prof.get("packages_per_run", 4))),
           "notes": 0 if rest else int(prof.get("notes_per_run", 4)),
           "linkedin_page_budget": 0 if (rest or light) else int(prof.get("linkedin_page_budget", 0)),
           "web_searches": 0 if rest else int(prof.get("web_searches", 1)),
           "fresh_eyes": prof.get("fresh_eyes", "top"), "interview_prep": prof.get("interview_prep", "full"),
           "career_pages": cp, "career_page_tiers": tiers, "career_pages_why": why_cp,
           "run_days": days, "run_days_from": days_from}
    # cold-application room this week (tracker.py stats)
    try:
        if stats is None:
            from tracker import load, stats as tstats
            stats = tstats(load())
        cap = int((cfg.get("volume") or {}).get("cold_apps_per_week") or 0)    # 0: no weekly cap
        if cap:
            if light:
                cap = cap // 2                                # a light week halves the cap, not the interview prep
            out["cold_room"] = max(0, cap - int(stats.get("cold_this_week", 0)) - int(stats.get("cold_ready", 0)))
    except Exception:
        pass
    # the access engine (1.7): asks to people you know come before applications; cold ones are capped per day
    acc = dict({"asks_per_day": 3, "cold_per_day": 2}, **(cfg.get("access") or {}))
    out["asks"] = 0 if rest else int(acc["asks_per_day"])          # a light week keeps the asks
    cold_day = int(acc["cold_per_day"])
    out["cold_today"] = 0 if rest else min(cold_day, out["cold_room"]) if "cold_room" in out else cold_day
    out["order"] = ["replies and interviews", f"up to {out['asks']} ask(s) to people you know",
                    "applications with a path, after the ask", f"up to {out['cold_today']} cold application(s), "
                    "only when nothing warmer is ready"]
    return out


def main(argv):
    p = plan()
    if "--json" in argv:
        print(json.dumps(p, indent=1))
        return 0
    if p["rest_day"]:
        print(f"{p['weekday']}: rest day. Sync, replies, interviews and offers only; no new search.")
    else:
        print(f"{p['weekday']} ({p['profile']} run{', first run' if p['first_run'] else ''}): up to {p['packages']} package(s), "
              f"{p['notes']} note(s), {p['linkedin_page_budget']} LinkedIn page(s), {p['web_searches']} web search(es)"
              + (f"; room for {p['cold_room']} more cold application(s) this week" if "cold_room" in p else ""))
        print(f"Career pages: {'yes, tier ' + ' and '.join(map(str, p['career_page_tiers'])) if p['career_pages'] else 'no'} "
              f"({p['career_pages_why']})")
    if not p["rest_day"]:
        print("Order: " + "; then ".join(p["order"]))
    if p["light_week"]:
        print(f"Light week until {p['light_week_until']}: half the cap, no new LinkedIn pages; interview prep as usual")
    if p["light_week_ended"]:
        print("The light week has ended: ask how it went, then 'python3 tools/review.py light-week end'")
    print(f"Lookback: {p['lookback_since']} ({p['lookback_why']})")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
