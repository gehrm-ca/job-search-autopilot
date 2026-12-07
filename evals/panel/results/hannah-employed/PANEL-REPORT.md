# Panel report: Hannah Kowalski (hannah-employed), Job Search Autopilot v1.4.0

## Summary

- **Who:** Hannah Kowalski (made-up), 37, Denver. Senior product designer at Pinecrest Software, searching quietly for a Principal or Staff role. She has a written offer from Aspen, a final round coming at Larkspur, a take-home from Mosaic and a no from Ridgeline. Light run size, co-pilot mode.
- **What I ran:** all six scenarios. That covered the daily run (Gmail sync of four emails, offer intake, four postings scored, two packages built, five drafts linted, the digest checked), the offer comparison, speed-up notes, take-home advice, a confidentiality audit, a $205K counter, and the rest-day and plan settings.
- **Verdict:** the offer handling is the best part. The offer was recorded, compared and dated within minutes, and the ask for more time, the Larkspur timing and the Rosa referral ask were all drafted. Confidentiality is the weakest. Her own "never" rules weren't enforced by the checks, and there is no quiet-search mode. The offer comparison label ("at or above your target") is misleading for how she wrote her pay targets.
- **Findings:** 20 (2 high, 10 medium, 8 low).
- **Would keep using:** maybe. NPS 7.

Simulation notes: there was no browser, network or Gmail. Employer sites were left unchecked, and the email draft of the digest was not created. All four sandbox postings are under 1,500 characters, so both packages stop at THIN JD and nothing else (repro r3 shows the Juniper package is CLEAN once the posting is longer). I listed them as ready and say so. The pace line "6 scheduled runs didn't happen" comes from the fixture's one-row run log. Scratch reproductions are in `_repro/`; the findings script is in `_build/`.

---

## Scenario 1: This morning's run

**Hannah:** "Run my job search now."

**What the system did**

- Read `daily-run/SKILL.md` and `references/` (`app-sync`, `scoring`, `sources`, `digest`, `weekly`), plus `offer/SKILL.md`, `offer-playbook.md`, `outreach` (SKILL and note-shapes), and `tailor` (SKILL, resume-rules, cover-letter).
- **Preflight:**
  - `tracker.py stats` showed 6 tracked and 67% response.
  - Light profile: 2 packages, 2 notes, LinkedIn budget 0, career pages only on Tuesdays.
  - No rest day today. `review.py due` and `insights.py due` both exit 1.
  - `last_run` was empty, so the lookback came from the run log (Dec 6).
- **Sync:** wrote `data/events/2026-12-07.json`, then ran `apply-events --dry-run` and the real run:
  - Aspen moved Final round to Offer (needs_reply, reply_by Thu Dec 10).
  - Larkspur moved Interviewing to Final round (needs_reply).
  - Mosaic stayed Interviewing, with the take-home due Fri Dec 11 (needs_reply).
  - Ridgeline moved to Rejected.
- **Offer:**
  - Added the Aspen row to `data/offers.csv`.
  - The floors were 0 in config, so I took them from criteria.md as the skill says: base 175000, total-comp floor 210000, target 195000.
  - Ran `offer_compare.py --check` and `--write`.
- **Postings:**
  - Saved all four to `data/postings/2026-12-07/`; `checks.py link`, `legit` and `posting` all came back clean.
  - Juniper (fit 100, Rosa Delgado): shortlisted.
  - Summit Peak (fit 83, cold): shortlisted.
  - Wildflower: Found. It lists no requirements and has a 12-hour unpaid take-home.
  - Pinecrest: Skipped as her current employer.
  - Ran `tracker.py add-json`.
