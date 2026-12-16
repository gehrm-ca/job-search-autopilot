#!/usr/bin/env python3
"""Write the fingerprints of the workspace tools: plugins/.../template/tools/fingerprints.json.

  python3 scripts/build_manifest.py           rewrite it (run after any change to a file in template/tools/)
  python3 scripts/build_manifest.py --check   exit 1 if it is out of date

`tools/safety.py check` compares a user's tools with this file, so a tool changed after install shows up. The same
fingerprints are in every release's notes, so a user can also check this file against GitHub.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PLUGIN = REPO / "plugins" / "job-search-autopilot"
TOOLS = PLUGIN / "skills" / "setup" / "template" / "tools"
OUT = TOOLS / "fingerprints.json"


def sha256(p: Path) -> str:
    # line endings normalized, so a checkout on Windows gives the same fingerprint
    return hashlib.sha256(p.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def manifest() -> dict:
    version = json.loads((PLUGIN / ".claude-plugin" / "plugin.json").read_text())["version"]
    files = {p.name: sha256(p) for p in sorted(TOOLS.iterdir())
             if p.is_file() and p.name != OUT.name and p.suffix in (".py", ".html", ".json", ".command")}
    return {"version": version, "algorithm": "sha256", "files": files}


def render(m: dict) -> str:
    return json.dumps(m, indent=1, sort_keys=True) + "\n"


if __name__ == "__main__":
    want = render(manifest())
    if "--check" in sys.argv:
        ok = OUT.exists() and OUT.read_text() == want
        print("fingerprints up to date" if ok else "fingerprints out of date: run python3 scripts/build_manifest.py")
        sys.exit(0 if ok else 1)
    OUT.write_text(want)
    print(f"wrote {OUT.relative_to(REPO)} ({len(json.loads(want)['files'])} files)")
