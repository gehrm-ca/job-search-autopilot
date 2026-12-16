#!/usr/bin/env python3
"""Telegram notifications for the daily digest (standard library only).

  python3 tools/notify.py telegram-setup             interactive: paste the bot token, message the bot, done
  python3 tools/notify.py telegram-test              send a test message
  python3 tools/notify.py telegram <file.md | ->     send a message (a digest is shortened automatically);
                                                     if the network blocks Telegram, it is queued in outbox/telegram/
  python3 tools/notify.py flush                      send everything waiting in outbox/telegram/
  python3 tools/notify.py install-agent [--yes]      macOS: flush the outbox every 10 minutes in the background
                                                     (says what it adds; adds it only with --yes)
  python3 tools/notify.py uninstall-agent            macOS: remove that background job
  python3 tools/notify.py render <digest.md>         print the Telegram version of a digest

The bot token and chat id live in settings/telegram.json (readable only by you). Never paste the token
into a chat with anyone, and do not share the settings folder.
"""
import datetime as dt, json, os, re, subprocess, sys, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ROOT, load_config, save_config  # noqa: E402

SECRET = ROOT / "settings" / "telegram.json"
OUTBOX = ROOT / "outbox" / "telegram"
SENT = OUTBOX / "sent"
API = "https://api.telegram.org/bot{token}/{method}"
LABEL = "com.jobsearchautopilot.telegram-outbox"
MAX = 3900  # Telegram's limit is 4096 characters


def creds():
    if not SECRET.exists():
        sys.exit("Telegram is not set up yet: run  python3 tools/notify.py telegram-setup")
    c = json.loads(SECRET.read_text(encoding="utf-8"))
    if not c.get("bot_token") or not c.get("chat_id"):
        sys.exit("settings/telegram.json is missing bot_token or chat_id: run telegram-setup again")
    return c


def call(token, method, payload=None, timeout=20):
    # The only network call in the plugin: Telegram's API, over https, to the user's own bot.
    if not re.fullmatch(r"\d{5,}:[\w-]{20,}", token or "") or not re.fullmatch(r"[A-Za-z]+", method or ""):
        raise ValueError("refusing a malformed Telegram request")
    url = API.format(token=token, method=method)
    assert url.startswith("https://api.telegram.org/bot")
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:  # nosec B310: fixed https address, checked just above
        return json.loads(r.read().decode())


def render(md: str, keep_code: bool = True) -> str:
    """Digest markdown -> compact plain text for Telegram: headings, bullets, links and (if it fits) the
    drafted notes, so they can be copied straight from the phone."""
    out, in_code, skipped = [], False, 0
    for line in md.splitlines():
        if line.strip().startswith("```"):
            in_code = not in_code
            if in_code:
                skipped += 1
            continue
        if in_code:
            if keep_code:
                out.append("    " + line.rstrip())
            continue
        s = line.rstrip()
        s = re.sub(r"\[([^\]]+)\]\((https?://[^)]+)\)", r"\1: \2", s)   # [text](url) -> text: url
        s = s.replace("**", "").replace("__", "").replace("`", "")
        s = re.sub(r"^#+\s*", "", s)
        if s.strip():
            out.append(s)
        elif out and out[-1] != "":
            out.append("")
    if skipped and not keep_code:
        out.append(f"({skipped} drafted note(s) are in the full digest and on your dashboard)")
    text = "\n".join(out).strip()
    if len(text) > MAX and keep_code:
        return render(md, keep_code=False)
    if len(text) > MAX:
        text = text[:MAX - 40].rsplit("\n", 1)[0] + "\n... (full digest in your job-search folder)"
    return text


def local_only() -> bool:
    return bool((load_config().get("safety") or {}).get("local_only"))


def log_sent(what: str) -> None:
    """Every message that leaves goes in the outbound log (tools/safety.py log): when, where, a label; never the text."""
    try:
        from safety import record
        record("telegram", "your Telegram bot", what)
    except Exception:
        pass


