#!/usr/bin/env python3
"""The Coach: where the search leaks most, what moves that stage, and one experiment at a time.

  python3 tools/coach.py funnel [--json]          each stage for the last 30 and 90 days and all time
  python3 tools/coach.py bottleneck [--json]      the one stage furthest below its reference (or why there isn't one yet)
  python3 tools/coach.py note-data [--json]       everything the monthly coach's note needs, numbers included
  python3 tools/coach.py propose --stage S --lever L [--setting key=value]   record a proposed experiment
  python3 tools/coach.py start <id>               start it (applies its setting change, logged)
  python3 tools/coach.py check [--json]           running experiments: the result so far, with its sample size
  python3 tools/coach.py end <id> --decision keep|undo   end it; undo puts the setting back
  python3 tools/coach.py due | done               is this month's note due? / mark it written
  python3 tools/coach.py debriefs [--days 7] [--json]   interviews in the last week with no debrief logged (1.6.0)
  python3 tools/coach.py quick-debrief "<Company>" --read 1-5 [--question "..."] [--setup "..."] [--date D] [--round R]
                                                  the 60-second debrief: logs it, ticks the schedule, and adds the
                                                  setup that would have helped to interviews/frameworks.md
  python3 tools/coach.py week [--json]            (1.9.0) for Friday's digest: bad luck or a problem? (the chance of
                                                  this many applications with no reply), the day of the search
                                                  against the typical timeline, and reply rates by channel against
                                                  published ones

Every number in a coach's note comes from here, never from the model. Rates use only rows old enough to have
moved (coach.mature_days), one definition of an application and a response (common.py), and inbound rows apart.

References: each stage is compared with a reference. Published ranges live in coach_benchmarks.json, each with
its source and date; a stage with no published range is compared with a target the user can change in the
config (coach.targets), and the output says which kind it is. The Coach never compares one user with another.
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (ROOT, TRACKER, is_application, load_config, read_csv, responded,  # noqa: E402
                    save_config, write_csv)

EXPERIMENTS = ROOT / "data" / "experiments.csv"
EXP_FIELDS = ["id", "stage", "lever", "change", "setting", "old_value", "new_value", "status", "proposed", "start",
              "check_on", "metric", "baseline", "baseline_n", "result", "result_n", "decision", "ended"]
BENCH = Path(__file__).resolve().parent / "coach_benchmarks.json"
LOG = ROOT / "interviews" / "interview-log.md"
FRAMEWORKS = ROOT / "interviews" / "frameworks.md"

STAGES = ["finding", "applying", "hearing_back", "screens", "interviews", "offer"]
NAMES = {"finding": "Finding", "applying": "Applying", "hearing_back": "Hearing back", "screens": "Screens",
         "interviews": "Interviews", "offer": "Offer"}
MEASURES = {"finding": "good fits found per week, against your weekly target",
            "applying": "shortlisted roles sent (or set aside on purpose) within 7 days",
            "hearing_back": "applications that got a reply from a person",
            "screens": "first conversations that moved on to an interview",
            "interviews": "interview processes that reached an offer",
            "offer": "offers at or above your target"}
DEFAULT_TARGETS = {"apply_within_7_days": 0.7, "screen_to_interview": 0.5}
DEFAULT_MATURE = {"hearing_back": 14, "screens": 21, "interviews": 45}

# What moves each stage. "setting" = what the system can change (with the user's yes); "prepare" = what it can
# draft or drill; "you" = what only the person can do. coach/references/levers.md in the coach skill says more.
LEVERS = {
    "finding": [
        {"id": "adjacent-titles", "label": "Search three adjacent titles", "setting": "", "prepare": "title ideas from the corpus", "you": "say which to add as a lane"},
        {"id": "more-sources", "label": "Turn on another source", "setting": "sources.hiring_cafe=true", "prepare": "", "you": ""},
        {"id": "career-pages", "label": "Read target companies' career pages more often", "setting": "run_profile=standard", "prepare": "", "you": "add 5 companies to the target list"},
        {"id": "loosen-knockout", "label": "Loosen one knockout", "setting": "", "prepare": "the knockout that skipped the most good fits", "you": "decide whether it still holds"},
    ],
    "applying": [
        {"id": "smaller-queue", "label": "Fewer packages a run, sent the same week", "setting": "profiles.standard.packages_per_run=3", "prepare": "", "you": "apply within 3 days of a package"},
        {"id": "autopilot", "label": "Let autopilot submit simple employer forms", "setting": "mode=autopilot", "prepare": "", "you": "say yes to the autopilot rules"},
        {"id": "apply-session", "label": "A 20-minute apply slot on run days", "setting": "", "prepare": "the Apply list first in the digest", "you": "block the time"},
    ],
    "hearing_back": [
        {"id": "more-asks", "label": "More asks, fewer cold applications", "setting": "access.cold_per_day=1", "prepare": "the day's asks, warm paths first", "you": "send the asks"},
        {"id": "referral-first", "label": "Referral first for tier 1 and 2", "setting": "referral_first.tiers=[1,2]", "prepare": "referral asks", "you": "send the asks"},
        {"id": "hiring-manager-note", "label": "A short note to the hiring manager with each application", "setting": "", "prepare": "the notes", "you": "send them"},
        {"id": "employer-site", "label": "Apply on the employer's own site, not a board", "setting": "", "prepare": "employer links", "you": ""},
        {"id": "top-need-first", "label": "Lead the resume with the posting's top need", "setting": "", "prepare": "a sharper top third", "you": ""},
        {"id": "apply-fast", "label": "Apply within three days of a posting going up", "setting": "scoring.max_posting_age_days=5", "prepare": "", "you": ""},
        {"id": "build-network", "label": "Build a network where you have none", "setting": "", "prepare": "alumni, former-professor and event notes", "you": "send two a week"},
        {"id": "widen-location", "label": "Add hybrid and onsite roles within a commute", "setting": "", "prepare": "the hybrid and onsite roles near you that the search leaves out", "you": "say where, and how far you'd travel", "when": "remote_only"},
        {"id": "apply-then-note", "label": "A note to the recruiter or hiring manager the day you apply, and one follow-up 3 days later", "setting": "followups.note_on_apply=true", "prepare": "the note with each application, and the follow-up on day 3", "you": "send them"},
    ],
    "screens": [
        {"id": "pitch", "label": "A 60-second pitch that names the role's top need", "setting": "", "prepare": "a recruiter-screen drill", "you": "practice it out loud"},
        {"id": "pay-first", "label": "Ask for the pay range first", "setting": "", "prepare": "the words to use", "you": ""},
        {"id": "reply-fast", "label": "Reply to every recruiter within a day", "setting": "", "prepare": "drafted replies", "you": "send them"},
    ],
    "interviews": [
        {"id": "weakest-dimension", "label": "Drills on your weakest rubric score", "setting": "", "prepare": "drills aimed at it", "you": "two drill sessions a week"},
        {"id": "story-bank", "label": "Stories mapped to each role", "setting": "", "prepare": "a story map in each guide", "you": ""},
        {"id": "debrief", "label": "A debrief after every call (the 60-second one counts)", "setting": "", "prepare": "the three questions in the next digest", "you": "answer them, or say 'debrief <company>'"},
        {"id": "setup-first", "label": "Set it up first: the grid, the ladder or the How line before the answer", "setting": "", "prepare": "the round's setups in each guide, scored in drills", "you": "lay them down in the first two minutes"},
    ],
    "offer": [
        {"id": "nine-items", "label": "Get all nine items in writing before deciding", "setting": "", "prepare": "the ask", "you": "send it"},
        {"id": "one-counter", "label": "One counter, with evidence", "setting": "", "prepare": "the counter and its evidence", "you": "make the call"},
        {"id": "timing", "label": "Ask for time; speed up the other processes", "setting": "", "prepare": "speed-up notes", "you": "send them"},
    ],
}


def _date(s):
    try:
        return dt.date.fromisoformat((s or "").strip()[:10])
    except ValueError:
        return None


def settings(cfg=None) -> dict:
    cfg = load_config() if cfg is None else cfg
    c = cfg.get("coach") or {}
    mature = dict(DEFAULT_MATURE)
    mature.update({k: int(v) for k, v in (c.get("mature_days") or {}).items()})
    targets = dict(DEFAULT_TARGETS)
    targets.update({k: float(v) for k, v in (c.get("targets") or {}).items()})
    return {"enabled": c.get("enabled", True), "mature": mature, "targets": targets,
            "min_sample": int(c.get("min_sample", 8)), "experiment_weeks": int(c.get("experiment_weeks", 3)),
            "weekly_target": int((cfg.get("pace") or {}).get("weekly_target_applications") or 8)}


def all_benchmarks() -> dict:
    try:
        return json.loads(BENCH.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def benchmarks() -> dict:
    return all_benchmarks().get("stages", {})


# ---------------------------------------------------------------- how far a row got
WORDS = {"screens": ("screen", "recruiter call", "phone call", "intro call"),
         "interviews": ("interview", "hiring manager", "panel", "onsite", "on-site", "loop", "case", "round"),
         "final": ("final",)}


def _history(r) -> str:
    return " ".join([(r.get("interviews") or ""), (r.get("notes") or "")]).lower()


def reached(r, stage: str) -> bool:
    s = r.get("status") or ""
    h = _history(r)
    if stage == "screens":
        return responded(r)
    if stage == "interviews":
        return s in ("Interviewing", "Final round", "Offer", "Accepted") or (
            s in ("Rejected", "Withdrawn", "Declined", "Ghosted", "Closed") and any(w in h for w in WORDS["interviews"]))
    if stage == "offer":
        return s in ("Offer", "Accepted") or (s == "Declined" and "offer" in h)
    return False


def _rate(k, n):
    return round(k / n, 3) if n else None


# ---------------------------------------------------------------- the funnel
def funnel(rows, cfg=None, today=None, days=None) -> dict:
    """Counts and rates per stage for rows found (or applied) in the last `days` days (None = all time)."""
    st = settings(cfg)
    today = today or dt.date.today()
    since = today - dt.timedelta(days=days) if days else dt.date.min

    def in_window(r, field="date_found"):
        d = _date(r.get(field)) or _date(r.get("date_found"))
        return d is not None and d >= since

    found = [r for r in rows if in_window(r)]
    shortlisted = [r for r in found if (r.get("status") or "Found") not in ("Found", "Skipped")]
    weeks = max(1.0, (days or max(7, (today - min([_date(r.get("date_found")) for r in found if _date(r.get("date_found"))] or [today])).days)) / 7)
    out = {"days": days, "since": None if not days else since.isoformat(), "stages": {}}

    # finding: good fits per week vs the weekly target
    per_week = round(len(shortlisted) / weeks, 1)
    out["stages"]["finding"] = {"n": len(found), "k": len(shortlisted), "per_week": per_week,
                                "rate": round(per_week / st["weekly_target"], 3) if st["weekly_target"] else None,
                                "what": "shortlisted per week / weekly target"}
    # applying: shortlisted at least 7 days ago that were applied (or skipped on purpose)
    older = [r for r in shortlisted if (_date(r.get("date_found")) or today) <= today - dt.timedelta(days=7)]
    moved = [r for r in older if r.get("applied_date") or r.get("status") in ("Skipped", "Withdrawn", "Closed")]
    out["stages"]["applying"] = {"n": len(older), "k": len(moved), "rate": _rate(len(moved), len(older)),
                                 "waiting": sum(1 for r in shortlisted if r.get("status") in ("Package ready", "Ready to submit"))}
    # the rest count from the application date, inbound apart
    apps = [r for r in rows if is_application(r) and in_window(r, "applied_date")]
    inbound = [r for r in rows if r.get("applied_date") and (r.get("channel") or "").lower() == "inbound" and in_window(r, "applied_date")]

    def mature(r, key):
        d = _date(r.get("applied_date"))
        return d is not None and (today - d).days >= st["mature"][key]

    hb_n = [r for r in apps if mature(r, "hearing_back")]
    hb_k = [r for r in hb_n if responded(r)]
    out["stages"]["hearing_back"] = {"n": len(hb_n), "k": len(hb_k), "rate": _rate(len(hb_k), len(hb_n))}
    sc_n = [r for r in apps + inbound if reached(r, "screens") and mature(r, "screens")]
    sc_k = [r for r in sc_n if reached(r, "interviews")]
    out["stages"]["screens"] = {"n": len(sc_n), "k": len(sc_k), "rate": _rate(len(sc_k), len(sc_n))}
    iv_n = [r for r in apps + inbound if reached(r, "interviews") and mature(r, "interviews")]
    iv_k = [r for r in iv_n if reached(r, "offer")]
    out["stages"]["interviews"] = {"n": len(iv_n), "k": len(iv_k), "rate": _rate(len(iv_k), len(iv_n))}
    offers = offer_rows()
    at = [o for o in offers if o.get("tier") == "at or above your target"]
    out["stages"]["offer"] = {"n": len(offers), "k": len(at), "rate": _rate(len(at), len(offers))}
    out["inbound"] = {"n": len(inbound), "heard_back": sum(1 for r in inbound if responded(r))}
    return out


def offer_rows():
    try:
        from offer_compare import CSV, load as load_offers, settings as offer_settings, summary
        st = offer_settings()
        rows, _ = load_offers(CSV, st["discount"])
        return [o for o in summary(rows, st, dt.date.today()) if o["status"] not in ("estimate", "scenario")]
    except Exception:
        return []


# ---------------------------------------------------------------- references and the bottleneck
def reference(stage, st, bench):
    """(value, kind, label): what a stage's rate is compared with."""
    b = bench.get(stage)
    if b and b.get("typical") is not None:
        return float(b["typical"]), "published", f"{b['typical']:.0%} ({b.get('source', '?')}, {b.get('date', '?')})"
    if stage == "finding":
        return 1.0, "target", f"your weekly target of {st['weekly_target']} good fits"
    if stage == "applying":
        v = st["targets"]["apply_within_7_days"]
        return v, "target", f"{v:.0%} within a week (coach.targets.apply_within_7_days)"
    if stage == "screens":
        v = st["targets"]["screen_to_interview"]
        return v, "target", f"{v:.0%} (coach.targets.screen_to_interview; no published figure)"
    if stage == "offer":
        return 1.0, "target", "every offer at or above your target"
    return None, "", ""


