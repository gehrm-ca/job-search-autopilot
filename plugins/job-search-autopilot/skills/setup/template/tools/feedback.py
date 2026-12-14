#!/usr/bin/env python3
"""A short, private bug report or suggestion for whoever maintains your copy of Job Search Autopilot.

  python3 tools/feedback.py report --what "what happened" [--expected "what you expected"] [--skill NAME]
                                   [--kind bug|idea|question] [--out FILE]
        writes feedback/reports/<date>-<n>.md and prints it. Nothing is sent: you read it first, then
        email it or paste it into a GitHub issue.
  python3 tools/feedback.py redact <file | ->
        prints text with emails, phone numbers, links, your name and your applications' companies removed
  python3 tools/feedback.py outcome [--out FILE]
        an outcome card, counts only (weeks active, applications, asks sent, conversations started, first calls,
        offers, minutes to the first package, plugin version): writes feedback/outcome-<date>.md and prints it.
        Nothing is sent: you read it, then email it or paste it into a GitHub issue yourself.

What a report holds: your words (redacted), the plugin version, Python and operating system, your settings
in outline (mode, run size, which sources and channels are on, which setup steps are done; never names,
addresses, pay or criteria), the health-check findings, the last five runs' counts and the tracker's
counts by stage. It never includes your resume, profile, notes, postings, contacts or any file content.
Standard library only; no network.
"""
import argparse
import datetime as dt
import json
import platform
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ROOT, TRACKER, RUNLOG, load_config, read_csv, today  # noqa: E402

EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
URL_RE = re.compile(r"(?:https?://|www\.)\S+|\b[\w-]+(?:\.[\w-]+)*\.(?:com|org|net|io|ai|co|dev|app|me)(?:/\S*)?", re.I)
PHONE_RE = re.compile(r"(?<!\w)(?:\+?\d{1,3}[\s.-]?)?(?:\(\d{2,4}\)|\d{2,4})[\s.-]?\d{3}[\s.-]?\d{3,4}(?!\w)")
PATH_RE = re.compile(r"(?:/Users|/home|C:\\Users)[/\\][^/\\\s]+")
GROUPS = {"Found": "Lead", "Shortlisted": "Lead", "Package ready": "Lead", "Ready to submit": "Lead",
          "Applied": "Applied", "Screening": "Screening", "Interviewing": "Interviewing", "Final round": "Interviewing",
          "Offer": "Offer", "Accepted": "Offer"}


def sensitive_words(cfg, rows):
    """Names and companies that should never leave the folder, longest first."""
    owner = cfg.get("owner") or {}
    words = {owner.get(k, "") for k in ("name", "first_name", "last_name")}
    words |= {r.get("company", "") for r in rows}
    words |= {r.get("contact", "") for r in rows}
    sit = cfg.get("situation") or {}       # the situation block never leaves the folder either
    words |= {(sit.get("quiet_search") or {}).get("current_employer", ""), (sit.get("career_break") or {}).get("one_line", "")}
    return sorted({w.strip() for w in words if w and len(w.strip()) >= 3}, key=len, reverse=True)


def redact(text, words=()):
    t = EMAIL_RE.sub("<email>", text or "")
    t = URL_RE.sub("<link>", t)
    t = PHONE_RE.sub("<phone>", t)
    t = PATH_RE.sub("<home>", t)
    for w in words:
        t = re.sub(rf"(?<!\w){re.escape(w)}(?!\w)", "<name>", t, flags=re.I)
    return t


def settings_outline(cfg):
    sch = cfg.get("schedule") or {}
    n = cfg.get("notifications") or {}
    return {
        "version": cfg.get("version", "?"),
        "mode": cfg.get("mode", "?"),
        "run_profile": cfg.get("run_profile", "?"),
        "sources_on": sorted(k for k, v in (cfg.get("sources") or {}).items() if v),
        "notifications_on": sorted(k for k in ("email_digest", "telegram", "push") if n.get(k)),
        "schedule": {"enabled": bool(sch.get("enabled")), "mode": sch.get("mode", ""), "days": len(sch.get("days") or [])},
        "connectors_on": sorted(k for k, v in (cfg.get("connectors") or {}).items() if v),
        "setup_not_done": sorted(k for k, v in (cfg.get("setup") or {}).items() if v is False),
        "last_run": (cfg.get("last_run") or "")[:10],
    }


def doctor_findings(words):
    try:
        out = subprocess.run([sys.executable, str(Path(__file__).with_name("doctor.py")), "--json"],
                             capture_output=True, text=True, timeout=60, cwd=str(ROOT))
        items = json.loads(out.stdout or "[]")
    except Exception as e:  # the report is still useful without the health check
        return [f"(health check could not run: {type(e).__name__})"]
    return [f"{i['level'].upper()} {i['area']}: {redact(i['message'], words)}" for i in items if i.get("level") in ("warn", "fail")]


