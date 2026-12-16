# Phase 7: notifications (5 to 10 minutes)

Goal: the daily digest reaches them where they'll read it, tested end to end.

Ask with a multi-select card ("Daily digest"): "Email (Recommended)" / "Phone notification from the Claude app". Then set up each one chosen. (Telegram was an option before 1.8.0; if they ask for it, say it was removed because it was the only part of the plugin that reached the internet, and offer the phone notification.)

## Email

Claude's Gmail connector reads mail and can create drafts; on many accounts it also has a send tool, which the plugin never uses and setup's safety step has them block. So the email digest is a **Gmail draft** waiting at the top of their Drafts folder each morning.

- Check which Gmail tools this session has. If one creates drafts: set `email_digest` true, `email_send_mode` to `"draft"` and `email_to` to their address, and create a test draft now so they can see where it lands.
- Only if the session has a tool that sends mail: offer sending instead, asking exactly "May the daily run send one email a day to <address>, containing only your digest?" Record a yes as `email_send_mode = "send"` with the date.
- If Gmail can't create drafts either: tell them plainly, and recommend phone notifications plus the dashboard instead.

## Phone

The Claude mobile app shows a notification when a scheduled run finishes. Set `notifications.push` true; phase 8 turns it on for the task. Suggest installing the Claude app and signing in with the same account.

## Write

Set `setup.notifications` to true; rebuild the dashboard.
