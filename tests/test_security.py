"""1.7.1, tightened in 1.8.0: what the plugin's code can do, pinned down so a change can't widen it quietly.

Each rule here is also written out for people in SECURITY.md. A failure means a change added a capability:
if it's deliberate, update the allowlist below and SECURITY.md in the same commit, and say why in CHANGELOG.md.
"""
import ast
import json
import re
from pathlib import Path

from conftest import PLUGIN

REPO = PLUGIN.parents[1]
TOOLS = PLUGIN / "skills" / "setup" / "template" / "tools"
PY = sorted(TOOLS.glob("*.py"))

NETWORK_MODULES = {"socket", "ssl", "urllib", "urllib.request", "urllib.parse", "urllib.error", "http", "http.client",
                   "http.server", "ftplib", "smtplib", "poplib", "imaplib", "telnetlib", "xmlrpc", "requests", "httpx",
                   "aiohttp", "websocket", "websockets", "asyncio"}
# Since 1.8.0 (Telegram removed) no tool may talk to the internet. Claude reaches the web with its own tools.
NETWORK_ALLOWED = set()
# Files that may start another program, and what for (SECURITY.md lists the same).
PROCESS_ALLOWED = {
    "build_docs.py": "LibreOffice, to turn a resume or letter into a PDF",
    "proof.py": "the user's own Chrome, Edge or LibreOffice, to print the proof page to PDF; and checks.py",
    "paths.py": "tracker.py, to keep the referral hold in step with an ask",
    "feedback.py": "the plugin's own tools, to gather a redacted report",
}
# Every web address the plugin's files mention, and why.
DOMAINS = {
    "www.linkedin.com": "links the user opens themselves; read-only LinkedIn pages within a page budget",
    "github.com": "the plugin's own repository and issue page",
    "boards.greenhouse.io": "an example job-posting link",
    "boards-api.greenhouse.io": "public job boards Claude reads with its web tools",
    "api.lever.co": "public job boards Claude reads with its web tools",
    "api.ashbyhq.com": "public job boards Claude reads with its web tools",
    "hn.algolia.com": "a public job-listing search Claude reads with its web tools",
    "huntr.co": "a cited benchmark",
    "www.pin.com": "a cited benchmark",
    "example.com": "examples",
    "www.w3.org": "XML namespaces (not fetched)",
    "schemas.openxmlformats.org": "Word document namespaces (not fetched)",
}


def tree(p: Path):
    return ast.parse(p.read_text(encoding="utf-8"), filename=str(p))


def imported(p: Path) -> set:
    out = set()
    for node in ast.walk(tree(p)):
        if isinstance(node, ast.Import):
            out |= {a.name for a in node.names}
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            out.add(node.module)
    return out


def calls(p: Path):
    for node in ast.walk(tree(p)):
        if isinstance(node, ast.Call):
            f = node.func
            name = f.attr if isinstance(f, ast.Attribute) else f.id if isinstance(f, ast.Name) else ""
            base = f.value.id if isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name) else ""
            yield node, base, name


def test_no_tool_can_reach_the_internet():
    for p in PY:
        net = {m for m in imported(p) if m in NETWORK_MODULES or m.split(".")[0] in NETWORK_MODULES}
        if p.name in NETWORK_ALLOWED:
            continue
        assert not net, f"{p.name} imports {sorted(net)}: no tool may reach the network"
    assert not NETWORK_ALLOWED, "1.8.0 removed the only network tool; adding one needs SECURITY.md and CHANGELOG.md"


def test_nothing_to_double_click_or_install():
    """No scripts for the user to run outside Claude, and nothing that sets up background jobs."""
    assert not list(PLUGIN.rglob("*.command")) and not list(PLUGIN.rglob("*.sh"))
    for p in PY:
        src = p.read_text()
        assert "launchctl" not in src and "LaunchAgent</string>" not in src and "crontab" not in src, p.name


def test_only_known_files_start_other_programs_and_never_through_a_shell():
    for p in PY:
        mods = imported(p)
        uses = "subprocess" in mods or any(base == "os" and name in ("system", "popen", "execv", "execvp", "spawnv")
                                           for _, base, name in calls(p))
        if uses:
            assert p.name in PROCESS_ALLOWED, f"{p.name} starts other programs: add it to PROCESS_ALLOWED and SECURITY.md"
        for node, base, name in calls(p):
            if base == "os" and name in ("system", "popen"):
                raise AssertionError(f"{p.name}:{node.lineno} uses os.{name} (a shell)")
            for kw in node.keywords:
                if kw.arg == "shell" and not (isinstance(kw.value, ast.Constant) and kw.value.value is False):
                    raise AssertionError(f"{p.name}:{node.lineno} runs a command through a shell")