def bottleneck(rows, cfg=None, today=None) -> dict:
    st = settings(cfg)
    bench = benchmarks()
    f = funnel(rows, cfg, today, days=90)
    table, short = [], []
    for s in STAGES:
        d = f["stages"][s]
        ref, kind, label = reference(s, st, bench)
        need = st["min_sample"] if s != "offer" else 1
        enough = d["n"] >= need and d["rate"] is not None
        ratio = round(d["rate"] / ref, 2) if enough and ref else None
        table.append({"stage": s, "name": NAMES[s], "measure": MEASURES[s], "n": d["n"], "k": d["k"], "rate": d["rate"],
                      "reference_value_raw": st["weekly_target"] if s == "finding" else ref,
                      "reference": ref, "reference_kind": kind, "reference_label": label, "ratio": ratio,
                      "enough": enough, "needed": max(0, need - d["n"])})
    candidates = [t for t in table if t["enough"] and t["ratio"] is not None and t["ratio"] < 0.8]
    if candidates:
        low = min(t["ratio"] for t in candidates)
        pick = next(t for t in table if t in candidates and t["ratio"] == low)   # ties go to the earlier stage
        return {"bottleneck": pick["stage"], "name": pick["name"], "why": _why(pick), "stages": table,
                "levers": levers_for(pick["stage"], rows, cfg, today), "window_days": 90}
    thin = [t for t in table if not t["enough"] and t["stage"] in ("finding", "applying", "hearing_back")]
    if thin:
        t = thin[0]
        what = {"finding": "roles found", "applying": "shortlisted roles a week old",
                "hearing_back": "applications old enough to judge (14 days)"}[t["stage"]]
        why = f"not enough yet to name a bottleneck (it needs {t['needed']} more {what})"
        return {"bottleneck": "", "name": "", "why": why, "stages": table, "levers": [], "window_days": 90}
    return {"bottleneck": "", "name": "", "why": "no stage is clearly below its reference: keep going as you are",
            "stages": table, "levers": [], "window_days": 90}


