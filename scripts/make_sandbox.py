#!/usr/bin/env python3
"""Create a job-search folder for the made-up test person, from the plugin's template and the fixtures.

  python3 scripts/make_sandbox.py <empty-or-new-folder> [--with-postings] [--with-packages]

The folder gets the workspace template (as setup copies it), the test person's profile, resume and
settings (tests/fixtures/person, with settings/config.patch.json merged into the template config),
and optionally the seven sample postings in inbox/postings/ and the two golden packages in applications/.
Used by the automated tests and by RELEASE-EVAL.md. Standard library only.
"""
import json
import shutil
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
TEMPLATE = REPO / "plugins" / "job-search-autopilot" / "skills" / "setup" / "template"
FIX = REPO / "tests" / "fixtures"


def merge(base, patch):
    for k, v in patch.items():
        if isinstance(v, dict) and isinstance(base.get(k), dict):
            merge(base[k], v)
        else:
            base[k] = v
    return base


def make(dest, postings=False, packages=False):
    dest = Path(dest)
    dest.mkdir(parents=True, exist_ok=True)
    shutil.copytree(TEMPLATE, dest, dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__"))
    person = FIX / "person"
    for src in person.rglob("*"):
        if src.is_file() and src.name != "config.patch.json":
            out = dest / src.relative_to(person)
            out.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, out)
    cfg_path = dest / "settings" / "config.json"
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    merge(cfg, json.loads((person / "settings" / "config.patch.json").read_text(encoding="utf-8")))
    cfg_path.write_text(json.dumps(cfg, indent=2) + "\n", encoding="utf-8")
    if postings:
        (dest / "inbox" / "postings").mkdir(parents=True, exist_ok=True)
        for p in sorted((FIX / "postings").glob("*.md")):
            shutil.copy2(p, dest / "inbox" / "postings" / p.name)
    if packages:
        for kind in ("clean", "defective"):
            for pkg in (FIX / "packages" / kind).iterdir():
                if pkg.is_dir():
                    shutil.copytree(pkg, dest / "applications" / pkg.name, dirs_exist_ok=True)
    return dest


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    d = make(sys.argv[1], "--with-postings" in sys.argv, "--with-packages" in sys.argv)
    print(f"sandbox ready: {d}")
