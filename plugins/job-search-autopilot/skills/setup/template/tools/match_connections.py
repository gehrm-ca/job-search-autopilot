#!/usr/bin/env python3
"""Match your LinkedIn connections to the companies you are targeting (standard library only; no network).

  python3 tools/match_connections.py [path/to/Connections.csv]
  python3 tools/match_connections.py --status      is a full export on file? (exit 1 = request one)

Reads LinkedIn's Connections.csv export (default: inbox/Connections.csv, else the newest kept copy in
data/private/), keeps only people whose current company matches a company in profile/target-companies.csv
or a role in data/tracker.csv, drops the Email column, and writes data/linkedin-matches.csv:

  First Name, Last Name, URL, Company, Position, Connected On, Matched Company

From December 20, 2026 LinkedIn's export leaves out each connection's company, title and email (names,
profile links and connection dates stay). So a full export taken before then can't be made again: a file
read from inbox/ is moved to data/private/Connections-<date>.csv and kept, and a names-only file is
explained instead of matching no one. data/linkedin-export.json records what was read.

Privacy: the export never leaves your computer through this script, and "send feedback" never includes
data/private/. Companies listed in profile/match-exclude.txt (one per line) are skipped, e.g. your current
employer.
"""
import csv, datetime as dt, json, os, re, shutil, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ROOT, load_config, read_csv, norm, today  # noqa: E402

INBOX = ROOT / "inbox" / "Connections.csv"
PRIVATE = ROOT / "data" / "private"
META = ROOT / "data" / "linkedin-export.json"
CUTOFF = "2026-12-20"          # LinkedIn's export drops company, title and email from this date
FRESH_DAYS = 60                 # a full export older than this misses recent job changes
HOW = "Settings & Privacy > Data privacy > Get a copy of your data > Connections"
OUT = ROOT / "data" / "linkedin-matches.csv"
EXCLUDE = ROOT / "profile" / "match-exclude.txt"
STOP = {"group", "technologies", "labs", "ai", "and", "global", "international", "usa", "us"}


def key(s):
    return " ".join(w for w in norm(s).split() if w not in STOP)


def targets():
    names = []
    _, rows = read_csv(ROOT / "profile" / "target-companies.csv")
    names += [r.get("company", "") for r in rows]
    _, rows = read_csv(ROOT / "data" / "tracker.csv")
    names += [r.get("company", "") for r in rows if r.get("status") not in ("Skipped", "Closed", "Rejected", "Withdrawn")]
    keys = []
    for line in names:
        line = (line or "").strip()
        if not line:
            continue
        parts = [line] + re.findall(r"\(([^)]+)\)", line) + [re.sub(r"\([^)]*\)", "", line)]
        for p in re.split(r"[/,]", " / ".join(parts)):
            k = key(p)
            if len(k) >= 3:
                keys.append((k, line))
    return keys


def read_connections(path):
    lines = path.read_text(encoding="utf-8-sig", errors="ignore").splitlines()
    start = next((i for i, l in enumerate(lines) if l.startswith("First Name")), None)
    if start is None:
        sys.exit("This does not look like LinkedIn's Connections.csv (no 'First Name' header row).")
    return list(csv.DictReader(lines[start:]))