def _why(t) -> str:
    if t["stage"] == "finding":
        head = (f"Finding: {t['k']} good fits in the last 90 days (about {t['rate'] * t['reference_value_raw']:.1f} a week), "
                f"against {t['reference_label']}")
    else:
        head = f"{t['name']}: {t['rate']:.0%} of {t['n']} ({t['measure']}), against {t['reference_label']}"
    return head + ". This is a link in your own numbers, not proof of a cause."


def levers_for(stage, rows, cfg=None, today=None) -> list:
    """The stage's levers, leaving out any whose condition doesn't hold (widen-location: a remote-only search)."""
    out = []
    for l in LEVERS[stage]:
        if l.get("when") == "remote_only" and not channel_rates(rows, cfg, today)["remote_only"]:
            continue
        out.append(l)
    return out


# ---------------------------------------------------------------- 1.9.0: bad luck or a problem, timeline, channels
LUCK_MIN_AGE = 7        # days before an application counts as quiet
LUCK_FLOOR = 0.05       # the rate assumed until the user's own history is big enough: the low end of 5-10%
LUCK_OWN_N = 20         # mature applications needed before the user's own rate is used


def _applied(r):
    return _date(r.get("applied_date"))


def own_rate(rows, cfg=None, today=None):
    """(rate, k, n): the user's reply rate on applications old enough to judge, or None while it's thin."""
    st = settings(cfg)
    today = today or dt.date.today()
    mature = [r for r in rows if is_application(r) and _applied(r) and (today - _applied(r)).days >= st["mature"]["hearing_back"]]
    k = sum(1 for r in mature if responded(r))
    return (k / len(mature) if len(mature) >= LUCK_OWN_N and k else None), k, len(mature)


