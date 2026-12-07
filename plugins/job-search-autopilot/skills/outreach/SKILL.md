---
name: outreach
description: Drafts networking notes, referral asks, recruiter and hiring-manager messages, follow-ups, thank-yous, speed-up notes when an offer arrives, and withdrawal notes in the user's own voice for Job Search Autopilot, starting from how the user actually knows each person. Notes are always drafts the user sends; nothing is sent automatically. Use when the user says "draft a note to <name>", "who do I know at <company>?", "ask <name> for a referral", "follow up with <recruiter>", "write a thank-you to <interviewer>", "reply to <name>", "reply to the recruiter", "ask for feedback", or when the daily run drafts notes for packaged roles, replies and follow-ups.
---

# Outreach

Applications with a person behind them get answers far more often than cold ones, so these notes matter more than any resume tweak. Every note is a draft: the user sends it, from their own account.

## 1. Who to write to (per role)

In this order, at most three people per role, and never invent a person, title or link:
1. Close ties at the company (`data/contacts.csv`, `tie` = close).
2. First-degree connections there (`data/linkedin-matches.csv`).
3. The hiring manager, only when the posting names them or the user's own browsing found them; label "likely" with the evidence when inferred from public pages.
4. The recruiter named on the posting or in an email thread.

## 2. The relationship read (before any draft)

At most three lookups per person:
1. `data/contacts.csv`: if the person is there with `how_we_know`, use it.
2. An existing thread (Gmail; LinkedIn messages if a browser can read them): the history and the register to continue in.
3. `Connected On` in `linkedin-matches.csv` against the user's employment dates in the corpus: a connection made while both worked at the same company is "likely a former colleague at <employer>: confirm".
4. Their profile's experience and education against the user's: shared employer or school.

Write a `Relationship:` line for every note: what was found and whether it is confirmed or inferred. New people go into `contacts.csv` with `tie` (close, acquaintance or stranger) and the evidence.

## 3. Write the note

Follow `references/note-shapes.md` for the shape that fits, `profile/voice.md` for how the user sounds, and `profile/style-rules.md` for learned rules (they win over defaults). The essentials:
- The opener names the relationship specifically.
- One idea, one direct ask, an easy out, the user's sign-off.
- Proof by tie: close ties get no proof point; acquaintances get one plain-words story without a number; strangers get one story with at most one approved number.
- It could not have been sent to anyone else: it names the company, the role or team, and (for anyone not close) one credential that connects to their work.
- No day words ("today", "Monday"); no attachments promised unless attached.
- Recruiters get fit and logistics; hiring managers get relevance and impact. Never the same note to both.

## 4. Check and save

Save each note as `applications/<dir>/notes/<nn>-<first-last>-<channel>.txt` (channel: connection, message, inmail, email). For emails, the first line is `Subject: ...`. Run `python3 tools/checks.py note <file> --channel <channel>` and fix every finding. Limits: connection request 300 characters (aim for 200), message 600 (aim for 400), email 150 words (cold email 100).

If Gmail is connected and the channel is email, a Gmail draft may be created for the user to send; never send it.

## 5. After they send

When the run (or the user) shows a note was sent: mark it in `contacts.csv` (`last_contact`, `status`). A referral ask drafted for a package the user hasn't applied to yet holds that package: `python3 tools/tracker.py hold <id> --referrer "<name>"` records it as drafted (no clock yet). When the user says they sent it: `python3 tools/tracker.py referral <id> --status asked` starts the hold (the daily run releases it when the person answers or the hold ends). If the sent text differs from the draft, log both in `feedback/edits.md` with a pattern tag. One nudge at most, after 5 business days with no reply; then move on. After an interview the daily run's `followups` names the next note (check-in, last note, or an optional feedback ask after a no).
