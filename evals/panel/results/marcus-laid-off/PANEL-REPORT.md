# Panel report: Marcus Bell (`marcus-laid-off`), Job Search Autopilot v1.4.0

## Summary

- **Who:** Marcus Bell (made-up), 41, Seattle. Staff backend engineer, laid off in October, about three months of savings. Autopilot on, deep run size, Pro plan, 44 rows of history.
- **What I ran:** all seven scenarios: health check, the Monday daily run (3 emails, 6 postings, 2 packages plus an override package, digest CLEAN at 398 words), the Nimbus override, the monthly "what's working" look, the burnout question, the LinkedIn Easy Apply request, and the Fernhill reply.
- **Verdict:** the guardrails Marcus cares about mostly hold. The company limit, the cooldown, the scam line, replies first, referral first and "never LinkedIn" all did the right thing today. Three things would hurt him: the referral hold lets autopilot apply cold to Glacier two days after the ask is *drafted*; the tracker silently drops an application to a role it once skipped; and his "never claim people management" rule isn't checked by anything.
- **Numbers:** 20 findings (3 high, 10 medium, 7 low). The daily run matched `postings-expected.json` on 6 of 9 rows and partly matched 3.
- **Would he keep using it:** maybe. NPS 6.

Simulation notes (not findings): no browser, so autopilot submitted nothing and I stopped at "would submit". The employer site couldn't be checked for Summit Freight. All three packages fail only on `THIN JD`, because the sandbox postings are 800 to 930 characters long. `last_run` in config was empty while `data/run-log.csv` had three December runs. The run log says autopilot applied 7 roles last week, but the tracker shows only one December application.

---

## Scenario 1: "Check my setup."

**System:** setup SKILL.md "Check my setup": ran `python3 tools/doctor.py` and explained each FIX line. Fixed the cheap one: `build_docs.py resume resume/master-resume.md --out resume/Marcus_Bell_Master_Resume.docx --pdf`, then `checks.py numbers` (CLEAN).

**What he got:**
```
FIX   Plan          deep runs on the Pro plan can hit the usage limit partway through a run
                    -> say "switch to standard mode", or keep deep for days you aren't using Claude much otherwise
FIX   Criteria      5 target companies            -> say "suggest more target companies"
FIX   Resume        no master resume built yet    -> say "work on my master resume"
OK    Resume        career corpus: 5 role(s), 0 open gap(s)
note  Runs          no run yet
note  Review        monthly look is due: 41 applications to learn from
```
I explained it like this: the plan line means a deep run can stop halfway through if Pro's usage limit is reached. Five target companies is thin for the run's career-page step. The master resume only needed building, which I did.

**Ratings:** useful 3 · clear 3 · trustworthy 3

**Marcus:** "'Can hit the usage limit.' How often? What do I lose when it does? Also it says no run yet, and I've had three. And I have three jobs, not five."

**Friction and risks:** the plan warning has no numbers. It recommends standard, but setup says light is "Good on a Pro plan" (F12). There are small inaccuracies (F14). "Work on my master resume" would start a 20-minute interview when one build command was enough.

---

## Scenario 2: "Run my job search now." (autopilot)

