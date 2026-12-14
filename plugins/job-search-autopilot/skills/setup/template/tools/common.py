"""Shared helpers for the Job Search Autopilot tools (standard library only).

Every tool finds the workspace by walking up from its own folder to the directory that
holds settings/config.json, so the scripts work wherever the job-search folder lives.
"""
from __future__ import annotations

import csv, datetime as dt, json, os, re, shutil
from pathlib import Path

TOOLS = Path(__file__).resolve().parent


def find_root(start: Path = TOOLS) -> Path:
    p = start
    for _ in range(6):
        if (p / "settings" / "config.json").exists():
            return p
        p = p.parent
    # fall back to the parent of tools/ (fresh workspace before setup writes the config)
    return TOOLS.parent


ROOT = find_root()
CONFIG = ROOT / "settings" / "config.json"
TRACKER = ROOT / "data" / "tracker.csv"
CONTACTS = ROOT / "data" / "contacts.csv"
RUNLOG = ROOT / "data" / "run-log.csv"


def today() -> str:
    """Today's date; JSA_TODAY=YYYY-MM-DD overrides it (tests and evals only)."""
    return os.environ.get("JSA_TODAY") or dt.date.today().isoformat()


def now_iso() -> str:
    return dt.datetime.now().replace(microsecond=0).isoformat()


def load_config() -> dict:
    if CONFIG.exists():
        return json.loads(CONFIG.read_text(encoding="utf-8"))
    return {}


def save_config(cfg: dict) -> None:
    CONFIG.parent.mkdir(parents=True, exist_ok=True)
    tmp = CONFIG.with_suffix(".tmp")
    tmp.write_text(json.dumps(cfg, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(tmp, CONFIG)


def read_csv(path: Path) -> tuple[list[str], list[dict]]:
    if not path.exists():
        return [], []
    with path.open(newline="", encoding="utf-8-sig") as f:
        r = csv.DictReader(f)
        return list(r.fieldnames or []), [dict(row) for row in r]


def write_csv(path: Path, fields: list[str], rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    with tmp.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        for row in rows:
            w.writerow({k: ("" if row.get(k) is None else row.get(k)) for k in fields})
    os.replace(tmp, path)


def backup(path: Path, tag: str = "", keep: int = 10) -> Path | None:
    """Copy path to data/backups/<name>.<date>[-tag]<ext>, once per day per tag; keep the newest `keep`."""
    if not path.exists():
        return None
    bdir = ROOT / "data" / "backups"
    bdir.mkdir(parents=True, exist_ok=True)
    name = f"{path.stem}.{today()}{('-' + tag) if tag else ''}{path.suffix}"
    dest = bdir / name
    if not dest.exists():
        shutil.copy2(path, dest)
    olds = sorted(bdir.glob(f"{path.stem}.*{path.suffix}"))
    for old in olds[:-keep]:
        try:
            old.unlink()
        except OSError:
            pass  # deletion may be disabled in this folder; leaving an old backup is harmless
    return dest


RESPONDED_STATUSES = {"Screening", "Interviewing", "Final round", "Offer", "Accepted"}
INTERVIEW_WORDS = ("screen", "interview", "round", "panel", "onsite", "on-site", "loop")


def is_application(r: dict) -> bool:
    """An application the user sent. A recruiter who reached out first (channel Inbound) is counted separately."""
    return bool(r.get("applied_date")) and (r.get("channel") or "").lower() != "inbound"


def responded(r: dict) -> bool:
    """A person engaged: a screen or later, or a no that came after at least one conversation. Every tool's response
    rate uses this one test (tracker stats, review, insights, the dashboard)."""
    if r.get("status") in RESPONDED_STATUSES:
        return True
    notes = (r.get("notes") or "").lower()
    return r.get("status") in ("Rejected", "Withdrawn", "Declined", "Ghosted", "Closed") and (
        bool((r.get("interviews") or "").strip()) or any(w in notes for w in INTERVIEW_WORDS))


def norm(s: str) -> str:
    s = (s or "").lower().replace("&", " and ")
    s = re.sub(r"[^a-z0-9 ]+", " ", s)
    stop = {"inc", "llc", "ltd", "corp", "corporation", "co", "company", "the", "plc", "holdings"}
    return " ".join(w for w in s.split() if w not in stop)


def similar(a: str, b: str) -> float:
    """Token-set similarity in [0, 1] for role titles and company names."""
    ta, tb = set(norm(a).split()), set(norm(b).split())
    if not ta or not tb:
        return 0.0
    return len(ta & tb) / len(ta | tb)
