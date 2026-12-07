#!/usr/bin/env python3
"""What's working in your search, from your own tracker (standard library only). The monthly learning loop.

  python3 tools/insights.py [--since YYYY-MM-DD] [--json]
  python3 tools/insights.py due      exit 0 when the monthly look is due (30+ days since the last one, enough data)
  python3 tools/insights.py done     records that the monthly look happened

Looks at applications old enough to have had an answer (settings "insights.mature_after_days", default 14) and
compares how often each kind got a response (a screen, an interview, an offer, or a rejection after a conversation):
  where you applied (employer site, ATS, job board, LinkedIn), who got you in (access), fit band, the "Is this real?"
  read, how fast you applied after finding the role, whether a cover letter went with it, and where the role was found.
A group needs at least "insights.min_sample" applications (default 8) before it's compared; smaller ones are shown
as "too few yet". Then it lists plain suggestions. Suggestions are prompts for the monthly review: nothing changes
until you say so.
"""
from __future__ import annotations

import datetime as dt, json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ROOT, TRACKER, is_application, load_config, read_csv, responded, save_config  # noqa: E402


def _date(s):
    try:
        return dt.date.fromisoformat((s or "")[:10])
    except ValueError:
        return None


def fit_band(r):
    try:
        f = float(r.get("fit") or "")
    except ValueError:
        return "fit unknown"
    return "fit 85+" if f >= 85 else "fit 75-84" if f >= 75 else "fit 60-74" if f >= 60 else "fit under 60"


def speed(r):
    a, f = _date(r.get("applied_date")), _date(r.get("date_found"))
    if not a or not f:
        return "unknown"
    d = (a - f).days
    return "within 2 days of finding it" if d <= 2 else "3 to 7 days" if d <= 7 else "8+ days"


def access(r):
    ch = (r.get("channel") or "").lower()
    if r.get("referral_status") == "referred" or ch == "referral":
        return "referral"
    if ch in ("inbound", "hiring manager", "warm intro"):
        return ch
    a = (r.get("access") or "none").lower()
    return {"none": "cold", "cold": "cold"}.get(a, a)


def cover_letter(r):
    pkg = r.get("package") or ""
    if not pkg or not (ROOT / pkg).is_dir():
        return "unknown"
    d = ROOT / pkg
    return "with a cover letter" if any("cover" in p.name.lower() for p in d.iterdir()) else "no cover letter"


DIMENSIONS = [
    ("Where you applied", lambda r: r.get("applied_via") or "not recorded"),
    ("Who got you in", access),
    ("Fit", fit_band),
    ("Is this real?", lambda r: r.get("legit") or "not checked"),
    ("How fast you applied", speed),
    ("Cover letter", cover_letter),
    ("Where it was found", lambda r: (r.get("source") or "unknown").split(" (")[0]),
    ("First or repeat at the company", lambda r: r.get("_order") or "unknown"),
]


def mark_repeats(apps):
    """Tag each application 'first' or 'repeat' at its company (by application date), so a run of applications at
    one employer doesn't skew the other groups. Huntr's 2026 reports link repeat applications with lower answer rates."""
    seen = set()
    for r in sorted(apps, key=lambda r: r.get("applied_date") or ""):
        key = (r.get("company") or "").strip().lower()
        r["_order"] = "repeat" if key in seen else "first"
        seen.add(key)


def analyse(rows, since=None, today=None):
    cfg = load_config().get("insights", {})
    min_n, mature = int(cfg.get("min_sample", 8)), int(cfg.get("mature_after_days", 14))
    today = today or dt.date.today()
    apps = [r for r in rows if is_application(r) and _date(r.get("applied_date"))
            and (today - _date(r["applied_date"])).days >= mature
            and (not since or _date(r["applied_date"]) >= since)]
    apps = [dict(r) for r in apps]
    mark_repeats(apps)
    total, resp = len(apps), sum(responded(r) for r in apps)
    out = {"applications": total, "responses": resp, "rate": round(100 * resp / total, 1) if total else 0.0,
           "min_sample": min_n, "mature_after_days": mature, "dimensions": [], "suggestions": []}
    for name, key in DIMENSIONS:
        groups = {}
        for r in apps:
            g = groups.setdefault(key(r), [0, 0, []])
            g[0] += 1
            g[1] += responded(r)
            g[2].append(r.get("id", ""))
        rows_out = []
        for label, (n, k, ids) in sorted(groups.items(), key=lambda x: -x[1][0]):
            rows_out.append({"group": label, "n": n, "responses": k, "rate": round(100 * k / n, 1) if n else 0.0,
                             "enough": n >= min_n, "ids": ids})
        out["dimensions"].append({"name": name, "groups": rows_out})
    out["suggestions"] = suggest(out)
    return out


