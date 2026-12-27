#!/usr/bin/env python3
"""Check my safety: what this folder's tools can do (since 1.8.0, none of them can reach the internet), whether
they're the ones that shipped, anything left from the Telegram option removed in 1.8.0, and everything that has left
the computer.

  python3 tools/safety.py check [--against <plugin tools folder>] [--json]
  python3 tools/safety.py log [--days 30] [--json]            the outbound log: every send, with where it went
  python3 tools/safety.py record --channel C --to "where" --what "label"
                                                              add a line to the log (the skills do this; no content)
  python3 tools/safety.py retire-telegram [--yes]             remove what the old Telegram option left in this folder
  python3 tools/safety.py remove                              how to remove everything this plugin added

Channels: gmail-draft, autopilot (an application form), publish (a page the user chose to publish), feedback (a
report or card the user sent). Older logs may also have telegram rows. The log holds a date, a channel, where it went
and a short label: never the message itself, an address or a file's contents.
"""
from __future__ import annotations

import ast
import csv
import datetime as dt
import hashlib
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ROOT, load_config, now_iso, read_csv, save_config, today  # noqa: E402

TOOLS = Path(__file__).resolve().parent
MANIFEST = TOOLS / "fingerprints.json"
LOG = ROOT / "data" / "outbound.csv"
LOG_FIELDS = ["when", "channel", "to", "what"]
CHANNELS = ("gmail-draft", "autopilot", "publish", "feedback")
# Left by the Telegram option (removed in 1.8.0). The Mac background job file is only looked at, never written.
OLD_AGENT = Path.home() / "Library" / "LaunchAgents" / "com.jobsearchautopilot.telegram-outbox.plist"
OLD_AGENT_LOG = ROOT / "outbox" / "agent.log"
OLD_TOOLS = ("notify.py", "setup-telegram.command")
TELEGRAM_KEY = ROOT / "settings" / "telegram.json"
NETWORK = {"socket", "ssl", "urllib", "http", "ftplib", "smtplib", "poplib", "imaplib", "telnetlib", "xmlrpc",
           "requests", "httpx", "aiohttp", "websocket", "websockets", "asyncio"}
TOKEN_RE = re.compile(r"\b\d{6,}:[A-Za-z0-9_-]{30,}\b")          # a Telegram bot token


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def fingerprints(against: Path | None = None) -> dict:
    """Tools compared with the fingerprints that shipped (and, if given, with the installed plugin's own copy)."""
    out = {"version": "", "changed": [], "missing": [], "extra": [], "differs_from_plugin": []}
    if not MANIFEST.exists():
        out["error"] = "no tools/fingerprints.json (tools from before 1.7.1: say \"continue setup\" to refresh them)"
        return out
    m = json.loads(MANIFEST.read_text())
    out["version"] = m.get("version", "")
    shipped = m.get("files", {})
    here = {p.name: p for p in TOOLS.iterdir() if p.is_file() and p.suffix in (".py", ".html", ".json", ".command")
            and p.name != MANIFEST.name}
    out["changed"] = sorted(n for n, p in here.items() if n in shipped and sha256(p) != shipped[n])
    out["missing"] = sorted(n for n in shipped if n not in here)
    out["extra"] = sorted(n for n in here if n not in shipped)
    if against and against.is_dir():
        for n, p in here.items():
            q = against / n
            if q.exists() and sha256(q) != sha256(p):
                out["differs_from_plugin"].append(n)
    return out


def network_files() -> list:
    out = []
    for p in sorted(TOOLS.glob("*.py")):
        try:
            t = ast.parse(p.read_text(encoding="utf-8"))
        except (SyntaxError, UnicodeDecodeError):
            out.append(p.name + " (unreadable)")
            continue
        mods = set()
        for node in ast.walk(t):
            if isinstance(node, ast.Import):
                mods |= {a.name.split(".")[0] for a in node.names}
            elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
                mods.add(node.module.split(".")[0])
        if mods & NETWORK:
            out.append(p.name)
    return out


def loose_copies() -> list:
    """A Telegram token anywhere but settings/telegram.json (a digest or note that picked one up before 1.8.0)."""
    hits = []
    for d in ("data", "applications", "digests", "outbox", "feedback", "profile", "interviews"):
        base = ROOT / d
        if not base.exists():
            continue
        for p in base.rglob("*"):
            if p.is_file() and p.suffix in (".md", ".txt", ".csv", ".json", ".html") and p.stat().st_size < 2_000_000:
                if TOKEN_RE.search(p.read_text(encoding="utf-8", errors="ignore")):
                    hits.append(str(p.relative_to(ROOT)))
    return hits


