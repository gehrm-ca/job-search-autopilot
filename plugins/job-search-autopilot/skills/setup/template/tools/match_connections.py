#!/usr/bin/env python3
"""Match your LinkedIn connections to the companies you are targeting (standard library only; no network).

  python3 tools/match_connections.py [path/to/Connections.csv]

Reads LinkedIn's Connections.csv export (default: inbox/Connections.csv), keeps only people whose
current company matches a company in profile/target-companies.csv or a role in data/tracker.csv,
drops the Email column, and writes data/linkedin-matches.csv:

  First Name, Last Name, URL, Company, Position, Connected On, Matched Company

Privacy: the full export never leaves your computer through this script. After a successful run you can
delete inbox/Connections.csv (or keep it outside the job-search folder and pass its path instead).
Companies listed in profile/match-exclude.txt (one per line) are skipped, e.g. your current employer.
"""
import csv, os, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ROOT, load_config, read_csv, norm  # noqa: E402

SRC = Path(sys.argv[1]).expanduser() if len(sys.argv) > 1 else ROOT / "inbox" / "Connections.csv"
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


def main():
    if not SRC.exists():
        sys.exit(f"Connections file not found: {SRC}\n"
                 "Request it from LinkedIn: Settings > Data privacy > Get a copy of your data > Connections.\n"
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


if __name__ == "__main__":
    main()
