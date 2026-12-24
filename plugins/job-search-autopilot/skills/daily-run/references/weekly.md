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
- Pace: `python3 tools/review.py pace` (applications and people reached against `pace` targets, no's in the last two weeks, skipped runs) and its suggestion, word for word
- Conversations started this week and this month (`python3 tools/paths.py conversations --days 7`, then `--days 30`), first: the leading measure
- Bad luck or a problem? `python3 tools/coach.py week`: its lines word for word, right after the counts. The first says whether a quiet stretch is likely bad luck (keep going) or a reason to change one thing (fit, resume or how you apply); on "change", name the Coach's bottleneck and one of its levers (`coach.py bottleneck`), and propose it only through the coach skill. The second is the day of the search against the typical timeline. The rest compare reply rates by channel with published ones, only where there are enough applications.
- Optional, one line: "Two LinkedIn numbers for the Coach? Search appearances and recruiter messages this week (your profile, Analytics)." Record answers with `python3 tools/review.py visibility --appearances <n> --recruiter-messages <n>` (the be-found skill, section 4); skip quietly if they don't answer
- Rebuild the network map (`python3 tools/paths.py build`) and give the tier-1 coverage in one line (`python3 tools/paths.py coverage --tier 1`)

A long search is tiring, and candidates say the silence is the worst part. Count what the user did (applications sent, people reached, interviews), not outcomes they can't control, and say plainly when the week's targets are met. After `pace.rejection_streak_light` no's or silences in two weeks, suggest a light week; never switch it unasked.

Then one or two sentences on what the numbers suggest, for example: "Cold applications: 1 reply in 18. With a person: 4 in 6. Next week, spend more time on the 'Send' section." Recommend, don't change: settings change only when the user says so.

## Learning loop

- Read `feedback/edits.md`. When the same tag appears three times since the last proposal, propose one rule for `profile/style-rules.md` in the digest ("You've cut the proof point from three notes to former colleagues. Add a rule: no proof points for close ties?"). Add it only after a yes.
- Roles the user passed on: `python3 tools/passes.py suggest`. When it names a reason with three passes or more, propose its rule in one line (the apply skill, "Passing on a role"); keep it only on a yes (`passes.py keep`), and on a no run `passes.py decline` so it isn't asked again for 30 days. One proposal a week at most.

## Monthly (first run on or after the 1st)

- **What's working:** if `python3 tools/insights.py due` exits 0, put its top suggestion in the digest with "say 'what's working in my search?' to go through it" (the review skill runs the full look). Never change a setting from it unasked.
- **Profile pass:** compare the LinkedIn headline, the first two lines of About and the pinned skills with the three newest shortlisted postings (`python3 tools/checks.py profile profile/linkedin-edits.md`, the be-found skill); propose paste-ready edits in the digest if the keywords have drifted. Never in a way that reveals a quiet search.
- **Target companies:** suggest up to five companies to add (from where good roles came from) and to drop (nothing relevant in 60 days).
- **Corpus:** if `resume/career-corpus.md` still has roles with open gaps, suggest one 15-minute "next role" session.
- **Stale rows:** list Package ready rows older than 14 days that were never applied to; ask whether to drop them.