def telegram_leftovers() -> dict:
    """What the Telegram option (removed in 1.8.0) left behind: files in this folder, a config switch, and signs that
    its Mac background job still runs: its file, when this runs on the Mac itself, or an outbox/agent.log written in the
    last two hours (once its script is gone, the job writes an error line there every 10 minutes while the Mac is awake)."""
    files = [TOOLS / n for n in OLD_TOOLS] + [d / n for d in sorted(TOOLS.glob("_old-*")) if d.is_dir() for n in OLD_TOOLS]
    files = [f for f in files if f.exists()] + ([TELEGRAM_KEY] if TELEGRAM_KEY.exists() else [])
    fresh_log = OLD_AGENT_LOG.exists() and (dt.datetime.now().timestamp() - OLD_AGENT_LOG.stat().st_mtime) < 2 * 3600
    return {"files": [str(f.relative_to(ROOT)) for f in files],
            "config_on": bool((load_config().get("notifications") or {}).get("telegram")),
            "background_job": OLD_AGENT.exists() or fresh_log}


def retire_telegram(yes: bool) -> int:
    left = telegram_leftovers()
    mac_step = (f"On your Mac, remove the old background job: in Finder choose Go, Go to Folder, type ~/Library/LaunchAgents, "
                f"move {OLD_AGENT.name} to the Trash, then restart. Until then it can't send anything (its script is "
                "gone); it only writes an error line to outbox/agent.log every 10 minutes.")
    if not (left["files"] or left["config_on"]):
        if left["background_job"]:
            print("Nothing left in this folder. One step only you can do:\n" + mac_step)
        else:
            print("Nothing to remove: there is no trace of Telegram in this folder.")
        return 0
    if not yes:
        print("Telegram was removed from Job Search Autopilot in 1.8.0, so its tools no longer reach the internet.\n"
              "This deletes what it left in your folder:")
        for f in left["files"]:
            print(f"  - {f}" + ("  (your bot's key)" if f.endswith("telegram.json") else ""))
        if left["config_on"]:
            print("  - the Telegram switch in settings/config.json")
        print("It doesn't touch anything else. To go ahead: python3 tools/safety.py retire-telegram --yes")
        return 2
    for f in left["files"]:
        (ROOT / f).unlink()
    cfg = load_config()
    n = cfg.get("notifications") or {}
    was_only = bool(n.get("telegram")) and not (n.get("email_digest") or n.get("push"))
    if "telegram" in n:
        n.pop("telegram")
        cfg["notifications"] = n
        save_config(cfg)
    print(f"Removed {len(left['files'])} file(s)" + (" and the Telegram switch" if left["config_on"] else "") + ".")
    print("\nTwo steps only you can do:")
    print("1. In Telegram, open @BotFather, send /deletebot and pick the bot you made, so its key stops working.")
    if left["background_job"] or OLD_AGENT_LOG.exists():
        print("2. " + mac_step)
    else:
        print("2. If you ever said yes to the background sender on a Mac, check ~/Library/LaunchAgents in Finder "
              f"(Go, Go to Folder) for {OLD_AGENT.name}, move it to the Trash and restart.")
    print("The outbox/ folder only holds old copies of digests; delete it whenever you like.")
    if was_only:
        print("\nTelegram was how your digest reached you. Say \"change my notifications\" to get it as a phone "
              "notification from the Claude app or as an email draft.")
    return 0


def log_rows(days: int = 30) -> list:
    _, rows = read_csv(LOG)
    cut = (dt.date.fromisoformat(today()) - dt.timedelta(days=days)).isoformat()
    return [r for r in rows if (r.get("when") or "")[:10] >= cut]


def record(channel: str, to: str, what: str) -> None:
    to, what = (clean(to), clean(what))
    new = not LOG.exists()
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=LOG_FIELDS)
        if new:
            w.writeheader()
        w.writerow({"when": now_iso()[:16].replace("T", " "), "channel": channel, "to": to, "what": what})


def clean(s: str) -> str:
    """A label only: no addresses, at most 12 words."""
    s = re.sub(r"\S+@\S+", "[address]", s or "")
    s = TOKEN_RE.sub("[token]", s)
    return " ".join(s.split()[:12])


def check(against: Path | None = None) -> dict:
    cfg = load_config()
    saf = cfg.get("safety") or {}
    rows30 = log_rows(30)
    by = {}
    for r in rows30:
        by[r.get("channel", "")] = by.get(r.get("channel", ""), 0) + 1
    return {
        "fingerprints": fingerprints(against),
        "network_files": network_files(),
        "telegram_leftovers": telegram_leftovers(),
        "autopilot": cfg.get("mode") == "autopilot",
        "local_only": bool(saf.get("local_only")),
        "gmail_send_blocked": saf.get("gmail_send_blocked"),
        "loose_copies": loose_copies(),
        "sent_30_days": by,
    }