def _one_in(chance: float) -> str:
    if chance >= 0.5:
        return "more often than not"
    return f"about 1 time in {max(2, round(1 / chance))}"


def luck(rows, cfg=None, today=None) -> dict:
    """Is a quiet stretch bad luck or a reason to change something? The chance of this many applications in a row
    with no reply, at the user's own rate once there's enough history (else 5%). Huntr's guide: one quiet week
    can be bad luck; two mean change something (fit, resume or how you apply)."""
    st = settings(cfg)
    today = today or dt.date.today()
    apps = [r for r in rows if is_application(r) and _applied(r)]
    replied = [r for r in apps if responded(r)]
    last = max((_applied(r) for r in replied), default=None)
    quiet = sorted((r for r in apps if (last is None or _applied(r) > last) and not responded(r)
                    and (today - _applied(r)).days >= LUCK_MIN_AGE), key=_applied)
    n = len(quiet)
    p, k, m = own_rate(rows, cfg, today)
    basis = f"your own rate, {k} of {m}" if p else "5%, the low end of the 5 to 10% worth aiming for"
    p = p or LUCK_FLOOR
    weeks = (today - _applied(quiet[0])).days // 7 if quiet else 0
    chance = (1 - p) ** n
    plural = "s" if n != 1 else ""
    if n < 5 and weeks >= 2:
        verdict = "pace"
        line = (f"{n} application{plural} in {weeks} weeks with no reply: too few to judge. Sending more, up to your "
                f"weekly target of {st['weekly_target']}, is the first change.")
    elif n < 5:
        verdict = "early"
        line = f"{n} application{plural} since the last reply: too few to read anything into yet." if n else ""
    elif chance < 0.125:
        verdict = "change"
        line = (f"{n} applications over {weeks} quiet week{'s' if weeks != 1 else ''}: at {p:.0%} that happens only "
                f"{_one_in(chance)}. Time to change one thing: fit, resume or how you apply.")
    elif weeks >= 2 and n >= 10:
        verdict = "change"
        line = (f"{n} applications over {weeks} quiet weeks. The odds alone ({_one_in(chance)} at {p:.0%}) could still "
                "be luck, but after two quiet weeks it's worth changing one thing: fit, resume or how you apply.")
    else:
        verdict = "luck"
        line = (f"{n} applications since the last reply: at {p:.0%} that happens {_one_in(chance)}. "
                "Likely bad luck: keep going.")
    return {"verdict": verdict, "line": line, "quiet_applications": n, "quiet_weeks": weeks,
            "rate": round(p, 3), "rate_basis": basis, "chance": round(chance, 3), "since_reply": last.isoformat() if last else ""}


def search_start(rows, cfg=None):
    cfg = load_config() if cfg is None else cfg
    d = _date((cfg.get("coach") or {}).get("search_started"))
    if d:
        return d
    days = [x for r in rows for x in (_date(r.get("date_found")), _applied(r)) if x]
    return min(days) if days else None


def timeline(rows, cfg=None, today=None) -> dict:
    today = today or dt.date.today()
    t = all_benchmarks().get("timeline") or {}
    start = search_start(rows, cfg)
    if not start or not t:
        return {"day": None, "line": ""}
    day = (today - start).days + 1
    first_iv, first_offer = t.get("days_to_first_interview"), t.get("days_to_first_offer")
    src = f"Huntr's median, {t.get('period', t.get('date', '?'))}"
    if any(reached(r, "offer") for r in rows):
        line = f"Day {day} of your search, with an offer in hand."
    elif any(reached(r, "interviews") for r in rows):
        line = f"Day {day} of your search. Interviews have started; the typical first offer comes around day {first_offer} ({src})."
    else:
        line = (f"Day {day} of your search. Typically the first interview comes around day {first_iv} and the first "
                f"offer around day {first_offer} ({src}): plan for three to four months.")
    return {"day": day, "started": start.isoformat(), "line": line,
            "typical_first_interview": first_iv, "typical_first_offer": first_offer}


VIA_NAMES = {"employer": "employer site", "ats": "ATS page", "board": "job boards", "linkedin": "LinkedIn"}