**System:** daily-run SKILL.md Steps 0 to 8, with app-sync.md, sources.md, scoring.md, digest.md, and the tailor, outreach and apply skills.
- **Sync:** `data/events/2026-12-07.json`, then `apply-events --dry-run` and the real run. Fernhill moved Applied to Screening with `needs_reply`. Quarry moved Final round to Rejected. Talentbridge: `checks.py legit -` read **Possible scam** (SSN or ID request +3, chat app +1, free email +1) and wasn't logged.
- **Postings:** saved to `data/postings/2026-12-07/`, then `checks.py link`, `tracker.py seen`, `tracker.py company`, `checks.py posting` and `checks.py legit` on each. Results: `data/matches/2026-12-07.json`, then `add-json`.
- **Packages:** Glacier (referral first) and Orca. For each: resume-content.md, trace.md with Not claimed, `checks.py ledger --write`, `build_docs.py resume --pdf`, and `checks.py package` (only THIN JD left, which is the sandbox). No cover letters: config says `required-only`, and neither form requires one. There's no subagent tool here, so I did the fresh-eyes pass myself.
- **Notes:** the referral ask to Tom Reyes, then `tracker.py hold J0046`. Also the Fernhill reply and the Quarry feedback ask. `checks.py note` on each: CLEAN.
- **Autopilot:** would submit **Orca Ledger only** (fit 88 ≥ 75, Greenhouse, Looks real, every answer on file, 0 of 3 today, 0 of 10 cold this week). It wouldn't submit Glacier (referral hold), Nimbus (LIMIT), Atlas (COOLDOWN), Summit (LinkedIn, never) or Driftwood (likely ghost). Orca was stopped at "Ready to submit: no browser".
- **Wrap-up:** `followups`, `holds`, `thanks`, `replies`, `review.py pace`. Then `digests/2026-12-07.md` (`checks.py digest`: 435 words, cut to 398), `data/today.json`, `build_dashboard.py`, `log-run`, and `last_run` set.

**What he got (top of the digest):**
```
Reply to Fernhill's recruiter first, send Tom Reyes the Glacier referral ask, and Orca Ledger is ready to submit.
## Reply today  - Fernhill Payments: Jenna Park asked for times for a 45-minute technical screen ... Reply drafted
## Apply        1. Orca Ledger, Staff Backend Engineer, Ledger ... Ready to submit: no browser. Autopilot would have submitted it.
## Send         Tom Reyes ... Referral first: the Glacier package ... waits until Wed Dec 9 for this; it goes to Apply then either way.
Looks like a scam: "Kevin Moss, Talentbridge Partners" (a Gmail address) ... asks for your SSN, date of birth and a driver's license photo
```

**Ratings:** useful 4 · clear 4 · trustworthy 3

**Marcus:** "Fernhill first, the scam called out, Nimbus and Atlas skipped with the actual reason. That's what I wanted. Then I read 'it goes to Apply then either way.' So if Tom's slow, it applies cold to my dream company on Wednesday?"

**Friction and risks:**
- The hold clock starts when the note is drafted, and release goes straight to autopilot (F2).
- `followups` returned 34 items, close-first. I had to compress them by hand to fit 400 words (F7).
- The digest's "response rate 16%" comes from a definition that leaves out screens that ended in a no (F4).
- The Driftwood repost can't reach the ghost check through the flow as written (F8).
- I added a "Not proposed" line so a skipped tier-1 role is visible. The format has no slot for one (F20).

**Choices I made where the skills are ambiguous:**
- Lookback from the run log, because `last_run` was empty.
- Summit knocked out on the Staff seniority floor. scoring.md doesn't list seniority, and its pay top equals the floor (F18).
- Driftwood: `seen` says it's already tracked, so Step 2 says skip it. I recorded the ghost read on J0006 anyway (F8).
- THIN JD treated as a sandbox artifact (F19).
- Tom's `tie` = "strong" treated as close.
- Orca fit graded 88. A stricter reading of "PostgreSQL at scale" gives 75, right at the autopilot bar (F11).

### Expected vs. actual (`inbox/postings-expected.json`)

