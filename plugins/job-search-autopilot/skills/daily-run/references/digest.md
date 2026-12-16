# The digest

One message a day, readable on a phone in under two minutes. At most `notifications.digest_max_words` (default 400) words above the drafts, outside code blocks and links. Drafted notes and replies go under a `## Drafts` heading at the end, in code blocks so they copy cleanly; nothing below that heading counts toward the limit.

**One order, always:** Offer, Reply today, Interviews coming up, Ask, Apply, Submitted (autopilot), Send, Follow up, Skipped, Coming up, Drafts. Leave out any section with nothing in it. The order is the day's order: answer people, ask people you know, then apply (roles with a path first, cold ones last).

**Plain style** (`notifications.digest_style` is `plain`): no internal terms. Say "a strong match (84)" not "Fit 84", "you know someone there" or "nobody there yet" not "Access", "skills you don't claim" not "Not claimed", "your applications" not "pipeline". Under Send, add one line on how to send each note ("Copy it, open LinkedIn, click Message on her profile, paste"). `python3 tools/checks.py digest` flags internal terms in plain style.

## Format (`digests/<YYYY-MM-DD>.md`)

```
# Job search, <Weekday, Mon D>

<One sentence: what needs them today. E.g. "Two asks to send, three roles to apply to, and a screen with Orbit on Thursday.">

<Always, even at zero (`python3 tools/paths.py conversations --json`):> Conversations started this week: <total> (<asks_answered> answered asks, <employer_replies> employer replies). <At zero: "None yet: the asks below are the fastest way to change that.">

<Only if something was skipped or assumed:> What I couldn't do: <one line each>

<Only when `python3 tools/review.py due` exits 0:> A week in: say "review my first week" (about 10 minutes) to tune your search.

<Only on the day a coach's note is written:> Your coach's note for <Month> is in coach/<YYYY-MM>.md: <the focus in a few words>.

<Only during a light week:> Light week until <date>: half the applications, the same care for interviews and replies.

## Offer
<Only while an offer is open (`python3 tools/offer_compare.py --json`, rows with "open": true). Always the first section.>
- **<Company>** (<status>): <annualized value> a year, <tier>; <base_vs_target, when set>. Deadline <Wed 12/9, 2 days> <or "none in writing yet: ask for one">.
  Still to get in writing: <items>. Drafted: <speed-up notes to Orbit and Fernway / the ask for more time>. Say "help me decide" for a memo.

## Reply today
<Only when `python3 tools/tracker.py replies` lists something, in its order (soonest due first). Right after Offer: a fast reply is worth more than anything else below it. One draft per person.>
- <When `inbound` is true, first:> **<Company> reached out**: <contact>, <title>, about <role>. Is this real? <Looks real: their own domain, a named role>. Reply drafted below: what you're looking for, three times, two questions.
- **<Company>**: <contact> asked <for times for a screen / a pay expectation / a portfolio link>; <due in 2 days / waiting 1 day>. Reply drafted below.
```
<the drafted reply>
```

## Ask
<The day's asks (`python3 tools/paths.py asks --json`, up to `run_plan.py`'s `asks`), each drafted under Drafts.>
- **<Name>** at <Company> for the <Role> role: <kind: a referral / an intro / a 15-minute catch-up>. Why them: <the path's why, e.g. "worked together at Northgate Bank, 2017 to 2020; last emailed June 2026">. <For a held package:> The <Company> package waits for this until <date>, then goes to Apply either way.
<Then, when due: nudges (`paths.py nudges`, one each, never two) and this week's reconnect notes (`paths.py revive`, no ask).>
<When a tier-1 company has no path (`paths.py gaps --tier 1`), one line:> No one you know at <Company> yet: <its first suggestion>.

## Apply
<Roles with a path first, then cold ones, at most `cold_today` cold, and only when no warmer role is ready.>
1. **<Company>, <Role>** (<location>, <pay or "pay unposted">)
   <Only when the "Is this real?" read was Unclear, or Likely ghost with a person behind it:> Check first: <signal, e.g. "posted 45 days ago and reposted in October">.
   Fit <82>: meets 7 of 8; gaps: <...>. Access: <who, or "cold">.
   Posting: <direct link, the employer's own> · Package: applications/<dir>/ · Not claimed: <terms, or omit>
   <Autopilot only: "Submitted 8:14" or "Ready to submit: <reason it waited>">
2. ...

## Submitted
<Autopilot only: each application submitted this run, with its record.>
- **<Company>, <Role>**, <time>: record in applications/<dir>/submitted.md. <Anything held: "Held: <reason>".>

## Send
**<Name>**, <title> at <Company>. <Relationship line, e.g. "Former colleague (2019-2021)" or "Connected 2022, likely a former classmate: confirm">. <Channel: LinkedIn message / connection request / email draft link>
<For a referral ask on a held package:> Referral first: the <Company> package waits until <date> for this; it goes to Apply then either way.
```
<note text>
```

## Skipped
<Every day, even when it's zero: `python3 tools/tracker.py skipped --since <lookback date>` gives the counts by reason and the skips worth a second look.>
Skipped 11: 6 outside your lanes, 3 below your pay floor, 2 older than 30 days. <Possible scams are counted here too.>
<Only when it lists any:> Worth a second look: <Company, Role> (<tier 1 / you know someone there / a strong match>), skipped for <reason>. Say "why did you skip <company>?" for the details.

## Coming up
- <Only after a quick start, while `python3 tools/quickstart.py next --json` returns a step; one a day, last in this section:> Setup, <3> minutes: <Request your LinkedIn connections export>. Say "<set up my LinkedIn>", or "skip" for another day.
- Debrief: Harbor Health yesterday. Three quick answers: how it went (1 to 5), the question that threw you, the setup that would have made it easier.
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

## The closing line

The digest's last line (above the drafts) names what can be done today, built from the sections that have items: "Say 'apply to 1 and 2', 'send the Orbit note', or 'reply to Dana'." Never a fixed sentence, and never an action that isn't on the page.

## Delivery

- **Email** (not in local-only mode): log the draft with `python3 tools/safety.py record --channel gmail-draft --to "your Gmail drafts" --what "daily digest"`. `python3 tools/render_digest.py digests/<date>.md` writes the HTML version; use it as the body of the Gmail draft when the Gmail tool accepts HTML, otherwise the Markdown. The email stays a draft unless the user chose otherwise in setup.
- **Quiet search** (`situation.quiet_search.enabled`): `tools/notify.py` sends only the generic line, and the run's final message (which a phone shows) is that generic line too. The full digest stays in the folder and the dashboard.

Check first: `python3 tools/checks.py digest digests/<date>.md`. Over the limit: shorten the fit and access lines to one line each and move detail to the dashboard; never cut a posting link, a drafted note, or an interview.

- **Email** (`notifications.email_digest`): with the Gmail connector, a draft to `notifications.email_to`, subject `Job search: <Mon D> (<n> to apply)`. Send it only if `email_send_mode` is `"send"` and this session has a tool that sends mail; otherwise leave the draft. If Gmail can't create drafts here, skip email and say so in the final message.
- **Telegram** (`notifications.telegram`): `python3 tools/notify.py telegram digests/<date>.md` (it shortens the digest automatically). Exit code 3: Telegram couldn't be reached and the message was queued; it goes out when the background sender or `notify.py flush` next runs. Exit code 4: Telegram rejected the message (token revoked or chat missing); say in the final message that the user should run the Telegram setup again.
- **Phone**: the scheduled task's notification shows the run's final message, so end the run with the digest's first sentence and the Apply list's company names.

If a channel fails, say so in the final message; never retry more than once.