def channel_rates(rows, cfg=None, today=None) -> dict:
    """Reply rates by where the user applied, where they found the role and the work model, beside Huntr's
    interview rates for the same groups. Only groups with enough old-enough applications are compared."""
    st = settings(cfg)
    today = today or dt.date.today()
    ref = all_benchmarks().get("rates") or {}
    apps = [r for r in rows if is_application(r) and _applied(r)]
    mature = [r for r in apps if (today - _applied(r)).days >= st["mature"]["hearing_back"]]

    def group(name, members, refd):
        k = sum(1 for r in members if responded(r))
        n = len(members)
        return {"group": name, "n": n, "k": k, "rate": _rate(k, n), "enough": n >= st["min_sample"],
                "typical": refd.get("value") if refd else None, "source": (refd or {}).get("source", "")}

    out = {"overall": group("all applications", mature, None), "groups": []}
    tgt = ref.get("target") or {}
    out["overall"].update({"target_low": tgt.get("low"), "target_high": tgt.get("high"), "source": tgt.get("source", "")})
    for via, d in (ref.get("by_via") or {}).items():
        out["groups"].append(group(VIA_NAMES.get(via, via), [r for r in mature if (r.get("applied_via") or "").lower() == via], d))
    for src, d in (ref.get("by_source") or {}).items():
        out["groups"].append(group(f"found on {src.title()}", [r for r in mature if src in (r.get("source") or "").lower()], d))
    wm = ref.get("by_work_model") or {}
    out["groups"].append(group("remote roles", [r for r in mature if (r.get("work_model") or "").lower() == "remote"], wm.get("remote")))
    out["groups"].append(group("hybrid and onsite roles", [r for r in mature if (r.get("work_model") or "").lower() in
                                                             ("hybrid", "onsite", "on-site")], wm.get("hybrid_or_onsite")))
    recent = [r for r in apps if (today - _applied(r)).days <= 90]
    remote = sum(1 for r in recent if (r.get("work_model") or "").lower() == "remote")
    out["remote_share"] = round(remote / len(recent), 2) if recent else None
    out["remote_only"] = bool(len(recent) >= st["min_sample"] and remote / len(recent) >= 0.8)
    lines = []
    o = out["overall"]
    if o["enough"] and o["target_low"] is not None:
        lines.append(f"Replies: {o['k']} of {o['n']} applications ({o['rate']:.0%}); worth aiming for "
                     f"{o['target_low']:.0%} to {o['target_high']:.0%} (Huntr's guide, Nov 2026).")
    parts = [f"{g['group']} {g['k']} of {g['n']} ({g['rate']:.0%}; typical {g['typical']:.1%})"
             for g in out["groups"] if g["enough"] and g["typical"] is not None]
    if parts:
        lines.append("By channel: " + ", ".join(parts) + ". Typical rates are interviews per application from Huntr's "
                     "users: reference points, not rules.")
    out["lines"] = lines
    return out


def week(rows, cfg=None, today=None) -> dict:
    return {"luck": luck(rows, cfg, today), "timeline": timeline(rows, cfg, today),
            "channels": channel_rates(rows, cfg, today)}


# ---------------------------------------------------------------- interview evidence
DIMS = ["Sub", "Str", "Rel", "Cred", "Diff"]
DIM_NAMES = {"Sub": "Substance", "Str": "Structure", "Rel": "Relevance", "Cred": "Credibility", "Diff": "Differentiation"}


def interview_evidence(path: Path = LOG, last: int = 3) -> dict:
    """The lowest rubric dimension across the last `last` interview debriefs (drills when there are none)."""
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return {}
    entries = re.split(r"^### ", text, flags=re.M)[1:]
    scored = []
    for e in entries:
        head = e.splitlines()[0]
        kind = "interview" if re.search(r"\binterview\s*$", head.strip(), re.I) else ("drill" if "drill" in head.lower() else "")
        lines = [l for l in e.splitlines() if l.startswith("|")]
        if len(lines) < 3:
            continue
        cols = [c.strip() for c in lines[0].strip("|").split("|")]
        idx = {d: cols.index(d) for d in DIMS if d in cols}
        if len(idx) < 5:
            continue
        vals = {d: [] for d in DIMS}
        for l in lines[2:]:
            cells = [c.strip() for c in l.strip("|").split("|")]
            for d, i in idx.items():
                if i < len(cells) and re.fullmatch(r"[1-5](?:\.\d)?", cells[i]):
                    vals[d].append(float(cells[i]))
        if any(vals.values()):
            scored.append((kind, head.strip(), {d: (sum(v) / len(v)) for d, v in vals.items() if v}))
    use = [s for s in scored if s[0] == "interview"][:last] or [s for s in scored if s[0] == "drill"][:last]
    if not use:
        return {}
    avg = {d: round(sum(s[2][d] for s in use if d in s[2]) / max(1, sum(1 for s in use if d in s[2])), 1) for d in DIMS}
    low = min(avg, key=lambda d: avg[d])
    return {"from": [s[1] for s in use], "kind": use[0][0], "averages": {DIM_NAMES[d]: v for d, v in avg.items()},
            "lowest": DIM_NAMES[low], "lowest_score": avg[low]}


# ---------------------------------------------------------------- debriefs (1.6.0)
GUIDE_RE = re.compile(r"^(\d{4}-\d{2}-\d{2})-(.+)\.md$")
ENTRY_RE = re.compile(r"^###\s+(\d{4}-\d{2}-\d{2})\s*·\s*([^·\n]+?)\s*·\s*([^·\n]*?)\s*·\s*([^·\n]+?)\s*$", re.M)


