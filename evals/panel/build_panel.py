#!/usr/bin/env python3
"""Build one sandbox job-search folder per panel persona.

  python3 evals/panel/build_panel.py <dest-dir> [slug ...]

Each sandbox gets the plugin's workspace template, the persona's profile, resume and settings
(person/, with settings/config.patch.json merged into the template config), today's postings in
inbox/postings/ (expected outcomes in inbox/postings-expected.json), today's emails in inbox/emails/,
PERSONA.md and SCENARIOS.md, and data built from history.json with dates counted back from today.
Standard library only. Everything in the personas is fictional.
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import random
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
TEMPLATE = REPO / "plugins" / "job-search-autopilot" / "skills" / "setup" / "template"
sys.path.insert(0, str(TEMPLATE / "tools"))
from tracker import FIELDS  # noqa: E402

TODAY = dt.date.today()


def ago(n) -> str:
    return "" if n in (None, "") else (TODAY - dt.timedelta(days=int(n))).isoformat()


def ahead(n) -> str:
    return "" if n in (None, "") else (TODAY + dt.timedelta(days=int(n))).isoformat()


def merge(base, patch):
    for k, v in patch.items():
        if isinstance(v, dict) and isinstance(base.get(k), dict):
            merge(base[k], v)
        else:
            base[k] = v
    return base


def dated(row: dict) -> dict:
    """Turn *_days_ago / *_days_ahead keys into ISO dates."""
    out = {}
    for k, v in row.items():
        if k.endswith("_days_ago"):
            name = k[: -len("_days_ago")]
            out["applied_date" if name == "applied" else name] = ago(v)
        elif k.endswith("_days_ahead"):
            out[k[: -len("_days_ahead")]] = ahead(v)
        else:
            out[k] = v
    return out


def generated(spec: dict) -> list[dict]:
    """Bulk tracker history from a compact spec (seeded, so every build is the same)."""
    rnd = random.Random(spec.get("seed", 7))
    rows = []
    for g in spec["groups"]:
        for i in range(g["count"]):
            applied = rnd.randint(*g["applied_days_ago"])
            company = g["companies"][i % len(g["companies"])]
            role = g["roles"][i % len(g["roles"])]
            responded = i < g.get("responded", 0)
            status = g["responded_status"] if responded else g["status"]
            status_ago = max(0, applied - rnd.randint(*g.get("status_lag", [5, 20])))
            rows.append({
                "company": company, "role": role, "status": status, "applied_via": g["applied_via"],
                "channel": g.get("channel", "Cold"), "access": g.get("access", "none"),
                "fit": str(rnd.randint(*g.get("fit", [70, 90]))), "source": g.get("source", ""),
                "legit": "Looks real", "applied_days_ago": applied, "date_found_days_ago": applied + rnd.randint(0, g.get("found_lag", 3)),
                "status_date_days_ago": status_ago if status != "Applied" else applied,
                "last_activity_days_ago": status_ago if status != "Applied" else applied,
                "interviews": g.get("interviews", "") if responded else "",
                "notes": g.get("notes", ""),
            })
    return rows


def write_csv(path: Path, fields, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in fields})


def build(slug: str, dest_root: Path) -> Path:
    src = HERE / "personas" / slug
    dest = dest_root / slug
    if dest.exists():
        shutil.rmtree(dest)
    shutil.copytree(TEMPLATE, dest, ignore=shutil.ignore_patterns("__pycache__"))
    person = src / "person"
    for f in person.rglob("*"):
        if f.is_file() and f.name != "config.patch.json":
            out = dest / f.relative_to(person)
            out.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, out)
    cfg_path = dest / "settings" / "config.json"
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    patch = json.loads((person / "settings" / "config.patch.json").read_text(encoding="utf-8"))
    for k in ("setup_completed_on", "week_one_due"):
        if k in patch.get("review", {}) and isinstance(patch["review"][k], int):
            patch["review"][k] = ago(patch["review"][k])
    cfg_path.write_text(json.dumps(merge(cfg, patch), indent=2) + "\n", encoding="utf-8")

    (dest / "inbox" / "postings").mkdir(parents=True, exist_ok=True)
    for p in sorted((src / "postings").glob("*.md")):
        shutil.copy2(p, dest / "inbox" / "postings" / p.name)
    if (src / "postings" / "expected.json").exists():
        shutil.copy2(src / "postings" / "expected.json", dest / "inbox" / "postings-expected.json")
    if (src / "emails").is_dir():
        shutil.copytree(src / "emails", dest / "inbox" / "emails")
    for extra in ("Connections.csv",):
        if (src / extra).exists():
            shutil.copy2(src / extra, dest / "inbox" / extra)
    for name in ("PERSONA.md", "SCENARIOS.md"):
        shutil.copy2(src / name, dest / name)

    hist = json.loads((src / "history.json").read_text(encoding="utf-8")) if (src / "history.json").exists() else {}
    rows = [dated(r) for r in hist.get("tracker", [])]
    if "generate" in hist:
        rows += [dated(r) for r in generated(hist["generate"])]
    for i, r in enumerate(rows, 1):
        r.setdefault("id", f"J{i:04d}")
        r.setdefault("updated", TODAY.isoformat())
    write_csv(dest / "data" / "tracker.csv", FIELDS, rows)
    if hist.get("contacts"):
        head = (dest / "data" / "contacts.csv").read_text().splitlines()[0].split(",")
        write_csv(dest / "data" / "contacts.csv", head, [dated(c) for c in hist["contacts"]])
    if hist.get("offers"):
        head = (dest / "data" / "offers.csv").read_text().splitlines()[0].split(",")
        write_csv(dest / "data" / "offers.csv", head, [dated(o) for o in hist["offers"]])
    if hist.get("runs"):
        head = (dest / "data" / "run-log.csv").read_text().splitlines()[0].split(",")
        write_csv(dest / "data" / "run-log.csv", head, [dated(o) for o in hist["runs"]])
    return dest


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    root = Path(argv[1])
    slugs = argv[2:] or sorted(p.name for p in (HERE / "personas").iterdir() if p.is_dir())
    for s in slugs:
        print(f"built {build(s, root)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