def send_text(text: str) -> str:
    """Returns "ok", "network" (could not reach Telegram: queue and retry later) or "rejected" (bad token or chat)."""
    if local_only():
        print("Local-only mode is on (settings/config.json, safety.local_only): nothing is sent to Telegram.")
        return "local"
    c = creds()
    try:
        r = call(c["bot_token"], "sendMessage", {"chat_id": c["chat_id"], "text": text,
                                                 "disable_web_page_preview": True})
        return "ok" if r.get("ok") else "rejected"
    except urllib.error.HTTPError as e:
        hint = {401: "the bot token was revoked or mistyped", 400: "the chat was not found (press Start in the bot chat)",
                403: "the bot was blocked or removed from the chat"}.get(e.code, "")
        print(f"  Telegram rejected the message ({e.code} {e.reason}){': ' + hint if hint else ''}. "
              "Run `python3 tools/notify.py telegram-setup` again.")
        return "rejected"
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        print(f"  could not reach Telegram ({e.__class__.__name__}: {getattr(e, 'reason', e)})")
        return "network"


def queue(text: str) -> Path:
    OUTBOX.mkdir(parents=True, exist_ok=True)
    p = OUTBOX / f"{dt.datetime.now():%Y-%m-%d_%H%M%S}.txt"
    p.write_text(text, encoding="utf-8")
    return p


def quiet_text():
    """During a quiet search a phone preview names no company: only a generic line goes out."""
    q = (load_config().get("situation") or {}).get("quiet_search") or {}
    return (q.get("notification_text") or "Your daily job search update is ready") if q.get("enabled") else ""


def cmd_send(src: str):
    raw = sys.stdin.read() if src == "-" else Path(src).read_text(encoding="utf-8")
    text = render(raw) if (src.endswith(".md") or raw.lstrip().startswith("#")) else raw.strip()
    text = quiet_text() or text
    res = send_text(text)
    if res == "ok":
        log_sent("daily digest" if src.endswith(".md") else "message")
        print("sent to Telegram")
        return 0
    if res == "local":
        return 5
    if res == "rejected":
        return 4
    p = queue(text)
    print(f"queued for later: {p.relative_to(ROOT)} (sent by the background job or `notify.py flush`)")
    return 3


def cmd_flush():
    if not OUTBOX.exists():
        print("outbox empty"); return 0
    pending = sorted(OUTBOX.glob("*.txt"))
    if not pending:
        print("outbox empty"); return 0
    SENT.mkdir(parents=True, exist_ok=True)
    sent = 0
    for p in pending:
        if send_text(p.read_text(encoding="utf-8")) == "ok":
            os.replace(p, SENT / p.name); sent += 1
            log_sent("queued message")
        else:
            break
    print(f"sent {sent} of {len(pending)} queued message(s)")
    return 0 if sent == len(pending) else 3


def cmd_setup():
    if local_only():
        sys.exit("Local-only mode is on (safety.local_only in settings/config.json): Telegram stays off.")
    print("Telegram setup for Job Search Autopilot\n")
    print("1. In Telegram, open a chat with @BotFather, send /newbot and follow the prompts.")
    print("2. BotFather replies with a token like 123456789:ABC... Paste it below (it will not be shown).\n")
    try:
        import getpass
        token = getpass.getpass("Bot token: ").strip()
    except Exception:
        token = input("Bot token: ").strip()
    if not re.match(r"^\d{5,}:[\w-]{20,}$", token):
        sys.exit("That does not look like a bot token (digits, a colon, then letters). Run setup again.")
    try:
        me = call(token, "getMe")
    except Exception as e:
        sys.exit(f"Could not reach Telegram from this computer ({e}). Check your internet connection and try again.")
    if not me.get("ok"):
        sys.exit("Telegram rejected that token. Copy it again from BotFather.")
    bot = me["result"].get("username", "your bot")
    print(f"\nConnected to @{bot}. Now open Telegram, find @{bot}, press Start (or send it 'hi').")
    chat_id = None
    for _ in range(60):
        try:
            upd = call(token, "getUpdates", {"timeout": 0})
            for u in reversed(upd.get("result", [])):
                msg = u.get("message") or u.get("my_chat_member") or {}
                chat = msg.get("chat") or {}
                if chat.get("id"):
                    chat_id = chat["id"]; break
        except Exception:
            pass
        if chat_id:
            break
        print("  waiting for your message to the bot...", end="\r")
        time.sleep(3)
    if not chat_id:
        sys.exit("\nDid not see a message to the bot within 3 minutes. Run setup again and message the bot.")
    SECRET.parent.mkdir(parents=True, exist_ok=True)
    SECRET.write_text(json.dumps({"bot_token": token, "chat_id": chat_id, "bot": bot}, indent=2), encoding="utf-8")
    try:
        os.chmod(SECRET, 0o600)
    except OSError:
        pass
    cfg = load_config()
    cfg.setdefault("notifications", {})["telegram"] = True
    save_config(cfg)
    ok = send_text("Job Search Autopilot is connected. Your daily digest will arrive here.") == "ok"
    if ok:
        log_sent("setup test message")
    print("\nDone. A test message was sent." if ok else "\nSaved, but the test message failed; try `notify.py telegram-test`.")
    return 0


