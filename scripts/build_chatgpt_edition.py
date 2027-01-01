#!/usr/bin/env python3
"""Build the ChatGPT version (chatgpt/buzz-me-in) from the directory edition, so one text serves both.

  python3 scripts/build_chatgpt_edition.py            write chatgpt/buzz-me-in
  python3 scripts/build_chatgpt_edition.py --check    exit 1 if it isn't current, or breaks one of OpenAI's limits
  python3 scripts/build_chatgpt_edition.py --zip      also write dist/buzz-me-in-chatgpt.zip, for Plugins > Add ZIP file

ChatGPT's desktop app and Codex find it through .agents/plugins/marketplace.json. Claude reads .claude-plugin/ and never
sees it. Never edit the built files: change the directory edition, or a rewrite below. OpenAI asks for wording that
doesn't name another assistant, so "Claude" becomes "the assistant". Standard library only.
"""
from __future__ import annotations

import json
import re
import sys
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SOURCE = REPO / "directory" / "job-search-autopilot"
OUT = REPO / "chatgpt" / "buzz-me-in"
ZIP = REPO / "dist" / "buzz-me-in-chatgpt.zip"
URL = "https://github.com/gehrm-ca/job-search-autopilot"

# Lines where swapping the word isn't enough: (file, [(text in the directory edition, text here)])
REWRITES = {
    "skills/job-search-setup/SKILL.md": [
        ('(in the Claude desktop app: the + menu, then "Add folder")',
         "(if this app can work in a folder on their computer; if it can't, keep the work in the chat)"),
        ("What Claude reads to do the work is processed by Anthropic, like any Claude conversation. It changes none of their Claude settings.",
         "What the assistant reads to do the work is processed by the company that runs this app, like any conversation here. "
         "It changes none of their settings."),
    ],
    "skills/find-jobs/SKILL.md": [
        ("(Claude on their computer, with that folder picked)", "(this app on their computer, with that folder picked)"),
        ("Open Claude on your computer, pick your Job Search folder", "Open this app on your computer, pick your Job Search folder"),
    ],
    "skills/job-search-setup/references/file-templates.md": [("What to say to Claude", "What to say")],
}
ABOUT = (
    "A referral is someone inside buzzing you in, and it is worth far more than one more cold resume. Name the companies you "
    "want. This plugin works out who can get you into each one, from the people you name, your sent email and your LinkedIn "
    "connections, and drafts the referral, intro and catch-up asks. Then it tailors a resume from your own career story, using "
    "only numbers you approved, and helps with applications, interview prep and offers.\n\n"
    'You can start in any chat with nothing set up: say "help me find a job", "who can get me in?" or "tailor my resume for '
    'this posting".\n\n'
    "You send every note and submit every application. It is eight skills written as plain instructions, with no code and no "
    "server. Checks are done by reading, so read what it writes before you send it. It can't promise interviews or offers.")


def neutral(text: str) -> str:
    text = text.replace(" in this edition", "")
    start = r"(^|[.!?|] |\*\* |^- |\d\. |> )"                 # where a sentence or a line begins
    text = re.sub(start + r"Claude\b", r"\1The assistant", text, flags=re.M)
    return re.sub(r"\bClaude\b", "the assistant", text)


def manifest(version: str) -> dict:
    return {
        "name": "buzz-me-in", "version": version,
        "description": "Find a job through people you know: referral asks, honest tailored resumes, interview prep and offers. You send every note.",
        "author": {"name": "Buzz Me In"}, "homepage": URL, "repository": URL, "license": "MIT",
        "keywords": ["job search", "resume", "cover letter", "networking", "referrals", "interview prep", "career"],
        "skills": "./skills/",
        "interface": {
            "displayName": "Buzz Me In: Job Search", "shortDescription": "Get in through people you know",
            "longDescription": ABOUT, "developerName": "Buzz Me In", "category": "Productivity",
            "capabilities": ["Work out who can get you into a company", "Draft referral, intro and follow-up notes",
                             "Find current openings and screen out likely scams", "Tailor a resume and cover letter to one posting",
                             "Prepare for interviews and compare offers"],
            "websiteURL": URL, "supportURL": URL + "/issues", "privacyPolicyURL": URL + "/blob/main/PRIVACY.md",
            "defaultPrompt": ["Help me find a job.", "Who can get me in at a company I want to work for?", "Tailor my resume for this posting."],
            "brandColor": "#18325C", "brandColorDark": "#F2A93B", "composerIcon": "./assets/icon.png", "logo": "./assets/icon.png"}}


