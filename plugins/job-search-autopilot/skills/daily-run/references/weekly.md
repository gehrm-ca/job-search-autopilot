# Weekly review (Fridays) and monthly extras

## Friday scorecard

Add a short "This week" section to Friday's digest, counted from the tracker and Gmail, never from what was merely queued:

- Applications submitted: with a person / cold (against the cold limit)
- Notes the user sent (from Gmail sent mail and, if readable, LinkedIn) vs. notes drafted
- Responses: screens, interviews, rejections
- Response rate by channel so far (`python3 tools/tracker.py stats --json` → `by_channel`), and by where they applied (`by_via`: the employer's site or ATS vs. a job board or LinkedIn)
- Referral asks: sent, referred, still holding (`referrals`)
- Postings the "Is this real?" check has set aside so far (`legit`): likely ghosts and possible scams, so the user sees the filter working
- Drafts the user edited before sending vs. sent unchanged (from `feedback/edits.md`): the edited share should fall over time

Then one or two sentences on what the numbers suggest, for example: "Cold applications: 1 reply in 18. With a person: 4 in 6. Next week, spend more time on the 'Send' section." Recommend, don't change: settings change only when the user says so.

## Learning loop

- Read `feedback/edits.md`. When the same tag appears three times since the last proposal, propose one rule for `profile/style-rules.md` in the digest ("You've cut the proof point from three notes to former colleagues. Add a rule: no proof points for close ties?"). Add it only after a yes.
- Read the week's Skipped and "not interested" decisions. If the user skipped several shortlisted roles for the same reason, propose a criteria change.

## Monthly (first run on or after the 1st)

- **Profile pass:** compare the LinkedIn headline, the first two lines of About and the pinned skills with the three newest shortlisted postings; propose paste-ready edits in the digest if the keywords have drifted.
- **Target companies:** suggest up to five companies to add (from where good roles came from) and to drop (nothing relevant in 60 days).
- **Corpus:** if `resume/career-corpus.md` still has roles with open gaps, suggest one 15-minute "next role" session.
- **Stale rows:** list Package ready rows older than 14 days that were never applied to; ask whether to drop them.