def report(c: dict) -> int:
    bad = 0
    f = c["fingerprints"]
    if f.get("error"):
        print(f"WARN  Tools        {f['error']}"); bad += 1
    elif f["changed"] or f["missing"] or f["differs_from_plugin"]:
        print(f"FIX   Tools        differ from the {f['version']} release: " + ", ".join(
            [f"{n} changed" for n in f["changed"]] + [f"{n} missing" for n in f["missing"]] +
            [f"{n} differs from the installed plugin" for n in f["differs_from_plugin"]])
              + ". If you didn't change them, say \"continue setup\" to restore them, and tell whoever shared the plugin.")
        bad += 1
    else:
        print(f"OK    Tools        match the fingerprints of release {f['version']}"
              + (f" (plus your own: {', '.join(f['extra'])})" if f["extra"] else ""))
    net = c["network_files"]
    if not net:
        print("OK    Internet     none of the tools can reach the internet")
    else:
        print(f"FIX   Internet     these tools can reach the internet: {', '.join(net)} (none should)"); bad += 1
    t = c["telegram_leftovers"]
    if t["background_job"]:
        print("FIX   Outside      the old Telegram background job looks like it still runs on your Mac (it can't send "
              "once Telegram is removed): say \"remove Telegram\" for the steps"); bad += 1
    else:
        print("OK    Outside      nothing installed outside this folder")
    if t["files"] or t["config_on"]:
        print("FIX   Telegram     removed in 1.8.0, but " + (", ".join(t["files"]) if t["files"] else "its switch")
              + (" are" if len(t["files"]) > 1 else " is") + " still here: say \"remove Telegram\""); bad += 1
    if c["gmail_send_blocked"] is True:
        print("OK    Gmail        you set Gmail's send tool to Blocked: Claude can draft but can't send")
    else:
        print("WARN  Gmail        Gmail's send tool isn't confirmed Blocked. In Claude: Plugins (or Customize), Gmail, "
              "tool permissions: set send to Blocked (drafts still work). Then say \"I blocked Gmail sending\".")
    if c["local_only"]:
        print("note  Mode         local only: no autopilot, no Gmail drafts, nothing published")
        if c["autopilot"]:
            print("FIX   Mode         local only is on, but so is autopilot"); bad += 1
    elif c["autopilot"]:
        print("note  Mode         autopilot submits simple employer forms within your limits (logged below)")
    if c["loose_copies"]:
        print(f"FIX   Secrets      an old Telegram token appears in {', '.join(c['loose_copies'][:5])}: delete it there"); bad += 1
    sent = c["sent_30_days"]
    print("note  Sent         last 30 days: " + (", ".join(f"{n} {k}" for k, n in sorted(sent.items())) if sent
                                                 else "nothing left this computer through the plugin")
          + " (python3 tools/safety.py log)")
    print("\nWhat Claude reads to do the work is processed by Anthropic, like any Claude conversation; the plugin adds "
          "no other destination than the ones above.")
    return 1 if bad else 0


def main(argv: list) -> int:
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__); return 0
    cmd, js = argv[0], "--json" in argv
    opt = lambda k, d="": argv[argv.index(k) + 1] if k in argv and argv.index(k) + 1 < len(argv) else d
    if cmd == "check":
        a = opt("--against")
        c = check(Path(a).expanduser() if a else None)
        if js:
            print(json.dumps(c, indent=1)); return 0
        return report(c)
    if cmd == "log":
        rows = log_rows(int(opt("--days", "30")))
        if js:
            print(json.dumps(rows, indent=1)); return 0
        if not rows:
            print("Nothing has left this computer through the plugin in that time."); return 0
        for r in rows:
            print(f"{r['when']}  {r['channel']:<12} {r['to']}: {r['what']}")
        return 0
    if cmd == "record":
        ch = opt("--channel")
        if ch not in CHANNELS:
            print(f"--channel must be one of: {', '.join(CHANNELS)}"); return 2
        record(ch, opt("--to"), opt("--what"))
        print("logged"); return 0
    if cmd == "retire-telegram":
        return retire_telegram("--yes" in argv)
    if cmd == "remove":
        print(f"""To remove everything Job Search Autopilot added:
1. The job-search folder: {ROOT} (all your data is here; delete it when you no longer need it).
2. The plugin: in Claude, Plugins (or Customize, Plugins), Job Search Autopilot, Remove (or Uninstall).
3. Connectors you turned on only for this (Gmail, Calendar): Plugins (or Customize, Connectors), Disconnect.
4. Scheduled tasks: in Claude, Scheduled, delete "Daily job search".
5. Only if you used Telegram before 1.8.0: python3 tools/safety.py retire-telegram shows what it left.
Nothing else is installed: no server, no account with us, no other files outside the folder.""")
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
