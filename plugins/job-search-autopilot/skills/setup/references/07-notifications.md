# Phase 7: notifications (5 to 10 minutes)

Goal: the daily digest reaches them where they'll read it, tested end to end.

Ask with a multi-select card ("Daily digest"): "Email (Recommended)" / "Phone notification from the Claude app" / "Telegram". Then set up each one chosen.

## Email

Claude's Gmail connector reads mail and can create drafts; on many accounts it also has a send tool, which the plugin never uses and setup's safety step has them block. So the email digest is a **Gmail draft** waiting at the top of their Drafts folder each morning.

- Check which Gmail tools this session has. If one creates drafts: set `email_digest` true, `email_send_mode` to `"draft"` and `email_to` to their address, and create a test draft now so they can see where it lands.
- Only if the session has a tool that sends mail: offer sending instead, asking exactly "May the daily run send one email a day to <address>, containing only your digest?" Record a yes as `email_send_mode = "send"` with the date.
- If Gmail can't create drafts either: tell them plainly, and recommend Telegram or phone notifications plus the dashboard instead.

## Phone

The Claude mobile app shows a notification when a scheduled run finishes. Set `notifications.push` true; phase 8 turns it on for the task. Suggest installing the Claude app and signing in with the same account.

## Telegram

1. In Telegram, they open a chat with **@BotFather**, send `/newbot`, and pick a name and a username ending in "bot". BotFather replies with a token.
2. On a Mac they open their job-search folder in Finder and double-click `tools/setup-telegram.command` (if macOS blocks it: right-click, Open). On Windows or Linux, in a terminal in the folder: `python3 tools/notify.py telegram-setup`. The script asks for the token (hidden while typing), waits for them to press Start in their new bot's chat, saves `settings/telegram.json`, and sends a test message. On a Mac it then offers, off by default, a small background job that sends queued messages every 10 minutes: the only thing the plugin can install outside the folder. Add it only if they say yes (`notify.py install-agent --yes`); `notify.py uninstall-agent` removes it, and "check my safety" shows whether it's there.
3. **The token never goes into the chat.** If they paste it anyway, don't repeat it; tell them it's safest to revoke it in BotFather (`/revoke`) and run the script again.
4. Back in Claude, test from Claude's side: `python3 tools/notify.py telegram-test`.
   - "sent": done.
   - It could not reach Telegram: Claude's shell may block that site. Messages then queue in `outbox/telegram/` and the background job delivers them within 10 minutes (Mac), or they run `notify.py flush` themselves. If their Claude settings allow adding network domains for code (Settings, Capabilities), adding `api.telegram.org` makes delivery immediate.

Set `notifications.telegram` true once the test arrives.

## Write

Set `setup.notifications` to true; rebuild the dashboard.