def is_full(rows) -> bool:
    """A full export names each connection's company; a names-only one (from Dec 20, 2026) doesn't."""
    return bool(rows) and sum(1 for r in rows if (r.get("Company") or "").strip()) >= max(1, len(rows) // 5)


def kept_exports() -> list:
    return sorted(PRIVATE.glob("Connections-*.csv")) if PRIVATE.exists() else []


def default_source():
    if INBOX.exists():
        return INBOX
    kept = kept_exports()
    full = [k for k in kept if "names-only" not in k.name]
    return (full or kept or [INBOX])[-1]


def status(meta=None, on=None) -> tuple:
    """(code, line): code 1 means the user should request a full export now."""
    meta = meta if meta is not None else (json.loads(META.read_text()) if META.exists() else {})
    on = on or today()
    if not meta.get("full") and meta.get("last_full"):
        meta = meta["last_full"]           # a names-only read doesn't hide a full export kept earlier
    full, when = meta.get("full"), meta.get("file_date", "")
    if on < CUTOFF:
        if not full:
            return 1, (f"LinkedIn: request your full Connections export before Dec 20, 2026 ({HOW}). After that date "
                       "LinkedIn leaves out companies and titles, and a full copy can't be made again.")
        age = (dt.date.fromisoformat(on) - dt.date.fromisoformat(when)).days if when else 0
        if age > FRESH_DAYS:
            return 1, (f"LinkedIn: your full Connections export is from {when}. A fresh one before Dec 20, 2026 keeps "
                       "companies current; after that date exports leave them out.")
        return 0, f"LinkedIn: full Connections export from {when} kept"
    if full:
        return 0, f"LinkedIn: full Connections export from {when} kept (companies as of that date)"
    return 0, ("LinkedIn: exports since Dec 20, 2026 leave out companies and titles, so connections are matched "
               "only where you or your email confirm where they work")


def main():
    if "--status" in sys.argv[1:]:
        code, line = status()
        print(line)
        return code
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    SRC = Path(args[0]).expanduser() if args else default_source()
    if not SRC.exists():
        sys.exit(f"Connections file not found: {SRC}\n"
                 f"Request it from {HOW}.\n"
                 "When the email arrives, download it and drop Connections.csv into the inbox folder.")
    keys = targets()
    if not keys:
        sys.exit("No target companies yet: add some to profile/target-companies.csv first.")
    excl = set()
    if EXCLUDE.exists():
        excl = {key(l) for l in EXCLUDE.read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")}
    emp = ((load_config().get("situation") or {}).get("quiet_search") or {}).get("current_employer", "")
    if emp.strip():
        excl.add(key(emp))       # a quiet search never matches connections at the current employer
    rows = read_connections(SRC)
    full = is_full(rows)
    file_date = dt.date.fromtimestamp(SRC.stat().st_mtime).isoformat()
    kept = SRC
    if SRC == INBOX:                          # keep it: a full export can't be made again after Dec 20, 2026
        PRIVATE.mkdir(parents=True, exist_ok=True)
        kept = PRIVATE / f"Connections-{file_date}{'' if full else '-names-only'}.csv"
        shutil.move(str(SRC), str(kept))
    META.parent.mkdir(parents=True, exist_ok=True)
    old = json.loads(META.read_text()) if META.exists() else {}
    record = {"file": str(kept.relative_to(ROOT)) if kept.is_relative_to(ROOT) else str(kept),
              "file_date": file_date, "read": today(), "full": full, "rows": len(rows),
              "with_company": sum(1 for r in rows if (r.get("Company") or "").strip())}
    if not full:
        prev = old if old.get("full") else old.get("last_full")
        if prev:
            record["last_full"] = {k: v for k, v in prev.items() if k != "last_full"}
    META.write_text(json.dumps(record, indent=1))
    if not full:
        print(f"Read {len(rows)} connection{'' if len(rows) == 1 else 's'}, but this export has no companies or titles: LinkedIn leaves them out of "
              "exports from Dec 20, 2026. Names and profile links are kept"
              + (f" in {kept.relative_to(ROOT)}" if kept != SRC else "") + ". "
              + (f"Your full export from {record['last_full']['file_date']} is still kept and used for matching. "
                 if record.get("last_full") else
                 "If you have an export from before that date, drop it in the inbox too; otherwise say who works where, "
                 "and those people are matched."))
        return 3
    out = []
    for r in rows:
        comp = key(r.get("Company", "") or "")
        if not comp or comp in excl:
            continue
        padded = f" {comp} "
        hit = next((t for k, t in keys if f" {k} " in padded or comp == k), None)
        if hit:
            out.append({"First Name": r.get("First Name", ""), "Last Name": r.get("Last Name", ""),
                        "URL": r.get("URL", ""), "Company": r.get("Company", ""), "Position": r.get("Position", ""),
                        "Connected On": r.get("Connected On", ""), "Matched Company": hit})
    fields = ["First Name", "Last Name", "URL", "Company", "Position", "Connected On", "Matched Company"]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    tmp = OUT.with_suffix(".tmp")
    with tmp.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(out)
    os.replace(tmp, OUT)
    companies = len({o["Matched Company"] for o in out})
    print(f"Read {len(rows)} connections; {len(out)} work at {companies} of your target companies "
          f"-> {OUT.relative_to(ROOT)} (emails dropped).")
    if kept != SRC:
        print(f"Kept the full export as {kept.relative_to(ROOT)}: LinkedIn exports after Dec 20, 2026 leave out "
              "companies and titles, so this copy can't be made again. Don't delete it.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
