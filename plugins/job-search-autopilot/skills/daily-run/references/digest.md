# The digest

One message a day, readable on a phone in under two minutes. At most `notifications.digest_max_words` (default 400) words outside code blocks and links. Notes go in code blocks so they copy cleanly and don't count toward the limit.

## Format (`digests/<YYYY-MM-DD>.md`)

```
# Job search, <Weekday, Mon D>

<One sentence: what needs them today. E.g. "Three roles to apply to, two notes to send, and a screen with Orbit on Thursday.">

<Only if something was skipped or assumed:> What I couldn't do: <one line each>

<Only when `python3 tools/review.py due` exits 0:> A week in: say "review my first week" (about 10 minutes) to tune your search.

## Offer
<Only while an offer is open (`python3 tools/offer_compare.py --json`, rows with "open": true). Always the first section.>
- **<Company>** (<status>): <annualized value> a year, <tier>; <base_vs_target, when set>. Deadline <Wed 12/9, 2 days> <or "none in writing yet: ask for one">.
  Still to get in writing: <items>. Drafted: <speed-up notes to Orbit and Fernway / the ask for more time>. Say "help me decide" for a memo.

## Reply today
<Only when `python3 tools/tracker.py replies` lists something, in its order (soonest due first). Right after Offer: a fast reply is worth more than anything else below it. One draft per person.>
- **<Company>**: <contact> asked <for times for a screen / a pay expectation / a portfolio link>; <due in 2 days / waiting 1 day>. Reply drafted below.
```
<the drafted reply>
```

## Apply
1. **<Company>, <Role>** (<location>, <pay or "pay unposted">)
   <Only when the "Is this real?" read was Unclear, or Likely ghost with a person behind it:> Check first: <signal, e.g. "posted 45 days ago and reposted in October">.
   Fit <82>: meets 7 of 8; gaps: <...>. Access: <who, or "cold">.
   Posting: <direct link, the employer's own> · Package: applications/<dir>/ · Not claimed: <terms, or omit>
   <Autopilot only: "Submitted 8:14" or "Ready to submit: <reason it waited>">
2. ...

## Send
**<Name>**, <title> at <Company>. <Relationship line, e.g. "Former colleague (2019-2021)" or "Connected 2022, likely a former classmate: confirm">. <Channel: LinkedIn message / connection request / email draft link>
<For a referral ask on a held package:> Referral first: the <Company> package waits until <date> for this; it goes to Apply then either way.
```
<note text>
```

## Coming up
- <Thu Dec 4, 10:00> Orbit Analytics, product sense interview. Prep guide: interviews/Orbit_Analytics/<date>-product-sense.html
- Reply from <name> at <company>: <one-line summary>. Suggested reply below.

## Follow-ups
<From `python3 tools/tracker.py followups --json`, in its order. Every row ends with an outcome: a reply, a closed row, or a decision to let it go.>
- <Company>, <role>: 9 days since applying. Nudge drafted for <contact> (in the package's notes folder).
- <Company>, <role>: 6 business days since the interview. Check-in drafted for <recruiter>.
- <Company>, <role>: 30 business days without word. Say "mark <Company> ghosted" to close it.
- <Company>: said no after the panel. Optional: a two-line reply asking for one piece of feedback (drafted).
- Thank <referrer>: the <Company> role ended (<outcome>). Note drafted.

Looks like a scam: <sender or company>, "<role>": <the signal, e.g. "interview over WhatsApp and a check to buy equipment">. Don't reply with personal details.

Pipeline: <n> active, <n> applied this week (<n> cold of <cap>), response rate <n>%. Dashboard: dashboard.html
<Only when `python3 tools/review.py pace --json` has a suggestion other than "On your way":> <the suggestion, one line>
```

Omit any empty section or line. In co-pilot mode, end with: `Reply "apply to 1 and 3" in Claude and I'll fill them in for you to submit.`

## today.json (the dashboard's Today view)

Write `data/today.json` with the same content as structured data:

```json
{"date": "2026-12-01",
 "replies": [{"id": "J0040", "company": "", "contact": "", "asked": "times for a screen", "since": "2026-11-30", "draft": "applications/<dir>/notes/<file>"}],
 "apply": [{"id": "J0042", "company": "", "role": "", "fit": 82, "access": "1st-degree", "url": "",
            "package": "applications/<dir>", "location": "", "salary": "", "status": "Package ready",
            "why": "meets 7 of 8; gaps: card issuing. Priya Shah works there."}],
 "send": [{"to": "", "company": "", "channel": "LinkedIn message", "relationship": "", "text": ""}],
 "live": [{"company": "", "role": "", "what": "Product sense interview", "when": "2026-12-04", "guide": "interviews/<Company>/<date>-<round>.html"}],
 "offers": [{"company": "", "status": "written", "annualized": 226500, "deadline": "2026-12-09", "missing": ["start date"]}],
 "holds": [{"id": "J0043", "company": "", "role": "", "referrer": "", "hold_until": "2026-12-03"}],
 "skipped": [{"company": "", "role": "", "reason": ""}]}
```

A row on a referral hold goes in `holds`, not `apply`, until `python3 tools/tracker.py holds` says RELEASE.

## Delivery

Check first: `python3 tools/checks.py digest digests/<date>.md`. Over the limit: shorten the fit and access lines to one line each and move detail to the dashboard; never cut a posting link, a drafted note, or an interview.

- **Email** (`notifications.email_digest`): with the Gmail connector, a draft to `notifications.email_to`, subject `Job search: <Mon D> (<n> to apply)`. Send it only if `email_send_mode` is `"send"` and this session has a tool that sends mail; otherwise leave the draft. If Gmail can't create drafts here, skip email and say so in the final message.
- **Telegram** (`notifications.telegram`): `python3 tools/notify.py telegram digests/<date>.md` (it shortens the digest automatically). Exit code 3: Telegram couldn't be reached and the message was queued; it goes out when the background sender or `notify.py flush` next runs. Exit code 4: Telegram rejected the message (token revoked or chat missing); say in the final message that the user should run the Telegram setup again.
- **Phone**: the scheduled task's notification shows the run's final message, so end the run with the digest's first sentence and the Apply list's company names.

If a channel fails, say so in the final message; never retry more than once.