def _key(name: str) -> str:
    return re.sub(r"[^a-z0-9]", "", name.lower())


def logged_debriefs(path: Path = LOG) -> list:
    """(date, company key) for every interview debrief and quick debrief in the log (drills don't count)."""
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return []
    return [(m.group(1), _key(m.group(2))) for m in ENTRY_RE.finditer(text)
            if re.search(r"\binterview\b|\bquick debrief\b", m.group(4), re.I)]


def debriefs_due(today=None, days: int = 7, path: Path = LOG) -> list:
    """Interviews with a round guide dated in the last `days` days (before today) and no debrief logged since."""
    today = today or dt.date.today()
    root = ROOT / "interviews"
    if not root.exists():
        return []
    done = logged_debriefs(path)
    out = []
    for d in sorted(x for x in root.iterdir() if x.is_dir()):
        for g in sorted(d.glob("*.md")):
            m = GUIDE_RE.match(g.name)
            if not m:
                continue
            try:
                when = dt.date.fromisoformat(m.group(1))
            except ValueError:
                continue
            if not (today - dt.timedelta(days=days) <= when < today):
                continue
            if any(k == _key(d.name) and dd >= m.group(1) for dd, k in done):
                continue
            out.append({"company": d.name.replace("_", " "), "date": m.group(1), "round": m.group(2).replace("-", " "),
                        "guide": str(g.relative_to(ROOT)), "days_ago": (today - when).days})
    return out


def quick_debrief(company: str, read: int, question: str = "", setup: str = "", date: str = "", rnd: str = "",
                  today=None, path: Path = LOG, frameworks: Path = FRAMEWORKS) -> dict:
    """Log the 60-second debrief: how it went (1 to 5), the question that threw them, the setup that would have
    helped. Ticks the Schedule row and adds the setup to the user's frameworks file, to be sharpened into steps."""
    today = today or dt.date.today()
    if not 1 <= read <= 5:
        raise ValueError("--read is 1 to 5")
    if not date or not rnd:
        due = [x for x in debriefs_due(today, 14, path) if _key(x["company"]) == _key(company)]
        if due:
            date, rnd = date or due[-1]["date"], rnd or due[-1]["round"]
    date = date or (today - dt.timedelta(days=1)).isoformat()
    rnd = rnd or "interview"
    head = f"### {date} · {company} · {rnd} · quick debrief"
    body = [f"Your read: {read} of 5"]
    if question:
        body.append(f'The question that threw you: "{question.strip(chr(34))}"')
    if setup:
        body.append(f"The setup that would have helped: {setup}")
    entry = head + "\n" + " · ".join(body) + "\n"
    text = path.read_text(encoding="utf-8") if path.exists() else "# Interview log\n\n## Entries (newest first)\n"
    m = re.search(r"^## Entries.*$", text, re.M)
    if m:
        rest = text[m.end():].lstrip("\n")
        text = text[:m.end()] + "\n\n" + entry + ("\n" + rest if rest.strip() else "")
    else:
        text = text.rstrip("\n") + "\n\n## Entries (newest first)\n\n" + entry
    ticked = False
    lines = text.splitlines()
    for i, line in enumerate(lines):
        cells = [c.strip() for c in line.strip().strip("|").split("|")] if line.startswith("|") else []
        if len(cells) >= 6 and cells[0].startswith(date) and _key(cells[1]) == _key(company) and not cells[-1]:
            cells[-1] = f"quick {today.isoformat()}"
            lines[i] = "| " + " | ".join(cells) + " |"
            ticked = True
    text = "\n".join(lines) + "\n"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    added = False
    if setup and frameworks.exists():
        ft = frameworks.read_text(encoding="utf-8")
        stub = f"### From {company}, {rnd} ({date})\nWhen: the kind of question it fits (to fill in)\n{setup}\n"
        m = re.search(r"^## Yours.*$", ft, re.M)
        ft = (ft[:m.end()] + "\n\n" + stub + ft[m.end():]) if m else (ft.rstrip("\n") + "\n\n## Yours (newest first)\n\n" + stub)
        frameworks.write_text(ft, encoding="utf-8")
        added = True
    return {"entry": head, "schedule_ticked": ticked, "framework_added": added, "offer_full_debrief": read <= 2}


# ---------------------------------------------------------------- experiments
def load_experiments():
    _, rows = read_csv(EXPERIMENTS)
    return rows


def save_experiments(rows):
    write_csv(EXPERIMENTS, EXP_FIELDS, rows)


def _get(cfg, key):
    cur = cfg
    for part in key.split("."):
        if not isinstance(cur, dict) or part not in cur:
            return None
        cur = cur[part]
    return cur


def _set(cfg, key, value):
    cur = cfg
    parts = key.split(".")
    for part in parts[:-1]:
        cur = cur.setdefault(part, {})
    cur[parts[-1]] = value


def _parse(v: str):
    try:
        return json.loads(v)
    except ValueError:
        return v


def stage_metric(rows, stage, since: dt.date, cfg=None, today=None):
    """(rate, n) for one stage, counting only rows from `since` on (for an experiment's result)."""
    today = today or dt.date.today()
    f = funnel(rows, cfg, today, days=max(1, (today - since).days))
    d = f["stages"][stage]
    return d["rate"], d["n"]


