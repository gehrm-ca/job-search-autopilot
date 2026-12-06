#!/usr/bin/env python3
"""Build the uploadable plugin zip (the plugin folder's contents at the zip's root).

  python3 scripts/build_zip.py [--out dist/job-search-autopilot.zip]

For people who install with Customize > Plugins > Add > Upload plugin instead of the GitHub marketplace.
Leaves out caches and OS clutter, and sets fixed timestamps so the same source gives the same zip.
"""
import sys
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PLUGIN = REPO / "plugins" / "job-search-autopilot"
SKIP_DIRS = {"__pycache__", ".pytest_cache", ".DS_Store"}
SKIP_SUFFIX = {".pyc", ".pyo"}


def files():
    for p in sorted(PLUGIN.rglob("*")):
        rel = p.relative_to(PLUGIN)
        if p.is_dir() or any(part in SKIP_DIRS for part in rel.parts) or p.suffix in SKIP_SUFFIX or p.name == ".DS_Store":
            continue
        yield p, rel


def build(out):
    out.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for p, rel in files():
            info = zipfile.ZipInfo(rel.as_posix(), date_time=(2026, 1, 1, 0, 0, 0))
            info.external_attr = (0o755 if p.suffix in (".command", ".sh") else 0o644) << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, p.read_bytes())
    return out


if __name__ == "__main__":
    out = Path(sys.argv[sys.argv.index("--out") + 1]) if "--out" in sys.argv else REPO / "dist" / "job-search-autopilot.zip"
    print(f"wrote {build(out)}")
