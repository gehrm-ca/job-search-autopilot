#!/usr/bin/env python3
"""Build the uploadable plugin zip (the plugin folder's contents at the zip's root).

  python3 scripts/build_zip.py [--out dist/job-search-autopilot.zip]
  python3 scripts/build_zip.py --compare job-search-autopilot.zip   # a release zip against this checkout

For people who install with Customize > Plugins > Add > Upload plugin instead of the GitHub marketplace.
Leaves out caches and OS clutter, and sets fixed names, order, timestamps and modes, so the same source gives
the same files. The compressed bytes can still differ between machines (zlib builds compress differently), so
--compare checks a downloaded zip file by file against the checkout: check out the release's tag first.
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


def compare(zpath):
    """Every file in the zip, and only those, with the same contents and modes as this checkout would build."""
    want = {rel.as_posix(): (p.read_bytes(), 0o755 if p.suffix in (".command", ".sh") else 0o644) for p, rel in files()}
    problems = []
    with zipfile.ZipFile(zpath) as z:
        have = {i.filename: i for i in z.infolist() if not i.is_dir()}
        for name in sorted(set(want) - set(have)):
            problems.append(f"missing from the zip: {name}")
        for name in sorted(set(have) - set(want)):
            problems.append(f"not in this checkout: {name}")
        for name in sorted(set(want) & set(have)):
            data, mode = want[name]
            if z.read(name) != data:
                problems.append(f"different contents: {name}")
            elif (have[name].external_attr >> 16) & 0o777 != mode:
                problems.append(f"different mode: {name}")
    return problems, len(want)


if __name__ == "__main__":
    if "--compare" in sys.argv:
        problems, n = compare(Path(sys.argv[sys.argv.index("--compare") + 1]))
        print("\n".join(problems) if problems else f"same {n} files, same contents, as this checkout")
        sys.exit(1 if problems else 0)
    out = Path(sys.argv[sys.argv.index("--out") + 1]) if "--out" in sys.argv else REPO / "dist" / "job-search-autopilot.zip"
    print(f"wrote {build(out)}")