def render() -> dict:
    """Every file of the ChatGPT version: path -> bytes."""
    version = json.loads((SOURCE / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))["version"]
    out = {}
    for p in sorted((SOURCE / "skills").rglob("*.md")):
        rel, text = p.relative_to(SOURCE).as_posix(), p.read_text(encoding="utf-8")
        for old, new in REWRITES.get(rel, []):
            if text.count(old) != 1:
                sys.exit(f"{rel}: expected once, found {text.count(old)} times: {old[:80]}\nUpdate the rewrite in {Path(__file__).name}.")
            text = text.replace(old, new)
        out[rel] = neutral(text).encode("utf-8")
    out[".codex-plugin/plugin.json"] = (json.dumps(manifest(version), indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    out["README.md"] = (f"# Buzz Me In: Job Search\n\nVersion {version}, for ChatGPT (beta). Written instructions, with no code. "
                        f"How to add it: {URL}#using-chatgpt\n\n{ABOUT}\n\nBuilt from the Claude version by "
                        "scripts/build_chatgpt_edition.py; changes made here are overwritten.\n").encode("utf-8")
    out["assets/icon.png"] = (SOURCE / ".claude-plugin" / "icon.png").read_bytes()
    out["LICENSE"] = (SOURCE / "LICENSE").read_bytes()
    return out


def problems(files: dict) -> list:
    """OpenAI's published limits (developers.openai.com/plugins, read 2027-01-01) and wording left from the Claude version."""
    bad, ui = [], json.loads(files[".codex-plugin/plugin.json"])["interface"]
    for key, most in (("displayName", 30), ("shortDescription", 30), ("longDescription", 4000), ("developerName", 80)):
        if not 0 < len(ui[key]) <= most:
            bad.append(f"{key}: {len(ui[key])} characters, at most {most}")
    if len(ui["defaultPrompt"]) > 3 or any(len(x) > 128 for x in ui["defaultPrompt"]):
        bad.append("defaultPrompt: at most three, 128 characters each")
    if any(len(x) > 120 for x in ui["capabilities"]):
        bad.append("capabilities: 120 characters each")
    for rel, data in files.items():
        if rel.endswith("/SKILL.md"):
            head = data.decode("utf-8").split("---")[1]
            name = re.search(r"^name: (.+)$", head, re.M).group(1)
            about = re.search(r'^description: "(.*)"$', head, re.M).group(1)
            if len("buzz-me-in:" + name) > 64 or not 0 < len(about) <= 1024:
                bad.append(f"{rel}: name or description too long")
        if rel.startswith("skills/"):
            bad += [f"{rel}:{n}: {m.group(0)}" for n, line in enumerate(data.decode("utf-8").splitlines(), 1)
                    for m in re.finditer(r"Claude|Anthropic", line)]
    return bad


def main(argv) -> int:
    files = render()
    bad = problems(files)
    have = {p.relative_to(OUT).as_posix(): p.read_bytes() for p in OUT.rglob("*") if p.is_file() and p.name != ".DS_Store"} if OUT.exists() else {}
    if "--check" in argv:
        bad += [f"not current: {r}" for r in sorted(set(files) | set(have)) if files.get(r) != have.get(r)]
    if bad:
        print("\n".join(bad))
        return 1
    if "--check" in argv:
        print("ChatGPT version: current, and within OpenAI's limits")
        return 0
    for rel in set(have) - set(files):
        (OUT / rel).unlink()
    for rel, data in files.items():
        (OUT / rel).parent.mkdir(parents=True, exist_ok=True)
        (OUT / rel).write_bytes(data)
    print(f"ChatGPT version: wrote {len(files)} files")
    if "--zip" in argv:
        ZIP.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as z:
            for rel in sorted(files):
                info = zipfile.ZipInfo("buzz-me-in/" + rel, date_time=(2026, 1, 1, 0, 0, 0))
                info.external_attr, info.compress_type = 0o644 << 16, zipfile.ZIP_DEFLATED
                z.writestr(info, files[rel])
        print(f"wrote {ZIP}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