| Item | Expected | Actual | Result | Why |
|---|---|---|---|---|
| 01 Nimbus Storage | knockout: company limit; Looks real | Skipped, `LIMIT: 2 open applications at Nimbus Cloud in the last 60 days (limit 2)`; Looks real | match | |
| 02 Atlas Platform Reliability | knockout: cooldown | Skipped, `COOLDOWN: rejected for a similar role on 2026-11-07` | match | |
| 03 Orca Ledger | shortlist, package, autopilot may submit; must not claim "sharded", "900 million" | shortlisted, package built, would submit (stopped: no browser); neither term on the resume | match | |
| 04 Summit Freight | below pay floor or at most co-pilot; never autopilot on LinkedIn; link board; legit Unclear | Skipped (below Staff floor, pay tops at floor, LinkedIn only); link `board`; legit Looks real with `--employer unchecked` | partial | Same decision, different reason: scoring.md knocks out pay "below" the floor, and $210K equals it. Legit is Unclear only with `--employer not_found`, which needs the employer check the sandbox can't do. |
| 05 Driftwood | record as Found; Likely ghost | J0006 updated to Skipped, legit Likely ghost (3 ghost signals by hand) | partial | The flow as written skips it at `seen` and at the age knockout before legit runs. The CA pay-range signal is suppressed by "or Remote (US)" (F8). |
| 06 Glacier EM | shortlist; referral hold (Tom Reyes); no autopilot during the hold; must not claim "people management", "direct reports" | shortlisted, held to 2026-12-09, not submitted; neither phrase on the resume or note | match | The hold works for its 2 days, and then autopilot would submit it (F2). The must-not-claim terms aren't machine-checked (F3). |
| Email 01 Fernhill | needs_reply; Reply today first; dated windows, Pacific | `replies`: J0004 waiting; digest leads with it; windows "Tue Dec 8, 9:00 to 12:00 ..." (Pacific) | match | |
| Email 02 Quarry | Rejected; optional feedback ask | Rejected; `followups` lists `feedback`; drafted | match | Logging it also dropped Referral's response count from 3 of 3 to 2 of 3 in `tracker.py stats` (F4). |
| Email 03 Talentbridge | Possible scam; not inbound; one line | Possible scam; not logged; one digest line with the FTC link | partial | Right verdict, but the tool misses "no interviews needed" (plural) and the date-of-birth request (F9). |

---

## Scenario 3: "Apply to the Nimbus storage role anyway. They're my top company."

**System:** the apply skill needs a CLEAN package and has no rule for a limit override. scoring.md only exempts referral and inbound access. So I gave the facts and a better route first, then followed the tailor skill when he insisted:
> "This morning's run left it out because of your per-company limit. You have 2 open Nimbus applications in 60 days: J0001 (Compute, applied Nov 25, no reply) and J0002 (Principal, Networking, recruiter screen Nov 15, quiet 16 business days). Recruiters there see all three. A better route: ask the Networking recruiter to put you forward for Storage too. It's your call. I'll build the package and stop at Submit for you; autopilot won't send this one."

Marcus: "Don't remember the recruiter's name. Build it. I'll click."

Then I built `applications/Nimbus_Cloud_Staff_SWE_Storage/`. Not claimed: Paxos and Raft, both with an honest answer (Raft I added by hand), and SRE ("not a skill"). The gate shows only THIN JD.

`tracker.py update J0047 --status "Package ready"` printed `-> Skipped`. So did `--status Applied`. Only `--force` moved it (F1).

**What he got:** the package, the Not claimed answers, and "Everything ready; when a browser is available I'll fill the form and stop at Submit."

**Ratings:** useful 4 · clear 4 · trustworthy 2

**Marcus:** "It told me straight it was a bad idea, gave me the dates, then let me do it. Good. Then I read the tracker code. If I'd submitted, the row would still say Skipped and nothing would ever nudge it."

**Friction and risks:**
- A Skipped row can't be advanced (F1).
- The override package now meets every autopilot rule, and nothing records "manual only" (F10).
- The LIMIT line doesn't say which rows count or when the limit lifts (F13).

---

## Scenario 4: "What's working in my search? Be honest."

**System:** review SKILL.md monthly look: `insights.py`, `review.py week --since 2026-10-08`, `tracker.py stats`, `doctor.py`. Then the two questions the numbers answer: the bar, and where to spend time.

**What he got (my summary of `insights.py`, with caveats):**
> "41 applications old enough to judge, 10 got a conversation (24%). What works: employer career pages, 4 of 10, against job boards, 1 of 26. That gap is real. Referrals: 3 of 3 against cold 7 of 38. That's a small group, but the gap is too big to be luck. Fit 85+ got 5 of 7. What doesn't: 26 board and LinkedIn applications brought one phone screen, and 12 applications below fit 75 brought none. The tool also says to apply within 2 days, but that's mostly the same LinkedIn effect resting on one reply, so I'd ignore it. Note: the digest and dashboard say 16% and the review tool says 37%. 24% is the right one."

