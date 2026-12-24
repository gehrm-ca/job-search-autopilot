#!/usr/bin/env python3
"""The ten-minute start (1.7.0): the numbers in a resume for one confirmation, and the rest of setup as one short
step a day.

  python3 tools/quickstart.py numbers <resume file> [--json]      the numbers the resume claims, numbered, with context
  python3 tools/quickstart.py approve <resume file> --ids 1,3 [--estimate 2] [--all]
                                                                 write the confirmed ones to resume/approved-numbers.md
  python3 tools/quickstart.py clock start|package|show           time the start: quick_start.started_at, .first_package_at
  python3 tools/quickstart.py next [--json]                      the next setup step (5 minutes or less) for the digest
  python3 tools/quickstart.py skip <step>                        not today: it comes back after the others
  python3 tools/quickstart.py status [--json]                    every step left, with its minutes

Only the quick path uses `next`: a folder set up with the full interview (quick_start.on false) has nothing here.
"""
from __future__ import annotations

import datetime as dt
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ROOT, load_config, now_iso, save_config, today  # noqa: E402

CANON = ROOT / "resume" / "approved-numbers.md"
# (key, what the user does, minutes, what to say); a step is done when done() says so (see below)
STEPS = [
    ("safety", "Block Gmail sending and see what the plugin can and can't do", 1, "check my safety"),
    ("linkedin_export", "Request your LinkedIn connections export (names only since Dec 20, 2026; Claude fills in companies)", 3,
     "set up my LinkedIn"),
    ("network", "Build your network map from email and LinkedIn: who can get you into each company", 5,
     "build my network map"),
    ("schedule", "Pick the days and time for the daily run", 2, "schedule my daily job search"),
    ("notifications", "Choose how the daily digest reaches you (email or phone)", 3, "change my notifications"),
    ("criteria", "Finish your criteria: pay floor, deal-breakers and five more companies", 5, "update my job criteria"),
    ("voice", "Paste two things you've written, so notes sound like you", 5, "update my writing voice"),
    ("basics", "Your application answers: work authorization, start date, links", 5, "continue setup"),
    ("resume", "One more role in your career story (a short interview)", 5, "next role"),
    ("mode", "Co-pilot or autopilot", 2, "change my automation mode"),
    ("profile", "Your LinkedIn headline and About, before and after", 5, "fix my LinkedIn profile"),
]


def done(key: str, cfg: dict) -> bool:
    s = cfg.get("setup") or {}
    if key == "linkedin_export":
        try:
            import match_connections
            return match_connections.status()[0] == 0
        except Exception:
            return False
    if key == "safety":
        saf = cfg.get("safety") or {}
        return bool(saf.get("gmail_send_blocked") or saf.get("local_only"))
    if key == "network":
        return (ROOT / "data" / "network.csv").exists()
    if key == "profile":
        return (ROOT / "profile" / "linkedin-edits.md").exists() or bool(s.get("linkedin"))
    return bool(s.get(key))


def remaining(cfg=None) -> list:
    cfg = cfg or load_config()
    if not (cfg.get("quick_start") or {}).get("on"):
        return []
    skipped = (cfg.get("quick_start") or {}).get("skipped") or {}
    left = [{"key": k, "do": d, "minutes": m, "say": say, "skipped": skipped.get(k, "")}
            for k, d, m, say in STEPS if not done(k, cfg)]
    return sorted(left, key=lambda x: bool(x["skipped"]))      # skipped steps wait behind the others


def next_step(cfg=None) -> dict | None:
    on = today()
    left = [x for x in remaining(cfg) if x["skipped"] != on]
    return left[0] if left else None


# ---------------------------------------------------------------- numbers
def found_numbers(path: Path) -> list:
    """Each resume line that claims a number, once: (n, the line as the approved phrasing, its numbers)."""
    from checks import read_text, tokens
    out, seen = [], set()
    for line in read_text(path).splitlines():
        line = re.sub(r"^\s*(?:[-*•▪◦]|\d+[.)])\s+", "", line).strip()
        if not line or line.startswith("#") or "@" in line:
            continue
        toks = [(raw.strip(), c) for raw, c, _ in tokens(line)]
        new = [(raw, c) for raw, c in toks if c not in seen]
        if not new:
            continue
        seen |= {c for _, c in toks}
        words = line.split()
        phrase = " ".join(words[:18]) + (" ..." if len(words) > 18 else "")
        out.append({"n": len(out) + 1, "phrase": phrase.rstrip(" .;"), "numbers": [raw for raw, _ in new]})
    return out


