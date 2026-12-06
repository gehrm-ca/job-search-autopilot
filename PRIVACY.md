# Privacy

Job Search Autopilot is a set of instructions and small scripts that run inside the user's own Claude account. There is no server, account or database belonging to the plugin.

- **Where data lives.** Everything the user enters or Claude writes (profile, resume, criteria, tracker, packages, notes, interview guides, digests) is saved in the job-search folder on their computer. Claude processes it under the user's own Claude account and settings.
- **What leaves the folder, and only when the user set it up:** the daily digest as a Gmail draft in their own mailbox, a Telegram message to their own bot, and a phone notification from Claude. Applications are submitted to employers only in autopilot mode and only under the limits they chose.
- **LinkedIn connections.** `match_connections.py` keeps only people at target companies and drops email addresses; the full export can be deleted after it runs.
- **Secrets.** The Telegram bot token is typed into a local script and stored in `settings/telegram.json` with owner-only permissions. It never goes into a chat.
- **No telemetry.** The plugin never reports usage. The only way feedback reaches a maintainer is "send feedback", which builds a report with names, contact details, links, folder paths, contacts and tracked companies removed, shows it to the user, and sends nothing without their yes (a Gmail draft they send, or an issue they paste).
- **This repository** contains no user data. Its examples are a made-up person, and a scrub check in CI keeps private terms out.
