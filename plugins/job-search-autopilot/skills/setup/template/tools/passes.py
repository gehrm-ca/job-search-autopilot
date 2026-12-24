#!/usr/bin/env python3
"""Learn from roles the user passes on (1.9.0). A pass records why in one word; after three alike, Claude proposes a
rule, and keeps it only on a yes. Rules live in profile/criteria.md, where scoring already looks.

  python3 tools/passes.py pass <id> --reason <word> [--note "..."]    the user passed on a role: Skipped, reason kept
  python3 tools/passes.py suggest [--days 60] [--json]   reasons with 3 or more passes that aren't a rule yet
  python3 tools/passes.py keep --reason <word> --kind skip|lower --rule "<one line>"   add the rule (only on a yes)
  python3 tools/passes.py decline --reason <word>         don't propose that reason again for 30 days
  python3 tools/passes.py rules [--json]                  the learned rules
  python3 tools/passes.py forget <L1>                     remove a rule; roles it skipped in the last 30 days reopen

A `skip` rule skips matching roles (Skipped, with "rule L<n>" in the note); a `lower` rule takes 10 off their fit.
Nothing here leaves the folder.
"""
from __future__ import annotations

import datetime as dt
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ROOT, read_csv, today, write_csv  # noqa: E402

PASSES = ROOT / "data" / "passes.csv"
PASS_FIELDS = ["date", "id", "company", "role", "reason", "location", "work_model", "source", "fit", "note"]
DECLINED = ROOT / "data" / "passes-declined.csv"
CRITERIA = ROOT / "profile" / "criteria.md"
SECTION = "## Learned from roles you passed on"
INTRO = ("Rules Claude proposed from your passes and you kept. `skip` skips matching roles; `lower` takes 10 off their "
         "fit. Say \"forget rule L1\" to remove one.")
RULE_RE = re.compile(r"^- (L\d+) · (skip|lower) · ([\w-]+) · (\d{4}-\d{2}-\d{2}) · (\d+) passes: (.+)$")
LEADS = ("Found", "Shortlisted", "Package ready", "Ready to submit")
NEEDED = 3
QUIET_DAYS = 30


def reason_word(s: str) -> str:
    w = re.sub(r"[^a-z-]", "", (s or "").strip().lower().split()[0] if (s or "").strip() else "")
    if not w:
        raise SystemExit("--reason needs one word, such as location, level, pay, domain, company, size, travel or title")
    return w


def rules() -> list:
    if not CRITERIA.exists():
        return []
    out = []
    for line in CRITERIA.read_text(encoding="utf-8").splitlines():
        m = RULE_RE.match(line.strip())
        if m:
            out.append({"id": m[1], "kind": m[2], "reason": m[3], "added": m[4], "passes": int(m[5]), "rule": m[6]})
    return out


def cmd_pass(rid: str, reason: str, note: str = "") -> int:
    import tracker
    rows = tracker.load()
    row = tracker.find(rows, rid=rid)
    if not row:
        raise SystemExit(f"no row {rid}")
    if (row.get("status") or "Found") not in LEADS:
        raise SystemExit(f"{rid} is {row.get('status')}: passing is for roles not yet applied to "
                         "(for an application, use tracker.py update --status Withdrawn)")
    reason = reason_word(reason)
    tracker.advance(row, "Skipped")
    tracker.add_note(row, f"passed by you: {reason}" + (f" ({note})" if note else ""))
    row["last_activity"] = today()
    tracker.save(rows)
    _, passes = read_csv(PASSES)
    passes.append({"date": today(), "id": rid, "company": row.get("company", ""), "role": row.get("role", ""),
                   "reason": reason, "location": row.get("location", ""), "work_model": row.get("work_model", ""),
                   "source": row.get("source", ""), "fit": row.get("fit", ""), "note": note[:120]})
    write_csv(PASSES, PASS_FIELDS, passes)
    same = sum(1 for p in passes if p["reason"] == reason)
    print(f"{rid}: {row.get('company')} | {row.get('role')} -> Skipped (passed: {reason}; {same} pass"
          f"{'es' if same != 1 else ''} for {reason} so far)")
    return 0


def _common(group: list) -> dict:
    """Attributes most of the group share (two thirds or more), as evidence for the rule."""
    out = {}
    for f in ("work_model", "location", "source"):
        vals = [(p.get(f) or "").strip().lower() for p in group if (p.get(f) or "").strip()]
        if not vals:
            continue
        top = max(set(vals), key=vals.count)
        if vals.count(top) * 3 >= len(group) * 2:
            out[f] = top
    return out


def suggest(days: int = 60, on: str | None = None) -> list:
    on_d = dt.date.fromisoformat(on or today())
    since = (on_d - dt.timedelta(days=days)).isoformat()
    _, passes = read_csv(PASSES)
    _, declined = read_csv(DECLINED)
    quiet = {d["reason"] for d in declined if d.get("date", "") >= (on_d - dt.timedelta(days=QUIET_DAYS)).isoformat()}
    ruled = {r["reason"] for r in rules()}
    groups = {}
    for p in passes:
        if p.get("date", "") >= since:
            groups.setdefault(p["reason"], []).append(p)
    out = []
    for reason, g in sorted(groups.items(), key=lambda x: -len(x[1])):
        if len(g) < NEEDED or reason in ruled or reason in quiet:
            continue
        out.append({"reason": reason, "passes": len(g), "common": _common(g),
                    "examples": [f"{p['company']} | {p['role']}" for p in g[-3:]]})
    return out