def approve(path: Path, ids: set, estimates: set) -> int:
    nums = [x for x in found_numbers(path) if x["n"] in ids | estimates]
    text = CANON.read_text(encoding="utf-8") if CANON.exists() else ""
    if "| ID |" not in text:
        text = ("# Approved numbers\n\nThe only numbers the resume, letters and notes may use. Confirmed by you.\n\n"
                "| ID | Approved phrasing | Confidence | Source | Notes |\n|---|---|---|---|---|\n")
    used = [int(m) for m in re.findall(r"^\|\s*Q(\d+)\s*\|", text, re.M)]
    n = max(used, default=0)
    rows = []
    for x in nums:
        n += 1
        conf = "estimate" if x["n"] in estimates else "high"
        rows.append(f"| Q{n} | {x['phrase'].replace('|', '/')} | {conf} | your resume, confirmed {today()} | |")
    # new rows go at the end of the approved table, before any "## Not approved" section
    lines = text.rstrip("\n").split("\n")
    i = next(i for i, l in enumerate(lines) if l.startswith("| ID |"))
    while i + 1 < len(lines) and lines[i + 1].startswith("|"):
        i += 1
    lines[i + 1:i + 1] = rows
    CANON.parent.mkdir(parents=True, exist_ok=True)
    CANON.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return len(rows)


def _ids(s: str) -> set:
    return {int(x) for x in re.findall(r"\d+", s or "")}


def main(argv: list) -> int:
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    cmd, args, js = argv[0], argv[1:], "--json" in argv
    if cmd in ("numbers", "approve"):
        files = [a for a in args if not a.startswith("--") and not re.fullmatch(r"[\d,]+", a)]
        if not files:
            print(f"usage: quickstart.py {cmd} <resume file>"); return 2
        p = Path(files[0]) if Path(files[0]).is_absolute() else ROOT / files[0]
        if not p.exists():
            print(f"{files[0]}: not found"); return 2
        if cmd == "numbers":
            nums = found_numbers(p)
            if js:
                print(json.dumps(nums, indent=1)); return 0
            print(f"Your resume has {len(nums)} line(s) with numbers. Which are right as written? "
                  "(all / the numbers that are / say which are estimates)")
            for x in nums:
                print(f"  {x['n']}. {x['phrase']}  [{', '.join(x['numbers'])}]")
            return 0
        opt = lambda k: args[args.index(k) + 1] if k in args and args.index(k) + 1 < len(args) else ""
        est = _ids(opt("--estimate"))
        ids = {x["n"] for x in found_numbers(p)} - est if "--all" in args else _ids(opt("--ids"))
        k = approve(p, ids, est)
        print(f"Added {k} approved number(s) to resume/approved-numbers.md"
              + (f" ({len(est)} marked as estimates: written as 'about')" if est else ""))
        return 0
    if cmd == "clock":
        cfg = load_config()
        s = cfg.setdefault("quick_start", {})
        what = args[0] if args else "show"
        if what == "start":
            s["started_at"] = s.get("started_at") or now_iso()
        elif what == "package":
            s["first_package_at"] = s.get("first_package_at") or now_iso()
        if what in ("start", "package"):
            save_config(cfg)
        mins = minutes_to_package(s)
        print(f"Ten-minute start: {mins} minutes to the first package" if mins is not None else
              f"started {s.get('started_at') or 'not yet'}; no package yet")
        return 0
    if cmd in ("next", "status"):
        if cmd == "next":
            x = next_step()
            print(json.dumps(x, indent=1) if js else
                  (f"Setup, {x['minutes']} minute{'s' if x['minutes'] != 1 else ''}: {x['do']}. Say \"{x['say']}\", or \"skip\" for another day." if x
                   else "Setup is done."))
            return 0
        left = remaining()
        if js:
            print(json.dumps(left, indent=1)); return 0
        if not left:
            print("Nothing left from the quick start."); return 0
        print(f"{len(left)} short setup step(s) left, about {sum(x['minutes'] for x in left)} minutes in all:")
        for x in left:
            print(f"  {x['do']} ({x['minutes']} min){' (skipped ' + x['skipped'] + ')' if x['skipped'] else ''}")
        return 0
    if cmd == "skip":
        keys = [k for k, *_ in STEPS]
        if not args or args[0] not in keys:
            print(f"step: {', '.join(keys)}"); return 2
        cfg = load_config()
        cfg.setdefault("quick_start", {}).setdefault("skipped", {})[args[0]] = today()
        save_config(cfg)
        x = next_step(cfg)
        print(f"Skipped for today." + (f" Next time: {x['do']}." if x else ""))
        return 0
    print(__doc__)
    return 2


def minutes_to_package(s: dict):
    try:
        a = dt.datetime.fromisoformat(s["started_at"][:19])
        b = dt.datetime.fromisoformat(s["first_package_at"][:19])
        return max(0, int((b - a).total_seconds() / 60 + 0.5))
    except (KeyError, ValueError, TypeError):
        return None


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