def build(args):
    cfg = load_config()
    _, rows = read_csv(TRACKER)
    _, runs = read_csv(RUNLOG)
    words = sensitive_words(cfg, rows)
    stages = Counter(GROUPS.get(r.get("status", ""), "Closed") for r in rows)
    lines = [
        f"# Job Search Autopilot feedback ({args.kind}), {today()}",
        "",
        "## What happened",
        redact(args.what, words).strip() or "(not given)",
        "",
    ]
    if args.expected:
        lines += ["## What I expected", redact(args.expected, words).strip(), ""]
    if args.skill:
        lines += [f"Skill or step: {redact(args.skill, words)}", ""]
    lines += [
        "## Setup (no personal details)",
        f"- Plugin version: {cfg.get('version', '?')}",
        f"- Python {platform.python_version()} on {platform.system()} {platform.release()}",
        "- Settings: " + json.dumps(settings_outline(cfg)),
        "",
        "## Health check (things to fix)",
    ]
    lines += [f"- {x}" for x in doctor_findings(words)] or ["- nothing flagged"]
    lines += ["", "## Last runs (counts only)"]
    keys = ("date", "found", "shortlisted", "packages", "applied", "notes_drafted")
    recent = runs[-5:]
    lines += ["- " + " · ".join("%s %s" % (k, r.get(k, "")) for k in keys) for r in recent] or ["- no runs logged"]
    lines += ["", "## Tracker (counts by stage)", "- " + (" · ".join(f"{k} {v}" for k, v in sorted(stages.items())) or "empty"), ""]
    lines += ["Redacted automatically: emails, phone numbers, links, folder paths, your name, contacts and the companies in your tracker."]
    return "\n".join(lines) + "\n"


def outcome_card(cfg=None) -> str:
    """REACH-2: what the search produced, as numbers only. No names, companies, titles or text of any kind."""
    cfg = cfg or load_config()
    _, rows = read_csv(TRACKER)
    _, runs = read_csv(RUNLOG)
    from common import is_application, responded
    starts = [d for d in [(cfg.get("review") or {}).get("setup_completed_on", ""),
                          ((cfg.get("quick_start") or {}).get("started_at") or "")[:10]] + [r.get("date", "")[:10] for r in runs] if d]
    try:
        weeks = max(1, -(-(dt.date.fromisoformat(today()) - dt.date.fromisoformat(min(starts))).days // 7)) if starts else 0
    except ValueError:
        weeks = 0
    apps = [r for r in rows if is_application(r)]
    warm = [r for r in apps if (r.get("channel") or "").lower() not in ("", "cold")]
    try:
        from paths import ask_counts, conversations
        asks = ask_counts()
        convo = conversations(3650)["total"]
    except Exception:
        asks, convo = {"sent": 0, "answered": 0, "referred": 0}, 0
    try:
        from quickstart import minutes_to_package
        mins = minutes_to_package(cfg.get("quick_start") or {})
    except Exception:
        mins = None
    offers = sum(1 for r in rows if r.get("status") in ("Offer", "Accepted"))
    card = {
        "plugin_version": cfg.get("version", "?"),
        "weeks_active": weeks,
        "minutes_to_first_package": mins if mins is not None else "not timed",
        "applications": len(apps),
        "applications_with_a_person": len(warm),
        "asks_sent": asks["sent"],
        "asks_answered": asks["answered"],
        "referrals": asks["referred"],
        "conversations_started": convo,
        "first_calls": sum(1 for r in apps if responded(r)),
        "offers": offers,
    }
    lines = [f"# Job Search Autopilot outcome card, {today()}", "", "Counts only: no names, companies, titles or text.", ""]
    lines += [f"- {k.replace('_', ' ').capitalize()}: {v}" for k, v in card.items()]
    lines += ["", "```json", json.dumps(card), "```", ""]
    return "\n".join(lines)


def main(argv):
    if len(argv) > 1 and argv[1] == "outcome":
        text = outcome_card()
        out = Path(argv[argv.index("--out") + 1]) if "--out" in argv else ROOT / "feedback" / f"outcome-{today()}.md"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text, encoding="utf-8")
        print(text)
        sup = load_config().get("support") or {}
        where = " or ".join(x for x in (f"an email to {sup['email']}" if sup.get("email") else "",
                                        f"a GitHub issue at {sup['issues_url']}" if sup.get("issues_url") else "") if x)
        print(f"saved: feedback/{out.name}. Nothing was sent. To share it, send it yourself" + (f": {where}." if where else "."))
        return 0
    ap = argparse.ArgumentParser(prog="feedback.py", description=__doc__.split("\n")[0], allow_abbrev=False)
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("report", allow_abbrev=False)
    r.add_argument("--what", required=True)
    r.add_argument("--expected", default="")
    r.add_argument("--skill", default="")
    r.add_argument("--kind", choices=["bug", "idea", "question"], default="bug")
    r.add_argument("--out", default="")
    d = sub.add_parser("redact", allow_abbrev=False)
    d.add_argument("file")
    a = ap.parse_args(argv[1:])
    if a.cmd == "redact":
        cfg = load_config()
        _, rows = read_csv(TRACKER)
        src = sys.stdin.read() if a.file == "-" else Path(a.file).read_text(encoding="utf-8", errors="ignore")
        print(redact(src, sensitive_words(cfg, rows)))
        return 0
    text = build(a)
    if a.out:
        out = Path(a.out)
    else:
        folder = ROOT / "feedback" / "reports"
        folder.mkdir(parents=True, exist_ok=True)
        n = len(list(folder.glob(f"{today()}-*.md"))) + 1
        out = folder / f"{today()}-{n}.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8")
    print(text)
    print(f"saved: {out.relative_to(ROOT) if out.is_relative_to(ROOT) else out}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