def test_no_code_is_built_or_loaded_at_run_time():
    for p in PY:
        for node, base, name in calls(p):
            assert not (base == "" and name in ("eval", "exec", "compile", "__import__")), f"{p.name}:{node.lineno} {name}()"
            assert not (base in ("pickle", "marshal", "shelve") and name in ("load", "loads", "open")), f"{p.name}:{node.lineno}"
        assert not {"pickle", "marshal", "shelve", "ctypes", "importlib"} & imported(p), p.name


def test_nothing_writes_outside_the_job_search_folder():
    for p in PY:
        src = p.read_text()
        if "Path.home()" in src:                       # reading a file the user names (expanduser) is fine
            # safety.py only looks for the old Telegram background job (removed in 1.8.0); it never writes there
            assert p.name == "safety.py", f"{p.name} reaches into the home folder"
            assert src.count("Path.home()") == 1 and "LaunchAgents" in src
    safety = (TOOLS / "safety.py").read_text()
    assert "OLD_AGENT.write" not in safety and "OLD_AGENT.unlink" not in safety and "OLD_AGENT.rename" not in safety


def test_every_web_address_is_on_the_list():
    found = set()
    for p in PLUGIN.rglob("*"):
        if p.is_file() and p.suffix in (".md", ".py", ".html", ".json", ".command", ".txt"):
            found |= set(re.findall(r"https?://([A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+)", p.read_text(encoding="utf-8", errors="ignore")))
    found = {d for d in found if not d.endswith(".example") and not d.endswith(".example.com")}
    assert found <= set(DOMAINS), f"new web addresses: {sorted(found - set(DOMAINS))} (add them to DOMAINS and SECURITY.md)"


def test_skills_never_tell_claude_to_fetch_and_run_code_or_send_data_out():
    bad = re.compile(r"curl\s[^\n]*\|\s*(?:ba|z)?sh|wget\s[^\n]*\|\s*sh|base64\s+-d|pip3? install(?:\s+-[\w-]+)*\s+(?!python-docx\b)[A-Za-z][\w-]*|"
                     r"npm install|chmod \+x (?!tools/)|eval \$\(|send (?:it|them|the \w+) to https?://", re.I)
    for p in (PLUGIN / "skills").rglob("*.md"):
        m = bad.search(p.read_text(encoding="utf-8"))
        assert not m, f"{p.relative_to(PLUGIN)}: {m.group(0)!r}"


def test_the_plugin_declares_no_hooks_servers_or_auto_run_files():
    manifest = json.loads((PLUGIN / ".claude-plugin" / "plugin.json").read_text())
    for key in ("hooks", "mcpServers", "commands", "agents"):
        assert key not in manifest
    for name in ("hooks", ".mcp.json", "agents", "commands"):
        assert not (PLUGIN / name).exists()


def test_security_md_lists_the_same_allowlists():
    sec = (REPO / "SECURITY.md").read_text()
    for name in PROCESS_ALLOWED:
        assert f"`{name}`" in sec, name
    for d in DOMAINS:
        assert d in sec, d


def test_no_invisible_or_direction_changing_characters_in_any_file():
    hidden = set("​‌‍⁠⁡⁢⁣⁤﻿‪‫‬‭‮⁦⁧⁨⁩")
    for p in PLUGIN.rglob("*"):
        if p.is_file() and p.suffix in (".py", ".md", ".html", ".json", ".txt", ".command", ".csv"):
            text = p.read_text(encoding="utf-8", errors="ignore")
            found = sorted({f"U+{ord(c):04X}" for c in text if c in hidden})
            assert not found, f"{p.relative_to(PLUGIN)} holds hidden characters {found}: write them as \\u escapes"


def test_the_tool_fingerprints_are_current():
    import subprocess, sys
    r = subprocess.run([sys.executable, str(REPO / "scripts" / "build_manifest.py"), "--check"], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout
    m = json.loads((TOOLS / "fingerprints.json").read_text())
    assert m["version"] == json.loads((PLUGIN / ".claude-plugin" / "plugin.json").read_text())["version"]