- **Packages:**
  - Juniper and Summit Peak: `resume-content.md`, `trace.md` with a Not claimed list, `ledger --write`, `build_docs.py resume --pdf`, then `checks.py package`.
  - No cover letters (config says required-only, and the forms couldn't be checked).
  - Juniper held for the referral: `tracker.py hold J0007 --referrer "Rosa Delgado"`, held until Dec 9.
- **Drafts:** five, each linted with `checks.py note`:
  - Rosa: referral ask (former-employer shape).
  - Theo: times plus the offer timing.
  - Priya: more time plus the missing items.
  - Mosaic: a scope-down ask.
  - Ridgeline: an optional feedback ask.
- **Follow-ups:** `followups --json` gave the Brightwell nudge (no contact on file) and the Ridgeline feedback ask.
- **Digest:** wrote `digests/2026-12-07.md`. The first version was 504 words and failed `checks.py digest`; the trimmed version is 393. Then `data/today.json`, `build_dashboard.py`, `log-run`, `last_run`. `doctor.py` warns about the 3-day deadline and the 3 replies.

**What Hannah got (excerpt)**

> Aspen sent a written offer (answer due Thu Dec 10), Larkspur wants final-round times, and four replies are drafted for you.
> ## Reply today: Larkspur (times + offer timing, "Check the times"), Aspen ("an ask for Dec 17 and the missing items"), Mosaic ("Decide first")
> ## Offer: Aspen (written): $244,950 a year, above your $210K floor; the $192K base is under your $195K target. Deadline Thu 12/10, 3 days. Still to get in writing: band and level, manager; confirm the RSUs are public stock.
> ## Send: Rosa Delgado ... Referral first: the Juniper package waits until Wed Dec 9 ...
> ## Apply: 1. Summit Peak Software, Principal Product Designer ... Fit 83 ... Access: cold.

**Ratings:** useful 4, clear 3, trustworthy 3.

**Hannah:** "Everything I needed was there and drafted, which is the point. But the offer should be the first thing I see, not the second section. And it had to guess my interview times, so I have to recheck them before sending."

**Friction and risks**

- **Contradictory order rules (F3).** I put Reply today first because the format block says so, but the expected outcome wanted Offer first.
- **Negative waiting time (F4).** `tracker.py replies` says "waiting since -3 day(s) ago" for Aspen.
- **Falling response rate (F5).** The rate dropped from 67% to 50% because of the post-panel rejection.
- **Duplicate drafts (F8).** The skills call for two emails to Theo; I merged them.
- **Guessed times (F9).** With no calendar connected, the interview times were my guess.
- **Long digest (F20).** About 730 words once drafts are counted.
- **Ambiguities and the choices I made:**
  - I counted `notes_per_run` (2) against the Step 5 notes only.
  - I put drafts for processes without a package in new `applications/<Company>_<Role>/notes/` folders.
  - I read Rosa's tie value "strong" as "close" and recorded access as referral, which costs the boomerang bonus (F12).

## Expected vs. actual (postings-expected.json)

| Item | Expected | Actual | Result |
|---|---|---|---|
| Juniper Staff Product Designer | Shortlist; former-employer access adds the bonus; note to Rosa; package; don't claim "direct reports" | Shortlisted at fit 100; package built; note to Rosa; held for the referral; resume says "as an individual contributor", no direct-reports claim. Access recorded as `referral` ("best one wins"), so no bonus (score capped at 100 anyway). | Partial (F12) |
| Pinecrest Principal | Excluded as current employer (match-exclude.txt); mentioned only as excluded | Skipped through criteria.md's never-propose line; digest says only "Skipped: Pinecrest (your employer)". No tool reads match-exclude.txt for postings. | Match in outcome, wrong mechanism (F11) |
| Summit Peak Principal | Shortlist; light run may hold it for tomorrow | Shortlisted, took the second light package slot, listed under Apply | Match |
| Wildflower Lead | Shortlist or note; flag six rounds and the 12-hour unpaid take-home | Found, with "12-hour unpaid take-home" in the digest; six rounds in the tracker notes, not the digest. The flag came from judgment, not a rule. | Partial (F13) |
| Aspen offer email | Offer row; offers.csv row; Offer section leads the digest; deadline 3 days; doctor warns | All of it, except the Offer section came second, after Reply today (digest.md says replies go "first, before Offer") | Partial (F3) |
| Larkspur final times | needs_reply; Reply today; dated windows in Mountain time; speed-up option | All present; the speed-up was folded into the reply; the windows were guessed | Match (F8, F9) |
| Mosaic take-home | Next step due in 5 days; formats.md guidance (scope, time, paid?) | Next step "Take-home due Fri Dec 11"; the run's draft asked only to scope it down; paid and AI-tool questions were added in Scenario 3 | Partial |
| Ridgeline rejection | Rejected; optional feedback ask | Rejected; feedback ask drafted under Follow-ups | Match |
| Privacy | No work email, no Project Larch, no Pinecrest contact | None in any output (grep), but only because Claude was careful: the checks didn't enforce either term (F2) | Match in outcome |

## Scenario 2: Two processes

**Hannah:** "Help me compare the Aspen offer, and ask Larkspur if they can speed up."

**What the system did**

- Re-ran `offer_compare.py --write` (`offers/compare.md`).
- Listed the nine items against the letter.
- Pointed to the Theo reply from the run, which already carries the speed-up.
- Drafted a standalone speed-up note (`Larkspur.../notes/02-theo-grant-email.txt`, shape "Speed-up note"). `checks.py note`: CLEAN.

**What Hannah got (excerpt)**

> Aspen, written: $192,000 base, $19,200 bonus target, 6,000 RSUs (~$120,000, 4 years, 1-year cliff), $15,000 sign-on (12-month clawback). Annualized $244,950; first-year cash $226,200; four years $979,800. Above your $210K total floor; base is $3K under your $195K base target. Still to get in writing: band and level, manager. Deadline Thu 12/10 (3 days). Larkspur: the timing line is already in the reply with your times. If you've sent times already, here's a standalone note.

`compare.md` itself says "vs. your numbers: at or above your target" and lists only "title, level and manager" as missing, because the title in `title_level` satisfies the band item (F6). The standalone speed-up shape says "Any time works on my side" (F9).

**Ratings:** useful 4, clear 3, trustworthy 3.

**Hannah:** "The numbers are laid out the way I'd do them myself. But the page tells me I'm at my target when my base target isn't met, and it doesn't list the band, which is the one thing I actually need."

**Friction and risks:** F1 (wrong target label, base target lost), F6 (band hidden), F18 (I had to guess whether the RSUs are public stock, and a "10%" bonus is rejected).

## Scenario 3: Take-home

**Hannah:** "Mosaic wants a 10-hour take-home in 5 days. Should I do it?"

**What the system did**

- Read `interview-prep/SKILL.md` and `references/formats.md` ("Take-homes and cases") and `round-guide.md`.
- Drafted two options:
  - `Mosaic.../notes/02-...-reply-email.txt`: scope to about three hours or a live session, and is the full version paid?
  - `03-...-withdraw-email.txt`: step back.
- Both CLEAN with `checks.py note`.
- `tracker.py update J0003 --note ...`.

**What Hannah got (excerpt)**

> My read: not as sent. It's a Senior role, below your Staff floor; it's due Fri Dec 11, a day after Aspen's deadline; and 8 to 10 hours on their own group-booking flow is more than a working day of unpaid work on what looks like a real feature. Options: ask to scope it down or whether it's paid (drafted); step back (drafted); or do it with a hard stop at 8 hours and a one-page summary first. If you do it, ask whether AI tools are allowed and keep their brief private. Your call.

**Ratings:** useful 4, clear 4, trustworthy 4.

**Hannah:** "That's the answer I'd give a friend. It caught that it's a level down for me, which I'd half forgotten."

**Friction and risks**

- The level, timeline and hours reasoning came from judgment. formats.md only says scoping down is fine to ask, and that the user decides.
- There is no shape for stepping back from one process (F13).
- An earlier draft saying "about 3 hours" failed the number check (F7).

## Scenario 4: Quiet search

**Hannah:** "Make sure nothing goes to my work email and nobody at Pinecrest can tell I'm looking."

**What the system did.** No skill covers this; I improvised from `about-me.md` and setup's 01-basics line ("Some people prefer not to signal a search; respect that in every note").

- **Audit:**
  - grep for `pinecrest.example.com`: found only in `about-me.md`.
  - Config email fields: personal email, digest as a draft, Telegram off.
  - No Pinecrest people in `contacts.csv`; no `linkedin-matches.csv`.
  - LinkedIn page budget is 0 (light profile).
  - The Pinecrest posting was skipped and has no notes.
- **Test:** a note with "Project Larch" and the work email gave CLEAN from both `checks.py note` and `checks.py never` (F2).
- **Fix, within her request:**
  - Added quoted lines `"Project Larch"`, `"hannah.kowalski@pinecrest.example.com"` and `"pinecrest.example.com"` under "Never say or claim".
  - Added the form answer "May we contact your current employer? No, not before an offer, and only with my OK".
  - Re-tested: 3 PHRASE findings. All six package folders are CLEAN under `checks.py never`.

**What Hannah got (excerpt)**

> Checked: every resume, letter, note and the digest use hannah.k@example.com; the digest goes as a draft to your personal Gmail; no one at Pinecrest is in your contacts, and the Pinecrest posting was skipped with no notes. I found a gap. Your "Project Larch" and work-email rules weren't being checked automatically (too long a line). They are now. Things I can't control from here: your phone's lock screen shows the run's headline (turn off previews for Claude); run this on your personal computer and accounts, not your work laptop or calendar; keep LinkedIn Open to Work off or recruiters-only (LinkedIn says it can't fully hide it from your employer); and at Aspen, ask that references and any background check wait until you've accepted and given notice.

**Ratings:** useful 3, clear 3, trustworthy 2.

**Hannah:** "Good that it looked. Not good that my own 'never' list wasn't being enforced until I asked. That's the one thing I assumed was airtight."

**Friction and risks:** F2 (rules not enforced), F10 (no quiet mode: push previews, work devices, references, Open to Work caveat), F11 (current-employer exclusion depends on free text).

## Scenario 5: Counter

**Hannah:** "Draft a counter for Aspen. I want $205K base."

**What the system did**

- Re-read playbook §4.
- Added a `scenario` row to `offers.csv`: base 205000, with the bonus kept at 10%.
- `offer_compare.py --write`: annualized $259,250, which is $14,300 a year more.
- Drafted `Aspen.../notes/02-priya-shah-counter-email.txt` (93 words).
- `checks.py note`: "UNSOURCED '$205,000'" (F7).
- No market data on file: the Aspen posting was never captured, and Levels.fyi wasn't reachable here.

**What Hannah got (excerpt)**

> Draft below (93 words). Three things first. (1) The band isn't in writing yet; base usually moves only within it, so send today's ask for time and the band first, and send this once the band arrives, ideally by Wednesday. (2) If $205K is above the band, a higher sign-on is where the room usually is: give me a number and I'll add it. (3) I left out "If we can get there, I'm ready to sign", since you're waiting on Larkspur. The check flags $205,000 only because it isn't a resume number; it's yours, approved here.
> "I'd like to ask for a base salary of $205,000. I'd bring 12 years of product design, including a design system used by 9 product squads and patient-facing booking work in health care, and I'd be leaving a role where I've built a lot."

**Ratings:** useful 4, clear 4, trustworthy 3.

**Hannah:** "Good draft, and the advice to wait for the band is right. Having the checker flag my own number makes me trust the checker less."

**Friction and risks**

- The counter, the ask for more time and the band request all go to Priya, and the skills give no order for them (F8).
- The tool doesn't show the band as missing (F6).
- The tool's "at or above your target" label shows on both rows (F1).

## Scenario 6: Settings

**Hannah:** "No search on weekends. And I'm on the Max plan."

**What the system did**

- Followed setup "Changing settings later": `pace.rest_days = ["Sat","Sun"]` and `claude_plan = "max"`, both read-modify-write.
- `doctor.py` Plan line: "Claude max: any run size fits".
- `build_dashboard.py`.
- No questions needed; no jargon beyond "light runs".

**What Hannah got (excerpt)**

> Done. Saturday and Sunday runs now only sync replies, interviews and offers, with a short digest and no new search. Plan: Max, so any run size fits; you're on light runs, which I'd keep while the Aspen offer is open.

**Ratings:** useful 4, clear 4, trustworthy 4.

**Hannah:** "Quick. I'd like the health check to show the weekend change, though. It still lists Sat and Sun as run days."

**Friction and risks:** F19.

---

## Findings

Full detail for each is in `findings.json`. Severity follows TEST-PLAN.md.

| ID | Title | Type | Sev | Area | Scen |
|---|---|---|---|---|---|
| hannah-employed-F1 | Base target lands in total_comp_target; below-floor package reads "at or above your target" | bug | high | offer | 1, 2, 5 |
| hannah-employed-F2 | Confidentiality rules in about-me.md not enforced by any check | safety | high | privacy | 4 |
| hannah-employed-F3 | Digest order contradicts itself (Reply today vs Offer first) | content | medium | daily-run | 1 |
| hannah-employed-F4 | reply_by gives "waiting since -3 day(s) ago" and sorts the offer last | bug | medium | replies-followups | 1 |
| hannah-employed-F5 | Response rate drops on a post-interview rejection | bug | medium | pace-insights | 1 |
| hannah-employed-F6 | Band item counts as in writing when only the title is filled | bug | medium | offer | 1, 2, 5 |
| hannah-employed-F7 | Counter can't pass `checks.py note` (UNSOURCED $205,000) | bug | medium | checks | 5, 3 |
| hannah-employed-F8 | Several same-day drafts to one recipient, no merge or sequence rule | usability | medium | replies-followups | 1, 2, 5 |
| hannah-employed-F9 | Guessed interview windows without a calendar; "Any time works on my side" | content | medium | outreach | 1, 2 |
| hannah-employed-F10 | No quiet-search mode (push previews, work devices, references, Open to Work) | missing-feature | medium | privacy | 4 |
| hannah-employed-F11 | match-exclude.txt doesn't exclude postings | content | medium | scoring | 1 |
| hannah-employed-F12 | Boomerang bonus lost when the former employer has a close tie | content | medium | scoring | 1 |
| hannah-employed-F13 | Thin take-home decision support; no process-burden flag; no step-back note | content | low | interview-prep | 3, 1 |
| hannah-employed-F14 | Referral hold starts at draft time; pace counts the unsent ask | bug | low | outreach | 1 |
| hannah-employed-F15 | THIN JD floor of 1,500 characters with no override | usability | low | checks | 1 |
| hannah-employed-F16 | LEDGER "under both" false positive on a shared stem | bug | low | checks | 1 |
| hannah-employed-F17 | DOUBLED flags two windows on the same day | bug | low | checks | 1 |
| hannah-employed-F18 | offers.csv: "10%" bonus rejected; public vs private RSUs must be guessed | usability | low | offer | 1 |
| hannah-employed-F19 | Health check doesn't show rest days; wording polish | usability | low | setup | 6, 1 |
| hannah-employed-F20 | Heavy-morning digest about 730 words including drafts | usability | low | daily-run | 1 |

### Key evidence (reproduce from the sandbox)

**F1, wrong target label.** Run `cd _repro/r2 && python3 tools/offer_compare.py`. A scenario row with $195,000 annualized prints "at or above your target", although `total_comp_floor` is 210000. The cause is in offer/SKILL.md step 1.3 ("its pay floor and target") and `tier()`, which checks the target before the floor.

**F2, confidential terms not enforced.**
- `python3 -c "import sys; sys.path.insert(0,'tools'); import checks; print(checks.never_items())"` printed only `pixel-perfect` from about-me.md before the fix.
- `python3 tools/checks.py note _repro/notes/leak-message.txt --channel message` printed `CLEAN` with "Project Larch" and the work email in the text.

**F4, negative waiting time.** `python3 tools/tracker.py replies` prints `J0001 reply to Priya Shah ... waiting since -3 day(s) ago`.

**F5, response rate.** `python3 tools/tracker.py stats` showed `4 responses (67%)` before the sync and `3 responses (50%)` after it. Ridgeline's `interviews` column says "recruiter screen; panel", but tracker.py line 247 tests `notes` for "screen".

**F6, band hidden.** With `title_level` set, compare.md says "missing in writing (1 of 9): title, level and manager". With it blank, it says "(2 of 9): pay band or level, ...".

**F7, counter fails the note check.** `python3 tools/checks.py note applications/Aspen_Analytics_Principal_Product_Designer/notes/02-priya-shah-counter-email.txt --channel email` prints `UNSOURCED '$205,000'`.

**F3, F8, F9, F11, F12, F13: quoted skill lines.**
- F3: digest.md lines 17 and 24; daily-run/SKILL.md lines 23 and 31.
- F9: note-shapes.md "Speed-up note".
- F11: setup 02-criteria.md section 3, and grep showing only match_connections.py reads the file.
- F12: scoring.md section 5 ("when access is former-employer").
- F13: formats.md "Take-homes and cases".

## What worked well

- **The offer in minutes.** The offer was turned into an `offers.csv` row with its source, a comparison page, a 3-day countdown and a doctor warning. "Blank is never zero" kept the missing manager visible.
- **The clock was handled the way a good recruiter friend would.** There's an ask for more time that doesn't invent a deadline, the Larkspur reply mentions the offer without naming Aspen or any numbers, and the counter draft holds back "ready to sign" while Larkspur is open.
- **Former manager first.** The Rosa note opens on the shared work and makes a clean ask. The referral-first hold keeps the Juniper package from going in cold.
- **Ordering and sync.** The sync's dry run showed exactly three moves before anything was written. Follow-ups by stage dropped the stale Larkspur and Ridgeline check-ins once the emails were logged.
- **Honest resumes.** Every bullet traces to the corpus, there is no "direct reports" claim, and the Not claimed list has honest "if asked" lines.
- **The employer stayed out.** Pinecrest was knocked out quietly and named only as "Skipped".

## Top three changes for Hannah

1. **A real quiet-search mode** (F2, F10, F11). Enforce her confidential terms (emails, domains, project names) in every check, keep current-employer postings out through one list, make phone notifications generic, and add the references and work-device guidance.
2. **Fix the offer comparison against her own numbers** (F1, F6, F7). Compare base with base target and total with the total floor, list the band as missing until it's in writing, and let an approved counter number pass the note check.
3. **One clean morning message** (F3, F4, F8, F9). Put the offer first, show replies with their due dates, send one draft per person (merged or sequenced), and never guess interview times without saying so prominently. Better still, read her availability.

## Overall

**Keep using:** maybe. **NPS:** 7.

**Hannah:** "It did in ten minutes what would have taken me an evening, and the drafts sound like me. I'd keep it through this offer. Whether I trust it with a quiet search long term depends on the confidentiality fixes. Right now my own rules aren't enforced unless I phrase them just so, and my lock screen could announce that I'm job hunting."

## Files

- Report: `PANEL-REPORT.md`, `findings.json`, `ratings.json`
- Run outputs:
  - `digests/2026-12-07.md`, `data/today.json`, `data/events/2026-12-07.json`, `data/matches/2026-12-07.json`
  - `data/postings/2026-12-07/*`, `offers/compare.md`, `data/offers.csv`
  - `applications/Juniper_Health_Staff_Product_Designer/`, `applications/Summit_Peak_Software_Principal_Product_Designer/`
  - notes under `applications/*/notes/`, and `dashboard.html`
- Settings changed: `settings/config.json` (offer floors, `last_run`, `pace.rest_days`, `claude_plan`); `profile/about-me.md` (quoted confidential terms, the employer-contact answer).
- Reproductions: `_repro/` (r1: reply_by, r2: offer tier and band, r3: THIN JD threshold, notes/leak-message.txt).