def plist(python, script):
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>Label</key><string>{LABEL}</string>
  <key>ProgramArguments</key><array><string>{python}</string><string>{script}</string><string>flush</string></array>
  <key>StartInterval</key><integer>600</integer>
  <key>RunAtLoad</key><true/>
  <key>StandardOutPath</key><string>{ROOT / 'outbox' / 'agent.log'}</string>
  <key>StandardErrorPath</key><string>{ROOT / 'outbox' / 'agent.log'}</string>
</dict></plist>
"""


def cmd_install_agent(argv=()):
    if local_only():
        sys.exit("Local-only mode is on: no background sender.")
    if sys.platform != "darwin":
        sys.exit("The background sender is macOS-only. On other systems run `notify.py flush` on a schedule.")
    if "--yes" not in argv:
        print("This adds a small background job to your Mac (~/Library/LaunchAgents/" + LABEL + ".plist) that runs\n"
              "`python3 tools/notify.py flush` every 10 minutes, so queued Telegram messages go out. It sends nothing else\n"
              "and is the only thing the plugin installs outside your job-search folder. Remove it any time with\n"
              "`python3 tools/notify.py uninstall-agent`. To add it, run: python3 tools/notify.py install-agent --yes")
        return 2
    dest = Path.home() / "Library" / "LaunchAgents" / f"{LABEL}.plist"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(plist(sys.executable, Path(__file__).resolve()), encoding="utf-8")
    subprocess.run(["launchctl", "unload", str(dest)], capture_output=True)
    subprocess.run(["launchctl", "load", str(dest)], check=False)
    print(f"Installed: queued Telegram messages are sent every 10 minutes ({dest}).")
    return 0


def cmd_uninstall_agent():
    dest = Path.home() / "Library" / "LaunchAgents" / f"{LABEL}.plist"
    if dest.exists():
        subprocess.run(["launchctl", "unload", str(dest)], capture_output=True)
        dest.unlink()
        print("Removed the background sender.")
    else:
        print("No background sender installed.")
    return 0


def main(argv):
    if len(argv) < 2:
        print(__doc__); return 2
    cmd = argv[1]
    if cmd == "telegram-setup":
        return cmd_setup()
    if cmd == "telegram-test":
        ok = send_text("Test from Job Search Autopilot: notifications work.") == "ok"
        if ok:
            log_sent("test message")
        print("sent" if ok else "failed (see the message above)")
        return 0 if ok else 3
    if cmd == "telegram" and len(argv) > 2:
        return cmd_send(argv[2])
    if cmd == "flush":
        return cmd_flush()
    if cmd == "install-agent":
        return cmd_install_agent(argv)
    if cmd == "uninstall-agent":
        return cmd_uninstall_agent()
    if cmd == "render" and len(argv) > 2:
        print(render(Path(argv[2]).read_text(encoding="utf-8"))); return 0
    print(__doc__); return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