def cmd_propose(args):
    a = _opts(args, {"--stage": "", "--lever": "", "--setting": ""})
    if a["--stage"] not in STAGES:
        raise SystemExit(f"--stage must be one of: {', '.join(STAGES)}")
    lever = next((l for l in LEVERS[a["--stage"]] if l["id"] == a["--lever"]), None)
    if not lever:
        raise SystemExit(f"--lever must be one of: {', '.join(l['id'] for l in LEVERS[a['--stage']])}")
    exps = load_experiments()
    if any(e["status"] in ("proposed", "running") for e in exps):
        raise SystemExit("one experiment at a time: end or drop the open one first (coach.py check)")
    setting = a["--setting"] or lever["setting"]
    cfg = load_config()
    _, _, rows = None, None, read_csv(TRACKER)[1]
    base, n = stage_metric(rows, a["--stage"], dt.date.today() - dt.timedelta(days=90), cfg)
    key, _, val = setting.partition("=")
    eid = f"E{len(exps) + 1:02d}"
    exps.append({"id": eid, "stage": a["--stage"], "lever": lever["id"], "change": lever["label"],
                 "setting": key, "old_value": json.dumps(_get(cfg, key)) if key else "", "new_value": val,
                 "status": "proposed", "proposed": dt.date.today().isoformat(), "start": "", "check_on": "",
                 "metric": a["--stage"], "baseline": "" if base is None else str(base), "baseline_n": str(n),
                 "result": "", "result_n": "", "decision": "", "ended": ""})
    save_experiments(exps)
    print(f"{eid} proposed: {lever['label']} (stage {NAMES[a['--stage']]}; baseline "
          f"{'unknown' if base is None else f'{base:.0%}'} of {n}). Start it only on the owner's yes: coach.py start {eid}")
    return 0


def cmd_start(args):
    eid = args[0] if args else ""
    exps = load_experiments()
    e = next((x for x in exps if x["id"] == eid), None)
    if not e or e["status"] != "proposed":
        raise SystemExit(f"no proposed experiment {eid}")
    cfg = load_config()
    weeks = settings(cfg)["experiment_weeks"]
    if e["setting"]:
        e["old_value"] = json.dumps(_get(cfg, e["setting"]))
        _set(cfg, e["setting"], _parse(e["new_value"]))
        save_config(cfg)
    e["status"], e["start"] = "running", dt.date.today().isoformat()
    e["check_on"] = (dt.date.today() + dt.timedelta(weeks=weeks)).isoformat()
    save_experiments(exps)
    change = f"; {e['setting']} {e['old_value']} -> {e['new_value']}" if e["setting"] else ""
    print(f"{eid} running until {e['check_on']}: {e['change']}{change}")
    return 0


def check(rows=None, cfg=None, today=None):
    today = today or dt.date.today()
    rows = read_csv(TRACKER)[1] if rows is None else rows
    st = settings(cfg)
    out = []
    for e in load_experiments():
        if e["status"] != "running":
            continue
        since = _date(e["start"]) or today
        rate, n = stage_metric(rows, e["stage"], since, cfg, today)
        due = bool(_date(e["check_on"]) and _date(e["check_on"]) <= today)
        if n < st["min_sample"]:
            verdict = f"too early to say: {n} of {st['min_sample']} needed"
        elif e["baseline"] and rate is not None:
            b = float(e["baseline"])
            verdict = ("better" if rate > b * 1.2 else "worse" if rate < b * 0.8 else "about the same") + \
                f" ({rate:.0%} of {n} since {e['start']}, against {b:.0%} of {e['baseline_n']} before)"
        else:
            verdict = f"{'unknown' if rate is None else f'{rate:.0%}'} of {n} since {e['start']}"
        out.append({"id": e["id"], "change": e["change"], "stage": e["stage"], "check_on": e["check_on"], "due": due,
                    "rate": rate, "n": n, "verdict": verdict})
    return out


def cmd_end(args):
    a = _opts(args[1:], {"--decision": ""})
    eid = args[0] if args else ""
    if a["--decision"] not in ("keep", "undo"):
        raise SystemExit("--decision must be keep or undo")
    exps = load_experiments()
    e = next((x for x in exps if x["id"] == eid and x["status"] in ("running", "proposed")), None)
    if not e:
        raise SystemExit(f"no open experiment {eid}")
    rows = read_csv(TRACKER)[1]
    if e["status"] == "running":
        rate, n = stage_metric(rows, e["stage"], _date(e["start"]) or dt.date.today())
        e["result"], e["result_n"] = "" if rate is None else str(rate), str(n)
        if e["setting"] and a["--decision"] == "undo":
            cfg = load_config()
            _set(cfg, e["setting"], json.loads(e["old_value"]) if e["old_value"] else None)
            save_config(cfg)
    e["status"] = "done" if e["status"] == "running" else "dropped"
    e["decision"], e["ended"] = a["--decision"], dt.date.today().isoformat()
    save_experiments(exps)
    back = f"; {e['setting']} set back to {e['old_value']}" if e["setting"] and a["--decision"] == "undo" else ""
    print(f"{eid} {e['status']} ({a['--decision']}){back}")
    return 0


# ---------------------------------------------------------------- the note
def note_data(cfg=None, rows=None, today=None) -> dict:
    cfg = load_config() if cfg is None else cfg
    rows = read_csv(TRACKER)[1] if rows is None else rows
    today = today or dt.date.today()
    b = bottleneck(rows, cfg, today)
    out = {"month": today.strftime("%Y-%m"), "funnel_30": funnel(rows, cfg, today, 30), "funnel_90": funnel(rows, cfg, today, 90),
           "funnel_all": funnel(rows, cfg, today), "bottleneck": b, "experiments": check(rows, cfg, today),
           "interview_evidence": interview_evidence(), "debriefs_due": debriefs_due(today), "max_words": 250,
           "week": week(rows, cfg, today)}
    try:
        from review import pace
        _, runs = read_csv(ROOT / "data" / "run-log.csv")
        _, contacts = read_csv(ROOT / "data" / "contacts.csv")
        out["pace"] = pace(cfg, rows, runs, contacts)
    except Exception:
        out["pace"] = {}
    try:
        from insights import analyse
        out["insights"] = analyse(rows).get("suggestions", [])
    except Exception:
        out["insights"] = []
    out["conversations"] = conversations_started()
    try:
        from review import visibility
        v = visibility()
        out["visibility"] = v if v["weeks"] else {}
    except Exception:
        out["visibility"] = {}
    return out


