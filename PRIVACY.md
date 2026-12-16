# Privacy

Job Search Autopilot is a set of instructions and small scripts that run inside the user's own Claude account. There is no server, account or database belonging to the plugin.

- **Where data lives.** Everything the user enters or Claude writes (profile, resume, criteria, tracker, packages, notes, interview guides, digests) is saved in the job-search folder on their computer. Claude processes it under the user's own Claude account and settings.
- **What leaves the folder, and only when the user set it up:** the daily digest as a Gmail draft in their own mailbox, and a phone notification from the Claude app. The plugin's scripts can't reach the internet. Applications are submitted to employers only in autopilot mode and only under the limits they chose.
- **LinkedIn connections.** `match_connections.py` keeps only people at target companies and drops email addresses. The full export is kept in `data/private/` on the user's computer, because LinkedIn's exports from December 20, 2026 leave companies out and a full one can't be made again.
- **The network map.** `paths.py` builds `data/network.csv` from that export, a read-only scan of the user's sent Gmail (names and email domains only), the employers and schools in their career story, and people they name. It keeps no email addresses and no message text, drops any address it finds, and leaves out everyone at the current employer in a quiet search. Asks are tracked in `data/asks.csv` the same way. Neither file leaves the folder; "send feedback" never reads them.
- **The proof page.** `proof.py` builds a page and a PDF in `profile/proof/`. Nothing is published until the user picks where it goes; in a quiet search the current employer's name is replaced. Building the PDF runs the user's own Chrome, Edge or LibreOffice on the local file, with Chrome's background networking turned off.
- **The outcome card.** `feedback.py outcome` writes counts only (weeks active, applications, asks, conversations, first calls, offers, minutes to the first package, plugin version): no names, companies, titles or text. It is shown to the user and goes out only as their own email or GitHub issue.
- **Secrets.** The plugin needs no passwords or keys. (Before 1.8.0 the optional Telegram bot's key lived in `settings/telegram.json`; `safety.py retire-telegram` removes it.)
- **No telemetry.** The plugin never reports usage. The only way feedback reaches a maintainer is "send feedback", which builds a report with names, contact details, links, folder paths, contacts and tracked companies removed, shows it to the user, and sends nothing without their yes (a Gmail draft they send, or an issue they paste).
- **This repository** contains no user data. Its examples are a made-up person, and a scrub check in CI keeps private terms out.

What the code can do, how that is enforced, and how to check a release or your installed tools yourself: [SECURITY.md](SECURITY.md).