def _dim(res, name):
    return next((d["groups"] for d in res["dimensions"] if d["name"] == name), [])


def _comparable(groups):
    return [g for g in groups if g["enough"] and g["group"] not in ("unknown", "not recorded", "not checked", "fit unknown")]


def suggest(res):
    s = []
    if res["applications"] < res["min_sample"]:
        n = res["applications"]
        head = "No applications are" if n == 0 else f"Only {n} application{'s are' if n > 1 else ' is'}"
        return [f"{head} old enough to judge yet. Check back once there are {res['min_sample']} or more; "
                "until then, keep the current settings."]
    used = []   # the row sets behind each pattern already reported
    for name in ("Where you applied", "Who got you in", "How fast you applied", "Cover letter", "Where it was found",
                 "First or repeat at the company"):
        g = _comparable(_dim(res, name))
        if len(g) >= 2:
            best, worst = max(g, key=lambda x: x["rate"]), min(g, key=lambda x: x["rate"])
            if best["responses"] < 2:
                continue   # one reply is an anecdote, not a pattern
            ids = set(best.get("ids") or [])
            if any(ids and len(ids & u) / len(ids | u) >= 0.8 for u in used):
                continue   # the same applications split the same way under another name (LinkedIn found = LinkedIn applied)
            if best["rate"] >= 2 * max(worst["rate"], 1) and best["rate"] - worst["rate"] >= 5:
                used.append(ids)
                strength = "a pattern" if best["n"] + worst["n"] >= 20 else "a hint"
                s.append(f"{name} ({strength}): '{best['group']}' got answers {best['rate']}% of the time vs {worst['rate']}% for "
                         f"'{worst['group']}' ({best['n']} and {worst['n']} applications). Lean toward the first.")
    fits = {g["group"]: g for g in _comparable(_dim(res, "Fit"))}
    hi, mid = fits.get("fit 85+"), fits.get("fit 75-84")
    if hi and mid and hi["rate"] >= 2 * max(mid["rate"], 1) and mid["rate"] < 5:
        s.append(f"Fit 85+ answered {hi['rate']}% vs {mid['rate']}% for fit 75-84: consider raising the cold-application bar "
                 "(scoring.propose_fit_cold) to 85.")
    if res["applications"] >= 30 and res["rate"] < 5:
        s.append(f"{res['rate']}% of {res['applications']} applications got an answer. Two things tend to help most: more "
                 "applications through a person (referral asks, former colleagues, former employers), and a broader "
                 "search: ask for three adjacent titles to try (people who widen a narrow search get more interviews).")
    if not s:
        s.append("No clear pattern yet: nothing stands out enough to change. Keep going and look again next month.")
    return s


def is_due(cfg, rows, today=None):
    today = today or dt.date.today()
    last = _date(cfg.get("insights", {}).get("last_run"))
    if last and (today - last).days < 30:
        return False, f"monthly look done {(today - last).days} day(s) ago"
    res = analyse(rows, today=today)
    if res["applications"] < res["min_sample"]:
        return False, f"{res['applications']} application(s) old enough to judge; the monthly look starts at {res['min_sample']}"
    return True, f"monthly look is due: {res['applications']} applications to learn from"


def main(argv):
    if len(argv) > 1 and argv[1] in ("due", "done"):
        cfg = load_config()
        if argv[1] == "done":
            cfg.setdefault("insights", {})["last_run"] = dt.date.today().isoformat()
            save_config(cfg)
            print("recorded: monthly look done")
            return 0
        _, rows = read_csv(TRACKER)
        due, why = is_due(cfg, rows)
        print(why)
        return 0 if due else 1
    since = None
    if "--since" in argv:
        since = _date(argv[argv.index("--since") + 1])
    _, rows = read_csv(TRACKER)
    res = analyse(rows, since)
    if "--json" in argv:
        print(json.dumps(res, indent=1))
        return 0
    print(f"{res['applications']} applications old enough to judge (applied {res['mature_after_days']}+ days ago): "
          f"{res['responses']} answered ({res['rate']}%)")
    for d in res["dimensions"]:
        print(f"\n{d['name']}")
        for g in d["groups"]:
            tag = "" if g["enough"] else "   (too few yet)"
            print(f"  {g['group']:<30} {g['responses']:>3} of {g['n']:<4} {g['rate']:>5}%{tag}")
    print("\nSuggestions (nothing changes until you say so):")
    for x in res["suggestions"]:
        print(f"  - {x}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
