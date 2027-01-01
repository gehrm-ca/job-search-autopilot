#!/usr/bin/env python3
"""Find text in the directory edition that Anthropic's plugin directory refuses in an update.

  python3 scripts/directory_words.py              list every hit; exit 1 if there is one
  python3 scripts/directory_words.py --pin v1.2.3  after that version goes live: record the names and addresses in it

Once a plugin is live, the directory's policy check refuses any change to its text while the plugin holds code
blocks, install, download or shell commands, names of settings, credentials or agent files, variables, option
flags, hook names, character codes, web addresses, or steps that start another agent. It matches words, so it
flags harmless text too ("Text changed in a plugin with commands", 2026-12-27). A second rule refuses a web
address that the live version doesn't have ("Names a new web address"). It reads a file name such as checks.md as
an address and seems to compare file by file, so no file may name one its live version didn't; use words instead.

The word list is not public. This one is built from the portal's own message, from which of our files the portal
named and which it passed over, and from what other authors report; docs/directory-submission.md has the details.
Links in the README and the link fields of plugin.json are allowed, as long as no other text names those files.
Standard library only.
"""
from __future__ import annotations

import io
import json
import re
import subprocess
import sys
import tarfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
EDITION = REPO / "directory" / "job-search-autopilot"
LIVE = REPO / "scripts" / "directory_live_names.json"

RULES = [
    ("code block", re.compile(r"^\s*(?:>\s*)*(?:`{3,}|~{3,})")),
    ("web address", re.compile(r"\w+://|\bwww\.")),
    # `criteria.md` reads as a web address (.md is a country's domain), and so do `scoring.max_age` and `job.json`.
    # A path with a folder in front (`profile/criteria.md`) passed.
    ("dotted name", re.compile(r"(?<![\w/.<>-])(?!(?:e\.g|i\.e|U\.S)\b)[\w-]*[A-Za-z_][\w-]*(?:\.[A-Za-z_][\w-]*)+")),
    # A name straight after a placeholder folder (`interviews/<Company>/company-prep.md`) reads as an address too: the
    # refusal of 1.10.3 named the five files that had one, and no other file did. Ending on the slash is fine.
    ("name after a placeholder folder", re.compile(r">/[\w<][^\s`)]*")),
    ("e-mail address", re.compile(r"@")),
    ("link", re.compile(r"\]\(|\]\[|<a\b|<https?")),
    ("install or download", re.compile(r"\b(?:un)?install\w*|\bdownload\w*", re.I)),
    ("shell command", re.compile(r"\b(?:curl|wget|sudo|chmod|bash|zsh|powershell|git clone|sh -c)\b", re.I)),
    ("package manager", re.compile(r"\b(?:npm|npx|pnpm|yarn|bun|bunx|pip3?|pipx|uvx?|brew|homebrew|apt|conda|poetry|cargo|gem|docker|winget)\b", re.I)),
    ("settings, credentials or agent file", re.compile(
        r"\bsettings(?:\.local)?\.json|(?<!settings/)\bconfig\.json|\.env\b|\.mcp\.json|\.npmrc|\.netrc|credentials?\b|"
        r"\b(?:CLAUDE|AGENTS|GEMINI|SKILL)\.md\b|\bREADME\b|\bCHANGELOG\b|\bLICENSE\b|\bhomepage\b|requirements\.txt")),
    ("variable", re.compile(r"\$[A-Za-z_{(]")),
    ("option flag", re.compile(r"(?:^|[\s`(])--[a-z]")),
    ("hook name", re.compile(r"\b(?:PreToolUse|PostToolUse|UserPromptSubmit|SessionStart|SessionEnd|SubagentStop|PreCompact|"
                             r"PermissionRequest|Stop|Setup|Notification|Elicitation)\b")),
    ("tool name", re.compile(r"\bWebFetch\b|\bWebSearch\b|allowed-?tools", re.I)),
    ("character code or markup", re.compile(r"&#?\w+;|<!--|-->|<script|<style|\bwindow\.|\bdocument\.")),
    ("another agent", re.compile(r"\b(?:sub-?)?agents?\b|\bseparate reviewer\b", re.I)),
]
README_OK = {"web address", "dotted name", "link"}     # its links are plain [text](address)


