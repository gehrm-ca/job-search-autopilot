---
name: feedback
description: Sends a short, private bug report, suggestion or question about Job Search Autopilot to whoever maintains the user's copy. Gathers the plugin version, settings in outline and health-check findings, strips personal details, shows the report for approval, then drafts an email or gives a GitHub issue link. Also builds a counts-only outcome card for a pilot. Use when the user says "send feedback", "report a bug", "report a problem", "something's broken", "this didn't work", "I have an idea for the plugin", "suggest a feature", "tell the developer", "share my outcome card" or "how did the pilot go?".
license: MIT
---

# Send feedback

The person who shared this plugin wants to hear what breaks or confuses, without any tracking. This skill turns a complaint into a short report they can act on, and keeps the user's private details out of it.

## 1. Ask two things, at most

In one message: what happened (or the idea), and what they expected instead. If the problem came up in this conversation, draft both answers from what you saw and ask them to confirm or correct. Note which skill or step it was (setup phase, daily run, tailoring, apply, interview prep, dashboard) and whether it's a bug, an idea or a question.

## 2. Build the report

In the job-search folder, with the shell that reaches it:

```
python3 tools/feedback.py report --kind bug --skill "<skill or step>" --what "<what happened>" --expected "<what they expected>"
```

It writes `feedback/reports/<date>-<n>.md` and prints it. The script removes emails, phone numbers, links, folder paths, the user's name, their contacts and the companies in their tracker, and adds only the plugin version, Python and OS, settings in outline, health-check findings and counts. It never attaches a resume, profile, note, posting or contact.

If the folder or a shell isn't reachable, write the same sections by hand (What happened, What I expected, Skill or step, Plugin version from the plugin's manifest) with nothing personal in them.

Read the report yourself before showing it. Remove anything that still identifies the user, an employer they applied to or a person they know, and say what you removed. If a detail is needed to understand the bug (for example "the Greenhouse form for a role in Germany"), describe it generically.

## 3. Show it and get a yes

Show the report in full and ask: "Send this as it is, change something, or keep it here?" Nothing goes anywhere without their yes.

## 4. Deliver it

- **Where it goes.** `support.email` in `settings/config.json` is the maintainer's address. If it's empty, ask once: "Who should get this: the person who shared the plugin with you (their email), or a GitHub issue?" Save an email answer to `support.email` (read-modify-write) so they aren't asked again.
- **By email:** with the Gmail connector, create a draft to that address, subject `Job Search Autopilot feedback: <six-word summary>`, the report as the body, and give them the draft link to review and send. Log it: `python3 tools/safety.py record --channel feedback --to "your Gmail drafts" --what "feedback report"`. The plugin never sends it: Gmail sending should be Blocked in the connector's tool permissions (setup's safety step). Without Gmail, give them the subject and body in a code block to paste into their email.
- **By GitHub issue:** give them `support.issues_url` and the report in a code block, and tell them to choose "Bug report" or "Idea" and paste it. Never put report text in a link's address.

End with one line: where the report is saved, and that it holds no personal details.

## The outcome card (pilot users)

When the user says "share my outcome card", or a pilot week ends: `python3 tools/feedback.py outcome`. It writes `feedback/outcome-<date>.md` with counts only (weeks active, applications, asks sent and answered, conversations started, first calls, offers, minutes to the first package, plugin version) and no names, companies, titles or text. Show it in full, then deliver it exactly as in section 4, only on their yes: their own email draft to `support.email`, or a GitHub issue they paste. Never more often than they ask.

## Never

Send anything without the user's yes; include file contents, names, companies, contacts, pay or criteria; add usage tracking of any kind.