def conversations_started() -> dict:
    """The leading measure (1.7): replies, intros and calls started, last 7 and 30 days (tools/paths.py)."""
    try:
        from paths import conversations, coverage, NETWORK
        out = {"week": conversations(7), "month": conversations(30)}
        if NETWORK.exists():
            c = coverage(1)
            out["tier1_paths"] = {"companies": c["companies"], "with_path": c["with_path"], "warm": c["warm"]}
        return out
    except Exception:
        return {}


def is_due(cfg=None, today=None):
    cfg = load_config() if cfg is None else cfg
    today = today or dt.date.today()
    c = cfg.get("coach") or {}
    if c.get("enabled") is False:
        return False, "the Coach is off"
    last = c.get("last_note") or ""
    if last[:7] == today.strftime("%Y-%m"):
        return False, f"this month's note was written {last}"
    return True, "the coach's note for this month is due"


# ---------------------------------------------------------------- CLI
def _opts(args, defaults):
    out = dict(defaults)
    i = 0
    while i < len(args):
        if args[i] in out and i + 1 < len(args):
            out[args[i]] = args[i + 1]
            i += 2
        else:
            i += 1
    return out


def _pct(v):
    return "-" if v is None else f"{v:.0%}"


def main(argv):
    cmd = argv[0] if argv else "bottleneck"
    js = "--json" in argv
    args = [a for a in argv[1:] if a != "--json"]
    rows = read_csv(TRACKER)[1]
    if cmd == "funnel":
        data = {"last_30": funnel(rows, days=30), "last_90": funnel(rows, days=90), "all": funnel(rows)}
        if js:
            print(json.dumps(data, indent=1)); return 0
        for label, f in (("Last 30 days", data["last_30"]), ("Last 90 days", data["last_90"]), ("All time", data["all"])):
            print(label)
            for s in STAGES:
                d = f["stages"][s]
                extra = f" ({d['per_week']} a week)" if s == "finding" else ""
                print(f"  {NAMES[s]:<13} {d['k']:>4} of {d['n']:<4} {_pct(d['rate']) if s != 'finding' else '':>5}{extra}")
        return 0
    if cmd == "bottleneck":
        b = bottleneck(rows)
        if js:
            print(json.dumps(b, indent=1)); return 0
        print(("Bottleneck: " + b["why"]) if b["bottleneck"] else b["why"])
        for l in b["levers"]:
            print(f"  lever {l['id']}: {l['label']}" + (f" (setting {l['setting']})" if l["setting"] else ""))
        return 0
    if cmd == "note-data":
        print(json.dumps(note_data(), indent=1)); return 0
    if cmd == "propose":
        return cmd_propose(args)
    if cmd == "start":
        return cmd_start(args)
    if cmd == "check":
        res = check()
        if js:
            print(json.dumps(res, indent=1)); return 0
        for r in res:
            print(f"{r['id']} {r['change']}: {r['verdict']}" + (" (check date reached)" if r["due"] else f" (check on {r['check_on']})"))
        if not res:
            print("no experiment running")
        return 0
    if cmd == "end":
        return cmd_end(args)
    if cmd == "due":
        due, why = is_due()
        print(why)
        return 0 if due else 1
    if cmd == "debriefs":
        o = _opts(args, {"--days": "7"})
        due = debriefs_due(days=int(o["--days"]))
        if js:
            print(json.dumps(due, indent=1)); return 0
        for d in due:
            ago = "yesterday" if d["days_ago"] == 1 else f"{d['days_ago']} days ago"
            print(f"{d['company']}: {d['round']} on {d['date']} ({ago}), no debrief yet")
        if not due:
            print("every recent interview has a debrief")
        return 0
    if cmd == "quick-debrief":
        if not args or args[0].startswith("--"):
            print('usage: coach.py quick-debrief "<Company>" --read 1-5 [--question "..."] [--setup "..."]'); return 2
        o = _opts(args[1:], {"--read": "", "--question": "", "--setup": "", "--date": "", "--round": ""})
        try:
            res = quick_debrief(args[0], int(o["--read"] or 0), o["--question"], o["--setup"], o["--date"], o["--round"])
        except ValueError as e:
            print(e); return 2
        print("logged:", res["entry"][4:])
        if res["schedule_ticked"]:
            print("schedule row ticked")
        if res["framework_added"]:
            print("setup added to interviews/frameworks.md (sharpen it into steps)")
        if res["offer_full_debrief"]:
            print("a 1 or 2: offer the full debrief ('debrief <company>') while it's fresh")
        return 0
    if cmd == "week":
        w = week(rows)
        if js:
            print(json.dumps(w, indent=1)); return 0
        for line in [w["luck"]["line"], w["timeline"]["line"]] + w["channels"]["lines"]:
            if line:
                print(line)
        return 0
    if cmd == "done":
        cfg = load_config()
        cfg.setdefault("coach", {})["last_note"] = dt.date.today().isoformat()
        save_config(cfg)
        print("coach's note recorded for", dt.date.today().strftime("%Y-%m"))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