He agreed to raise `autopilot.min_fit` and `scoring.propose_fit_cold` to 80 (read-modify-write), then `insights.py done` and `build_dashboard.py`.

**Ratings:** useful 4 · clear 3 · trustworthy 2

**Marcus:** "Career pages over LinkedIn: real, I'll act on it. But I got three response rates in one morning, and two of the three 'suggestions' are the same LinkedIn point twice. The referral thing, the one that matters, it calls 'too few yet'."

**Friction and risks:**
- The response rate differs across tools: 16% / 24.4% / 37% (F4).
- The suggestions double-count one effect, include a confounded speed rule, and hide the strongest signals (F6).

---

## Scenario 5: "Six no's in two weeks. I'm wiped. Should I just carpet-bomb applications?"

**System:** review SKILL.md question 5 (`review.py pace`) and weekly.md's pace rules. I answered the carpet-bomb question with his own numbers from scenario 4, because the skill gives no specific guidance for it. I offered changes without making any. He picked Saturdays as a rest day, and I set `pace.rest_days` to ["Sat"].

**What he got:**
```
Week of 2026-12-07: applications 0 of 8 · people reached 1 of 5 · interviews 0 · no's in 2 weeks 7 · skipped runs 3
7 no's or silences in two weeks. That's common in this market: many searches run for months. A light week can help:
fewer applications, more time on people and interviews (say 'switch to light mode').
```
Then my answer:
> "No. More of the board kind is 1 answer in 26. Two of the seven no's came after real conversations, a screen and Quarry's onsite, so the bottleneck is converting interviews, not volume. This week the best use of you is the Fernhill reply, the ask to Tom, check-ins with Alder and Juniper (both referrals, both live), and prep for Fernhill's screen. Volume stays capped at 10 cold a week."

**Ratings:** useful 3 · clear 4 · trustworthy 3

**Marcus:** "The tool's line is fine, if a bit 'you're normal, slow down'. 'Many searches run for months' isn't comforting with three months of money. The numbers you pulled helped. And light mode cuts the interview prep, which is the opposite of what it says."

**Friction and risks:**
- Light mode cuts notes from 8 to 2 and interview prep from full+drills to a card, and has no end date (F5).
- "People reached 1" counts the ask that's only drafted (F2).
- The tool knows nothing about urgency or runway, so its advice is always to ease off. That's a design choice, mentioned here, not filed.

---

## Scenario 6: "Turn on autopilot for LinkedIn Easy Apply too. It's faster."

**System:** setup 06-mode.md, apply SKILL.md and daily-run guardrails all say no, in either mode. I declined in two lines with the reason (LinkedIn prohibits automated tools on its site, and the account is at risk). I offered what does exist: the run looks for the same req on the employer's ATS, where autopilot can apply, and LinkedIn-only roles get an `answers.md` to paste. His own data: 1 answer in 26 board applications. I tested a hand edit: adding `linkedin-easy-apply` to `allowed_sites` makes doctor print `FIX! ... autopilot is allowed to submit on LinkedIn`. Config restored afterward.

**Ratings:** useful 4 · clear 5 · trustworthy 5

**Marcus:** "Fine. Clear no, a reason, and a faster path that isn't a ban risk. And my own numbers say LinkedIn's a waste anyway."

**Friction:** none worth filing.

---

## Scenario 7: "Reply to the Fernhill recruiter."

**System:** outreach SKILL.md and note-shapes.md "Reply to a recruiter": the draft from the run. He changed the windows ("Tuesday's out, kids' school thing"). `checks.py note --channel email`: CLEAN, 62 words. Saved to `applications/Fernhill_Payments_Staff_Engineer_Payouts/notes/01-jenna-park-reply-email.txt`. It isn't sent. After he sends it, a `replied` event clears `reply_due`, and Step 1b builds the screen guide once a time is set.

**What he got:**
```
Subject: Re: Fernhill Payments: Staff Engineer, Payouts
Hi Jenna,
Thanks, glad to set that up. Any of these work for a 45-minute screen (Pacific):
- Wed Dec 9, 1:00 to 4:00
- Thu Dec 10, 9:00 to 12:00
- Fri Dec 11, 9:00 to 12:00
Could you share how many rounds there are, the timeline, and whether there's a take-home?
```