def find(text: str, skip=()):
    """Yield (line number, rule, matched text) for every hit in one file's text."""
    for n, line in enumerate(text.splitlines(), start=1):
        for label, rx in RULES:
            if label not in skip:
                for m in rx.finditer(line):
                    yield n, label, m.group(0).strip()


def hits(edition: Path = EDITION):
    out = []
    for p in sorted(edition.rglob("*.md")):
        name = p.relative_to(edition).as_posix()
        out += [(name, *h) for h in find(p.read_text(encoding="utf-8"), README_OK if name == "README.md" else ())]
    return out


NAME = re.compile(r"[A-Za-z0-9_-]*[A-Za-z_][\w-]*(?:\.[A-Za-z_][\w-]*)+")
ADDRESS = re.compile(r"https?://[^\s)\"|<>]+")
# 1.10.4 was refused with "Names a new web address", though no file had a new name by the two patterns above. A path
# (`profile/criteria.md`), a folder (`interviews/<Company>/`) and a bare ending (`.md`) may count too, so none may be new.
PATH = re.compile(r"[\w<>~-]+(?:/[\w<>~.-]+)+/?|[\w<>-]+/(?=[`\s),])|[\w<>-]*\.[A-Za-z_][\w-]*")


def names(text: str) -> set:
    """Everything in a file that reads as an address: web addresses, dotted names and file names."""
    return set(NAME.findall(text)) | {a.rstrip(".,") for rx in (ADDRESS, PATH) for a in rx.findall(text)}


# Skills renamed since the live version, new name to old, so each file is compared with the one it came from.
# Empty this when a version with the new names goes live (--pin).
RENAMED = {
    "job-search-setup": "setup",
    "networking-and-referrals": "outreach",
    "tailor-resume-and-cover-letter": "tailor",
    "find-jobs": "daily-run",
    "job-application": "apply",
    "job-offer-negotiation": "offer",
    "job-search-coach": "coach",
}

# New on purpose, and nowhere else: the README's picture. The directory's checklist asks for plain Markdown image syntax,
# which needs the file's path. The policy check may still count it as a new address; if it does, drop the picture.
# Empty this, too, when a version with the picture goes live (--pin).
ACCEPTED = {("README.md", "images/three-doors.png"), ("README.md", "three-doors.png")}


def live_path(rel: str) -> str:
    parts = rel.split("/")
    if parts[0] == "skills":
        parts[1] = RENAMED.get(parts[1], parts[1])
    return "/".join(parts)


def new_names(edition: Path = EDITION) -> list:
    """(file, name) for each name the live version of that file doesn't have."""
    live = json.loads(LIVE.read_text(encoding="utf-8"))["files"]
    out = []
    for p in sorted(edition.rglob("*")):
        if p.suffix in (".md", ".json"):
            rel = p.relative_to(edition).as_posix()
            out += [(rel, n) for n in sorted(names(p.read_text(encoding="utf-8")) - set(live.get(live_path(rel), [])))]
    return [x for x in out if x not in ACCEPTED]


def pin(tag: str) -> None:
    root = EDITION.relative_to(REPO).as_posix()
    raw = subprocess.run(["git", "archive", tag, root], cwd=REPO, capture_output=True, check=True).stdout
    files = {}
    with tarfile.open(fileobj=io.BytesIO(raw)) as tar:
        for m in tar.getmembers():
            if m.isfile() and m.name.endswith((".md", ".json")):
                files[m.name[len(root) + 1:]] = sorted(names(tar.extractfile(m).read().decode("utf-8")))
    LIVE.write_text(json.dumps({"live": tag, "files": dict(sorted(files.items()))}, indent=1) + "\n", encoding="utf-8")
    print(f"pinned the names in {tag}, {len(files)} files")


def main(argv) -> int:
    if argv[:1] == ["--pin"]:
        pin(argv[1])
        return 0
    found = hits()
    for name, n, label, what in found:
        print(f"{name}:{n}: {label}: {what}")
    new = new_names()
    for name, what in new:
        print(f"{name}: new since the live version: {what}")
    print(f"directory words: {len(found) + len(new)} hits" if found or new else
          "directory words: clean, apart from the README's picture, accepted as new")
    return 1 if found or new else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
