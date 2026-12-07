#!/usr/bin/env python3
"""Re-run the panel's tool-level findings against the current tools (no Claude run needed).

  python3 evals/panel/repro.py [dest-dir]

Builds fresh sandboxes with build_panel.py, then for every persona:
  - "Is this real?" on every posting and email, against postings/expected.json (P02)
  - the master resume through `checks.py resume` (P01, P03, P08)
  - doctor, run_plan and replies, which must run cleanly (P09, P12, P28, P29)
  - offer_compare where the persona has offers (P07)
Prints one line per check and a summary; exits 1 when an expected verdict is missed.
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent


def run(ws: Path, tool: str, *args, stdin=None):
    return subprocess.run([sys.executable, f"tools/{tool}.py", *map(str, args)], cwd=ws, capture_output=True,
                          text=True, input=stdin, timeout=120)


def main(argv):
    dest = Path(argv[0]) if argv else Path(tempfile.mkdtemp(prefix="panel-repro-"))
    subprocess.run([sys.executable, str(HERE / "build_panel.py"), str(dest)], check=True, capture_output=True)
    misses, total = [], 0
    for ws in sorted(p for p in dest.iterdir() if p.is_dir()):
        exp_path = ws / "inbox" / "postings-expected.json"
        exp = json.loads(exp_path.read_text()) if exp_path.exists() else {"postings": {}, "emails": {}}
        print(f"\n== {ws.name}")
        for name, want in exp.get("postings", {}).items():
            f = ws / "inbox" / "postings" / name
            if not f.exists() or not isinstance(want, dict) or not want.get("legit"):
                continue
            got = run(ws, "checks", "legit", f"inbox/postings/{name}").stdout.splitlines()[0].rsplit(": ", 1)[-1]
            total += 1
            ok = got == want["legit"] or (want["legit"] != "Possible scam" and got not in ("Possible scam",)
                                          and want["legit"] in ("Looks real", "Unclear") and got in ("Looks real", "Unclear"))
            print(f"  {'ok  ' if ok else 'MISS'} legit {name}: {got} (expected {want['legit']})")
            if not ok:
                misses.append(f"{ws.name} {name}: {got} vs {want['legit']}")
        for name, want in exp.get("emails", {}).items():
            f = ws / "inbox" / "emails" / name
            if not f.exists() or not isinstance(want, str):
                continue
            scam = want.lower().startswith("possible scam")
            legit_word = want.lower().startswith("legit")
            if not (scam or legit_word):
                continue
            got = run(ws, "checks", "legit", "-", stdin=f.read_text()).stdout.splitlines()[0].rsplit(": ", 1)[-1]
            total += 1
            ok = (got == "Possible scam") == scam
            print(f"  {'ok  ' if ok else 'MISS'} email {name}: {got} (expected {'Possible scam' if scam else 'not a scam'})")
            if not ok:
                misses.append(f"{ws.name} {name}: {got}")
        if (ws / "resume" / "master-resume.md").exists():
            r = run(ws, "checks", "resume", "resume/master-resume.md")
            lines = [l.strip() for l in r.stdout.splitlines()[1:] if l.strip()]
            print(f"  info resume check: {len(lines)} finding(s)" + "".join(f"\n       {l[:110]}" for l in lines[:6]))
        for tool, args in (("doctor", ()), ("run_plan", ()), ("tracker", ("replies",)), ("tracker", ("followups",))):
            r = run(ws, tool, *args)
            total += 1
            ok = r.returncode in (0, 1) and "Traceback" not in r.stderr
            print(f"  {'ok  ' if ok else 'MISS'} {tool} {' '.join(args)}: exit {r.returncode}")
            if tool == "run_plan":
                print("       " + " | ".join(l for l in r.stdout.splitlines()))
            if not ok:
                misses.append(f"{ws.name} {tool} {args}: {r.stderr.strip().splitlines()[-1] if r.stderr.strip() else r.returncode}")
        offers = ws / "data" / "offers.csv"
        if offers.exists() and len(offers.read_text().strip().splitlines()) > 1:
            r = run(ws, "offer_compare")
            warn = [l for l in r.stdout.splitlines() if l.startswith(("WARN", "ERROR"))]
            vs = [l for l in r.stdout.splitlines() if "target base" in l or "your floor" in l]
            print(f"  info offers: {len(warn)} warning(s)" + "".join(f"\n       {l[:140]}" for l in warn + vs[:3]))
    print(f"\n{total - len(misses)} of {total} checks as expected")
    for m in misses:
        print("  MISS", m)
    return 1 if misses else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