def cmd_keep(reason: str, kind: str, rule: str) -> int:
    reason = reason_word(reason)
    if kind not in ("skip", "lower"):
        raise SystemExit("--kind must be skip or lower")
    rule = " ".join((rule or "").split())
    if not rule or len(rule.split()) > 25:
        raise SystemExit("--rule needs one line of 25 words or fewer")
    if any(r["reason"] == reason for r in rules()):
        raise SystemExit(f"there is already a rule for {reason}: forget it first")
    _, passes = read_csv(PASSES)
    n = sum(1 for p in passes if p["reason"] == reason)
    rid = f"L{max([int(r['id'][1:]) for r in rules()] or [0]) + 1}"
    line = f"- {rid} · {kind} · {reason} · {today()} · {n} passes: {rule}"
    text = CRITERIA.read_text(encoding="utf-8") if CRITERIA.exists() else "# What I'm looking for\n"
    if SECTION in text:
        head, _, tail = text.partition(SECTION)
        body, nxt, rest = tail.partition("\n## ")
        body = body.rstrip("\n") + "\n" + line + "\n"
        text = head + SECTION + body + (("\n## " + rest) if nxt else "")
    else:
        text = text.rstrip("\n") + f"\n\n{SECTION}\n\n{INTRO}\n\n{line}\n"
    CRITERIA.parent.mkdir(parents=True, exist_ok=True)
    CRITERIA.write_text(text, encoding="utf-8")
    print(f"{rid} kept ({kind}): {rule}. Say \"forget rule {rid}\" to undo it.")
    return 0


def cmd_decline(reason: str) -> int:
    reason = reason_word(reason)
    _, rows = read_csv(DECLINED)
    rows.append({"date": today(), "reason": reason})
    write_csv(DECLINED, ["date", "reason"], rows)
    print(f"won't propose a rule for {reason} again before "
          f"{(dt.date.fromisoformat(today()) + dt.timedelta(days=QUIET_DAYS)).isoformat()}")
    return 0


def cmd_forget(rid: str) -> int:
    rid = (rid or "").strip().upper()
    if not any(r["id"] == rid for r in rules()):
        raise SystemExit(f"no learned rule {rid} (passes.py rules lists them)")
    lines = CRITERIA.read_text(encoding="utf-8").splitlines(keepends=True)
    kept = [ln for ln in lines if not (RULE_RE.match(ln.strip()) and RULE_RE.match(ln.strip())[1] == rid)]
    CRITERIA.write_text("".join(kept), encoding="utf-8")
    import tracker
    rows = tracker.load()
    since = (dt.date.fromisoformat(today()) - dt.timedelta(days=QUIET_DAYS)).isoformat()
    tag = re.compile(rf"\brule {re.escape(rid)}\b", re.I)
    reopened = []
    for r in rows:
        if r.get("status") == "Skipped" and (r.get("status_date") or "") >= since and tag.search(r.get("notes") or ""):
            tracker.advance(r, "Found")
            tracker.add_note(r, f"reopened: rule {rid} forgotten")
            reopened.append(r["id"])
    if reopened:
        tracker.save(rows)
    print(f"{rid} forgotten; {len(reopened)} role{'s' if len(reopened) != 1 else ''} it skipped in the last "
          f"{QUIET_DAYS} days reopened" + (f": {', '.join(reopened)}" if reopened else ""))
    return 0


def _opt(args, name, default=""):
    return args[args.index(name) + 1] if name in args and args.index(name) + 1 < len(args) else default


def main(argv) -> int:
    if not argv:
        print(__doc__); return 2
    cmd, args = argv[0], argv[1:]
    js = "--json" in args
    if cmd == "pass":
        if not args or args[0].startswith("--"):
            print('usage: passes.py pass <id> --reason <word> [--note "..."]'); return 2
        return cmd_pass(args[0], _opt(args, "--reason"), _opt(args, "--note"))
    if cmd == "suggest":
        s = suggest(int(_opt(args, "--days", "60")))
        if js:
            print(json.dumps(s, indent=1)); return 0
        for x in s:
            common = ", ".join(f"{k.replace('_', ' ')} {v}" for k, v in x["common"].items())
            print(f"{x['reason']}: {x['passes']} passes ({'; '.join(x['examples'])})" + (f"; in common: {common}" if common else ""))
        if not s:
            print(f"nothing to propose: no reason has {NEEDED} passes that isn't a rule already")
        return 0
    if cmd == "keep":
        return cmd_keep(_opt(args, "--reason"), _opt(args, "--kind"), _opt(args, "--rule"))
    if cmd == "decline":
        return cmd_decline(_opt(args, "--reason"))
    if cmd == "rules":
        r = rules()
        if js:
            print(json.dumps(r, indent=1)); return 0
        for x in r:
            print(f"{x['id']} ({x['kind']}, from {x['passes']} passes for {x['reason']}, {x['added']}): {x['rule']}")
        if not r:
            print("no learned rules yet")
        return 0
    if cmd == "forget":
        return cmd_forget(args[0] if args else "")
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
