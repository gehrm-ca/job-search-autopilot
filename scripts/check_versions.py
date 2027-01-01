#!/usr/bin/env python3
"""Fail unless every place that states the plugin version agrees.

  python3 scripts/check_versions.py [--tag v1.2.0]

Checks plugins/job-search-autopilot/.claude-plugin/plugin.json, the marketplace entry in
.claude-plugin/marketplace.json, the workspace template's settings/config.json, the "Version x.y.z."
line in the plugin README, the directory edition's plugin.json and README (directory/job-search-autopilot),
the ChatGPT version's plugin.json (chatgpt/buzz-me-in), and the newest heading in CHANGELOG.md. With --tag (a release), the tag
must match too.
"""
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PLUGIN = REPO / "plugins" / "job-search-autopilot"
EDITION = REPO / "directory" / "job-search-autopilot"


def versions():
    v = {}
    v["plugin.json"] = json.loads((PLUGIN / ".claude-plugin" / "plugin.json").read_text())["version"]
    mk = json.loads((REPO / ".claude-plugin" / "marketplace.json").read_text())
    v["marketplace.json"] = next((p.get("version") for p in mk["plugins"] if p["name"] == "job-search-autopilot"), None)
    v["template config"] = json.loads((PLUGIN / "skills" / "setup" / "template" / "settings" / "config.json").read_text())["version"]
    m = re.search(r"^Version (\d+\.\d+\.\d+)\.$", (PLUGIN / "README.md").read_text(), re.M)
    v["plugin README"] = m.group(1) if m else None
    v["directory plugin.json"] = json.loads((EDITION / ".claude-plugin" / "plugin.json").read_text())["version"]
    m = re.search(r"^Version (\d+\.\d+\.\d+)\.", (EDITION / "README.md").read_text(), re.M)
    v["directory README"] = m.group(1) if m else None
    v["ChatGPT plugin.json"] = json.loads((REPO / "chatgpt" / "buzz-me-in" / ".codex-plugin" / "plugin.json").read_text())["version"]
    m = re.search(r"^## \[?(\d+\.\d+\.\d+)", (REPO / "CHANGELOG.md").read_text(), re.M)
    v["CHANGELOG.md"] = m.group(1) if m else None
    return v


def main(argv):
    v = versions()
    if "--tag" in argv:
        v["tag"] = argv[argv.index("--tag") + 1].lstrip("v")
    ok = len(set(v.values())) == 1 and None not in v.values()
    for k, x in v.items():
        print(f"{k:<24}{x}")
    print("versions agree" if ok else "VERSION MISMATCH")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