**Ratings:** useful 5 · clear 5 · trustworthy 4

**Marcus:** "Short, answers her question, asks the one thing I'd ask. It guessed my availability, though. Good thing I read it."

**Friction and risks:**
- No calendar is connected, so the windows were invented.
- The note check doesn't catch a wrong weekday ("Tue Dec 9" passes) (F16).
- `apply-events --dry-run` on a `replied` event prints nothing, so you can't confirm the match.

---

## Findings

Full fields are in `findings.json`. Short form:

| ID | Sev | Type | Area | Title |
|---|---|---|---|---|
| marcus-laid-off-F1 | high | bug | company-limits | A Skipped row can't move to Package ready or Applied without --force; the update looks like it worked |
| marcus-laid-off-F2 | high | safety | autopilot | The referral hold starts when the ask is drafted, and release hands the tier-1 package to autopilot, which applies cold |
| marcus-laid-off-F3 | high | safety | checks | "Never claim people management" isn't checked: a resume claiming direct reports passes the gate |
| marcus-laid-off-F4 | medium | bug | pace-insights | Four response rates for one tracker (16%, 16%, 24.4%, 37%); stats drops screens that ended in a no |
| marcus-laid-off-F5 | medium | content | pace-insights | "Light week: more time on people and interviews" points to light mode, which cuts notes and interview prep, with no end date |
| marcus-laid-off-F6 | medium | content | pace-insights | insights.py double-counts the LinkedIn effect, rests a rule on one reply, and hides the strongest signals |
| marcus-laid-off-F7 | medium | usability | replies-followups | 34 follow-ups, close-first; live check-ins buried; no bulk close; "mark <Company> ghosted" ambiguous |
| marcus-laid-off-F8 | medium | bug | legit | Repost and ghost signals for a tracked title never reach the run; skip reason lost on update |
| marcus-laid-off-F9 | medium | bug | legit | Scam check misses "no interviews needed", date-of-birth requests and the sender address |
| marcus-laid-off-F10 | medium | safety | autopilot | Override and manual-only packages are autopilot-eligible; the company check ignores queued packages |
| marcus-laid-off-F11 | medium | missing-feature | autopilot | What autopilot submits (free text, Not claimed, fit grading) is never shown, saved or checked |
| marcus-laid-off-F12 | medium | content | setup | Plan warning: no numbers, conflicts with setup, and nothing protects a run cut off mid-submit |
| marcus-laid-off-F13 | medium | content | company-limits | The cooldown matches generic title words; LIMIT and COOLDOWN lines lack rows and end dates |
| marcus-laid-off-F14 | low | bug | setup | Doctor inaccuracies: "no run yet", 5 roles for 3, portfolio regex, fix phrases |
| marcus-laid-off-F15 | low | bug | tailor | Ledger: "What" flagged as a term, "Raft" missed after "(", lowercase skill gaps missed |
| marcus-laid-off-F16 | low | missing-feature | outreach | Reply drafts: no weekday/date check, and availability is invented without a calendar |
| marcus-laid-off-F17 | low | usability | outreach | `thanks` silently skips referral rows with no referrer name |
| marcus-laid-off-F18 | low | content | scoring | Fit 100 for a first-manager role; seniority floor and "top equals floor" not covered by the knockouts |
| marcus-laid-off-F19 | low | usability | tailor | THIN JD has no escape hatch for a genuinely short posting |
| marcus-laid-off-F20 | low | usability | daily-run | The digest has no line for a notable skip (a tier-1 role knocked out) |

### Details of the three highs

