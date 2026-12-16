"""1.8.0: Telegram removed. No tool can reach the internet, and folders that had Telegram get a clean way out."""
import json
import os
import time

from conftest import PLUGIN

TEMPLATE = PLUGIN / "skills" / "setup" / "template"
SKILLS = PLUGIN / "skills"


def test_the_template_has_no_telegram():
    assert not (TEMPLATE / "tools" / "notify.py").exists()
    assert not (TEMPLATE / "tools" / "setup-telegram.command").exists()
    assert not (TEMPLATE / "outbox").exists()
    cfg = json.loads((TEMPLATE / "settings" / "config.json").read_text())
    assert "telegram" not in cfg["notifications"] and cfg["notifications"]["push"] is True


def test_no_skill_tells_claude_to_use_telegram():
    for p in SKILLS.rglob("*.md"):
        text = p.read_text(encoding="utf-8")
        assert "notify.py" not in text and "setup-telegram" not in text, p
        if "telegram" in text.lower():
            # only the upgrade step, and the notifications step's answer if someone asks for it
            assert p in (SKILLS / "setup" / "SKILL.md", SKILLS / "setup" / "references" / "07-notifications.md"), \
                f"{p.relative_to(PLUGIN)} still mentions Telegram"
    setup = (SKILLS / "setup" / "SKILL.md").read_text()
    assert "Upgrading to 1.8.0" in setup and "safety.py retire-telegram" in setup and '"remove Telegram"' in setup
    assert "chmod +x" not in setup, "nothing left to make executable"
    notif = (SKILLS / "setup" / "references" / "07-notifications.md").read_text()
    assert '"Email (Recommended)" / "Phone notification from the Claude app"' in notif


def old_telegram_folder(ws):
    """A 1.7.1 folder where Telegram was set up and the Mac background job still runs after the tools were refreshed."""
    ws.path("tools/notify.py").write_text("import urllib.request\n")
    ws.path("tools/setup-telegram.command").write_text("#!/bin/bash\n")
    old = ws.path("tools/_old-2026-12-16")
    old.mkdir()
    (old / "notify.py").write_text("import urllib.request\n")
    (old / "paths.py").write_text("# an old tool, kept\n")
    ws.path("settings/telegram.json").write_text(json.dumps({"bot_token": "x", "chat_id": 1}))
    ws.path("outbox").mkdir()
    ws.path("outbox/agent.log").write_text("can't open file 'notify.py'\n")
    ws.set_config(notifications={"telegram": True, "email_digest": False, "push": False})


def test_check_my_safety_finds_what_telegram_left(ws):
    old_telegram_folder(ws)
    r = ws.run("safety", "check")
    assert r.returncode == 1
    assert "these tools can reach the internet: notify.py" in r.stdout
    assert "FIX   Telegram     removed in 1.8.0, but tools/notify.py" in r.stdout and "settings/telegram.json are still here" in r.stdout
    assert "old Telegram background job looks like it still runs" in r.stdout
    assert 'say "check my safety"' in ws.run("doctor", check=0).stdout


def test_retire_telegram_asks_first_then_removes_only_its_own_files(ws):
    old_telegram_folder(ws)
    r = ws.run("safety", "retire-telegram")
    assert r.returncode == 2 and "settings/telegram.json  (your bot's key)" in r.stdout and "--yes" in r.stdout
    assert ws.path("settings/telegram.json").exists(), "nothing is deleted without --yes"
    r = ws.run("safety", "retire-telegram", "--yes")
    assert r.returncode == 0
    for gone in ("tools/notify.py", "tools/setup-telegram.command", "tools/_old-2026-12-16/notify.py", "settings/telegram.json"):
        assert not ws.path(gone).exists(), gone
    assert ws.path("tools/_old-2026-12-16/paths.py").exists() and ws.path("outbox/agent.log").exists()
    assert "telegram" not in ws.config()["notifications"]
    assert "/deletebot" in r.stdout and "LaunchAgents" in r.stdout and "change my notifications" in r.stdout
    # the job still writes its error line until the user removes it, so the check keeps saying so
    out = ws.run("safety", "check", check=1).stdout
    assert "old Telegram background job looks like it still runs" in out and "FIX   Telegram" not in out
    again = ws.run("safety", "retire-telegram", check=0).stdout
    assert "Nothing left in this folder" in again and "LaunchAgents" in again
    # once it has stopped (no line for two hours), everything is clear
    t = time.time() - 3 * 3600
    os.utime(ws.path("outbox/agent.log"), (t, t))
    r = ws.run("safety", "check")
    assert r.returncode == 0 and "none of the tools can reach the internet" in r.stdout
    assert "nothing installed outside this folder" in r.stdout
    assert "Nothing to remove" in ws.run("safety", "retire-telegram", "--yes").stdout


def test_a_folder_that_never_had_telegram(ws):
    assert "Nothing to remove" in ws.run("safety", "retire-telegram").stdout
    ws.set_config(safety={"gmail_send_blocked": True})
    out = ws.run("doctor", check=0).stdout
    assert "none can reach the internet" in out and "Telegram" not in out


def test_the_readmes_and_security_say_no_network_code():
    repo = PLUGIN.parents[1]
    assert "None of its scripts can reach the internet" in (PLUGIN / "README.md").read_text()
    sec = (repo / "SECURITY.md").read_text()
    assert "api.telegram.org" not in sec and "No tool in the plugin can reach the internet" in sec
    assert "telegram" not in (repo / "README.md").read_text().lower()
