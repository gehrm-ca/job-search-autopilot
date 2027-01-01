"""The ChatGPT version (1.12.0): the directory edition's text, OpenAI's limits, and a listing Claude never reads."""
from __future__ import annotations

import io
import json
import re
import subprocess
import sys
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
import build_chatgpt_edition as build  # noqa: E402

OUT = REPO / "chatgpt" / "buzz-me-in"
TEXT = [p for p in OUT.rglob("*") if p.suffix in (".md", ".json")]


def test_the_built_files_are_current_and_within_openai_s_limits():
    r = subprocess.run([sys.executable, str(REPO / "scripts" / "build_chatgpt_edition.py"), "--check"], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout


def test_the_same_skills_and_references_as_the_directory_edition():
    ours = {p.relative_to(OUT).as_posix() for p in (OUT / "skills").rglob("*.md")}
    theirs = {p.relative_to(build.SOURCE).as_posix() for p in (build.SOURCE / "skills").rglob("*.md")}
    assert ours == theirs and len([x for x in ours if x.endswith("SKILL.md")]) == 8


def test_no_code_no_server_and_no_other_assistant_s_name():
    assert {p.suffix for p in OUT.rglob("*") if p.is_file()} <= {".md", ".json", ".png", ""}
    assert not [p for p in OUT.rglob("*") if p.name in ("mcp.json", ".mcp.json", ".app.json", "hooks.json")]
    for p in (OUT / "skills").rglob("*.md"):
        assert not re.search(r"Claude|Anthropic", p.read_text(encoding="utf-8")), p.name
    assert "mcpServers" not in (OUT / ".codex-plugin" / "plugin.json").read_text(encoding="utf-8")


def test_a_swapped_name_still_reads_as_a_sentence():
    assert build.neutral("Claude drafts. Claude never sends; the user asks Claude.") == (
        "The assistant drafts. The assistant never sends; the user asks the assistant.")
    for p in TEXT:
        assert not re.search(r"[.!?] the assistant\b", p.read_text(encoding="utf-8")), p.name


def test_it_never_sends_or_submits():
    text = (OUT / "skills" / "networking-and-referrals" / "SKILL.md").read_text(encoding="utf-8")
    assert "Every note is a draft: the user sends it" in text and "and no others" in text
    assert "never submits an application" in (OUT / "skills" / "job-application" / "SKILL.md").read_text(encoding="utf-8")


def test_chatgpt_and_claude_each_read_their_own_listing():
    ours = json.loads((REPO / ".agents" / "plugins" / "marketplace.json").read_text(encoding="utf-8"))
    entry, = ours["plugins"]
    assert (REPO / entry["source"]["path"] / ".codex-plugin" / "plugin.json").is_file()
    assert entry["name"] == json.loads((OUT / ".codex-plugin" / "plugin.json").read_text(encoding="utf-8"))["name"] == "buzz-me-in"
    claude = (REPO / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8")
    assert "buzz-me-in" not in claude and "chatgpt" not in claude.lower()


def test_the_zip_holds_one_folder_with_every_file(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(build, "ZIP", tmp_path / "x.zip")
    assert build.main(["--zip"]) == 0
    with zipfile.ZipFile(io.BytesIO((tmp_path / "x.zip").read_bytes())) as z:
        assert set(z.namelist()) == {"buzz-me-in/" + rel for rel in build.render()}


def test_the_readme_says_it_is_a_beta_and_not_in_the_directory():
    text = (REPO / "README.md").read_text(encoding="utf-8")
    part = text[text.index("## Using ChatGPT?"):text.index("## What's in the repo")]
    assert "beta" in part and "isn't in ChatGPT's own plugin directory" in part and "buzz-me-in-chatgpt.zip" in part