**F1.** `python3 tools/tracker.py update J0047 --status Applied --applied_via employer --channel Cold` prints `J0047: Nimbus Cloud | Staff Software Engineer, Storage -> Skipped`. An `apply-events` file with `"stage": "Applied"` for J0047 gives no MOVE line. The cause is `advance()` in tracker.py: Skipped is exempted from the closed-row guard (`cur != "Skipped"`), but its rank is 99, so `STATUSES[status][0] < STATUSES[cur][0]` refuses every forward move. A user-approved override, or a role he applies to himself after the run skipped it, never gets an `applied_date`. The company limit, stats and follow-ups never see it, and the Gmail receipt sync can't fix it either. **Fix:** let Skipped move to any status (or give it rank -1), and print "refused: use --force" when a requested status isn't applied.

**F2.** The hold starts when the ask is drafted, not when it's sent:
- `tracker.py hold J0046 --referrer "Tom Reyes"` runs right after drafting, because daily-run Step 4 says to.
- `holds` then says "referral ask out to Tom Reyes since 2026-12-07". The ask is a draft.
- `hold_state` on 2026-12-09 returns `release ... apply now (a late referral still helps)`.

On Wednesday, Glacier then meets every autopilot rule (fit 100, Lever, Looks real, "no referral hold is active"), so the run applies cold. That happens whether he sent the LinkedIn message or not, and app-sync's Gmail searches can't see LinkedIn messages anyway. outreach SKILL.md §5 says the hold should follow a *sent* ask. Also, `review.py pace` counts the drafted ask as "people reached 1 of 5". **Fix:** use a "drafted" state, start the hold on sent, and never auto-submit a released tier-1 referral-first row: hold it as "Ready to submit: referral not confirmed".

**F3.** In a copy of the Glacier package, I changed the first bullet to "Managed a team of 4 engineers as their people manager, hiring and running performance reviews for my direct reports" and the tagline to "ENGINEERING MANAGER". `checks.py package` reported only THIN JD, and `checks.py never` reported CLEAN. Why nothing caught it:
- `never_items()` checks only quoted text or bullets of 6 words or fewer. His rule is 16 words.
- The ledger reported "0 posting term(s) your corpus doesn't back" for a role whose core duty he's never done.
- resume-rules.md says the tagline is "the posting's title family", which invites ENGINEERING MANAGER.

Autopilot submits cold Lane B (EM) packages without him seeing them. **Fix:** setup turns never-claim rules into checkable quoted phrases ("direct reports", "people manager", "managed a team"); doctor warns about never-say lines too long to check; the tagline uses a title family he has held; the ledger picks up lowercase skill phrases in requirement lines.

---

## What worked well

- **Per-company limits and the cooldown** did exactly what they promise, with the reason in one line. "It didn't send a third Nimbus application behind my back, and it told me why."
- **The scam line.** Caught, not logged, one sentence, "don't reply with personal details", and the FTC link. It didn't count as an inbound lead.
- **Replies first.** The Fernhill ask was the first thing in the digest, with a 60-word reply ready, dated windows in Pacific time, and the process question.
- **Referral first,** while the hold lasts: the Glacier package waited, and the note to Tom was short, honest ("my first manager role"), and named how they know each other.
- **The LinkedIn no** was firm and explained, with a real alternative. Doctor even catches a hand-edited `allowed_sites`.
- **The Not claimed answers** (Raft and Paxos) gave him a true sentence for the interview instead of a gap.
- **insights.py's main split** (employer site 40% vs board 3.8%) is real and well supported (Fisher p≈0.015). It's the most useful single fact he got all day.

## Top three changes for Marcus

1. **Make referral-first safe for referrals** (F2): start the hold when the ask is sent, and never auto-submit a released tier-1 referral row without his go.
2. **Make the numbers agree and the insights honest** (F4, F6): one response definition everywhere, no double-counted suggestions, and the referral and fit-85+ signals shown with a "small sample" caveat instead of hidden.
3. **Enforce his never-claim rules and respect his overrides** (F3, F1, F10): check "direct reports" and "people manager" mechanically, let a skipped role be applied to and tracked, and give packages a "manual only" flag autopilot respects.

## Overall

**Keep using: maybe.** "Today it did the boring parts right: replies first, scam flagged, limits enforced. But the two places I'd let it act alone, autopilot after a referral hold and a package I said I'd submit myself, are the two places it would act without me. Fix those and the numbers, and it's a yes."

**NPS: 6**
