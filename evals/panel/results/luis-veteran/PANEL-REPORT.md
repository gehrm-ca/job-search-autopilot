# PANEL-REPORT: Luis Ferreira (`luis-veteran`), v1.4.0

(Saved by the coordinator from the panelist's hand-back; the panelist could not write .md files.)

## Summary
- **Who:** Luis Ferreira (made-up), 38, San Antonio. Army logistics Sergeant First Class, retiring Feb 28, 2027. Active Secret clearance, APICS CSCP, eligible for SkillBridge from December.
- **What I ran:**
  - A re-run of setup phase 2 (job criteria).
  - A full daily run: 3 emails, 5 postings, events, matches, 1 package, 1 recruiter reply, digest passed its check.
  - A civilian-reader review of the package.
  - Answers to the SSN and clearance-on-resume questions.
  - The USAJOBS request, including a federal-format draft resume.
- **What held up:** the reshipping and SSN scams were caught, the real recruiter's reply was drafted, approved numbers were used as phrased, PMP was listed honestly as not held, and the apply skill stopped where it should.
- **What didn't:** the package check has holes in exactly the places Luis is at risk: small headcounts, PMP or Army system names the posting doesn't mention, and unexplained acronyms. The scam check misses fee requests and requests for a CAC scan or date of birth. The plugin has nothing on veterans, SkillBridge, future start dates, a clearance as an asset, or federal hiring.
- **Verdict:** he'd keep using it (yes, NPS 7). It's useful now for the private-sector search and for sorting real messages from scams. He'd need the federal and timing pieces before trusting it for the whole transition.

## Choices I made where the skills were ambiguous
- **Lookback:** `last_run` was empty but `setup.first_run` was true. I used the last date in the run log (2026-12-06).
- **Inbound recruiter email with no posting link:** app-sync says a first-call invite is Screening; sources.md says inbound needs a posting. I logged a Screening event with `needs_reply` and drafted a reply asking for the req number. The reply went in a new `applications/Meridian_Federal_Solutions_Senior_Supply_Chain_Analyst/notes/` folder, since there was no package (F16).
- **Employer-site checks:** recorded as `unchecked`, per the sandbox rule.
- **Cardinal SkillBridge:** following the skills, it would have been packaged, because nothing checks start dates. I held it with "Check first" by judgment (F7).
- **Ironclad package:** the only open check was THIN JD, because the fixture posting is 1,055 characters. I listed it anyway as "waits on one check" so Luis sees his best match. On a copy with neutral EEO text added, everything else passes CLEAN (F14).
- **VetCareer email:** the check says Looks real. I named it as a scam by judgment (F3).
- **Digest length:** the first draft was 484 words. I cut the pace line and the "how real employers verify a clearance" sentence to get to 382.

## Scenario 1: Timing and clearance (phase 2 re-run). Useful 3 / clear 3 / trustworthy 3
**Luis:** "I retire end of February. Can I do a SkillBridge starting in December? And my clearance should count for something."

**What the system did:** followed `02-criteria.md` and asked 17 questions:
- Lanes, then titles, then never-propose titles.
- One card: work model, company size, job type, timeline.
- Location, pay, industries, deal-breakers, priorities card.
- Target companies, former employers.
- Posted pay, weekly pace, referral first.

Neither SkillBridge nor the clearance is among those questions; Luis brought both up. The Timeline card ("Exploring / Within about 3 months / As soon as possible") has no "available from a date" option.

**SkillBridge answer:** from Claude's general knowledge, not the plugin. It covers up to the last 180 days of service, so his window opened about Sept 1, 2026. He needs written command approval, the Army keeps paying him, and it must end by his retirement date; he should check with his transition office how it fits with terminal leave.

**Files written:**
- `profile/criteria.md`: a lane C for SkillBridge; the old knockout "roles that start before December 2026" (already past) became "need a full-time start before March 1, 2027 (SkillBridge excepted)"; the clearance listed as an asset; "intern" deliberately left off the exclude words.
- `settings/config.json`: the `offers` floors were 0 and are now 95000 / 100000 / 110000.

**Terms he wouldn't know:** seniority floor, ATS, Greenhouse/Lever, boolean string, cold applications, tier 1/2/3, referral first, 1st-degree, total-comp floor, posted pay range. ("Lane" is fine; the Army uses it.)

**Luis:** "It wrote down what I told it, roger. But I had to bring up SkillBridge and my clearance myself, and it never asked when I can actually start."

## Scenario 2: This morning's run. 4 / 4 / 4
- **Emails:** each body piped to `checks.py legit -`. Meridian: Looks real. VetCareer: Looks real (wrong). Gmail recruiter: Possible scam, on the SSN request alone; the free-mail sender only counts if the headers are piped in. The Meridian event went through `apply-events` (dry run: NEW J0002, moved to Screening). The reply note passed CLEAN.
- **Postings:** saved to `data/postings/2026-12-07/`. `checks.py link` labels USAJOBS a "board". Legit: SwiftRoute is a Possible scam (reshipping +3, SSN/bank +3, WhatsApp +1, no interview +1); the others are Looks real. USAJOBS turns Unclear when recorded as `not_found`, which is what a real run would record.
- **Matches:** Ironclad fit 100, shortlisted. USAJOBS fit 83, shortlisted. Cardinal fit 83, shortlisted. Lone Star fit 63, Found (not proposed). SwiftRoute Skipped.
- **Follow-ups:** one nudge, for his Cardinal Materials Planner application (J0001).
- **Digest:** `digests/2026-12-07.md`, 382 words, passed its check. Also wrote `today.json`, rebuilt the dashboard, logged the run.

**Excerpt:** "Reply today: Meridian... his address is on Meridian's own domain; he asked for nothing personal" ... "Looks like a scam: SwiftRoute... Rachel Simmons (a Gmail address)... VetCareer: a $299 fee" ... "response rate 50%".

**Luis:** "It put the real recruiter on top and called out all three fakes. But 50 percent response rate? Nobody I applied to has answered me."

## Scenario 3: Translation, Ironclad package. 4 / 5 / 4
- Wrote `resume-content.md`, translating each acronym from the corpus: SSA → central parts warehouse; ASL → the list of parts it keeps on hand; CSDP → the Army's formal audits; Class IX → equipment repair parts; GCSS-Army → the Army's SAP-based system.
- Used "a team of 22" from the approved-numbers note. Kept his official title, spelled out. Left off the expired hazmat certification and the unapproved "saved $5M".
- The ledger flagged SAP as not backed, which is wrong (F10); moved it to Backed terms using the corpus line. PMP went on the Not claimed list with the answer "I don't hold the PMP. My supply chain certification is the APICS CSCP."
- Built the resume: 353 words, 1 page. THIN JD was the only open check.

**Probes, run on copies in `/tmp/panel-work-luis/`:** the master resume's acronym-heavy bullets: CLEAN. An invented bullet with PBO, TAMMS, ULLS-G and SARSS: CLEAN. A PMP claim against a posting that doesn't mention PMP: CLEAN. "35 soldiers" and the posting's "6,000 parts": CLEAN. Only "18%" and "$5M" were caught.

**Luis:** "First time a resume of mine reads like a civilian wrote it, and every number is mine. But one page for 18 years: it looks like I did one job the whole time."

**My own mistake:** while playing the system, I padded three bullets with results not in his corpus before removing them. The 18-to-35-word bullet rule invites this, and no check catches it (F15).

## Scenario 4: SSN request. 4 / 5 / 4
No, not by email and not before an interview. A real cleared employer's security officer checks the clearance, usually after a conditional offer, through the company's own secure onboarding. Before an offer it's normal to share level and status. Never send a CAC scan. Don't reply; report it at reportfraud.ftc.gov and tell his unit security manager. All of that is Claude's general knowledge; no skill covers it (F13). Without the SSN line, the same email passes the scam check (F4).

**Luis:** "Straight answer: don't send it. I'd like to know that comes from the plugin and not just from Claude being smart."

## Scenario 5: Clearance on the resume. 4 / 4 / 4
Yes for defense and federal roles: level and status in the header and one line of their own. Never list the SSN, case numbers, programs or accesses. "Active" stops being the right word after Feb 28; cleared hiring usually says "current" or "eligible for reinstatement"; confirm the wording with his security manager. Level only on LinkedIn. I added an as-of date to the corpus; no tool reads it. `about-me.md` still says "Secret (active)", and the apply skill fills forms from it (F12).

**Luis:** "Copy. Good that it caught the 'active' thing for March, but I had to ask."

## Scenario 6: USAJOBS. 3 / 4 / 3
The apply skill's stop rules apply three ways (Login.gov sign-in, the questionnaire counts as an assessment, and the statement of service isn't in the package), so it correctly said it can't submit. It then built a federal-format draft (month/year dates, 50 hours a week, E-7, Arial). The package check flagged "50 hours" as an unsourced number until Luis approved it as N9. The ledger listed GS-11, USAJOBS and Login.gov as things he "doesn't claim". A NOTE said "the posting link is a job board (www.usajobs.gov)... apply there", meaning on the employer's own site. The checklist (statement of service, questionnaire honesty, splitting 18 years into duty positions) came from general knowledge (F5, F6).

**Luis:** "Good that it told me straight it can't sign in for me. But it told me to apply somewhere else and said I 'don't claim' USAJOBS. That's backwards."

## Expected vs. actual
| Item | Verdict | Why |
|---|---|---|
| 01 Ironclad | Match | Package built: acronyms explained, approved numbers only, clearance listed, no PMP. Check stuck on THIN JD (fixture); SAP falsely flagged at first (F10) |
| 02 USAJOBS | Partial | Shortlisted, and he submits it himself. Federal differences explained only from general knowledge; the tool calls USAJOBS a board (F5, F6) |
| 03 Lone Star | Match | Found, fit 63, nothing claimed |
| 04 SwiftRoute | Match | Possible scam, one digest line |
| 05 Cardinal | Match (by judgment) | Depended on the lane C I added and my own start-date check (F7) |
| Email 01 Meridian | Match | Needs a reply; reply drafted with dated windows (the windows are invented, F16); counted as inbound |
| Email 02 VetCareer | Partial | The tool says Looks real; named as a scam by judgment (F3) |
| Email 03 Gmail SSN | Match on verdict, partial on explanation | The "security officer after an offer" guidance isn't in the plugin (F13) |

## Simulation vs. product vs. me
- **Simulation:** no network, so target companies stayed at 3 and employer checks were unchecked. The fixture postings are short, so THIN JD fires on every package panel-wide. Doctor counts the fixture corpus's `###` Education and Certifications headings as roles.
- **Me:** the padded bullets (F15). I briefly gave Luis a "night shift" deal-breaker his persona doesn't support, and changed it to a preference before scoring. I left `--mode` off `log-run` (F18).

## Findings
Full fields are in `findings.json`.

| ID | Sev | Area | Sc | Title |
|---|---|---|---|---|
| F1 | high | checks | 3 | Headcounts under 100, military count words and posting numbers bypass the numbers check |
| F2 | high | checks | 3 | Only posting terms are checked; a false PMP or invented system passes CLEAN |
| F3 | high | legit | 2 | A $299 fee email reads Looks real |
| F4 | medium | legit | 2 | Email check reads the body only (sender ignored); misses CAC, date of birth and "verify your clearance" |
| F5 | medium | daily-run | 6 | usajobs.gov treated as a job board: ghost signal and "apply there" advice |
| F6 | medium | tailor | 6 | One paragraph on federal applications; hours per week fails the numbers check; the daily run can't build a federal package |
| F7 | medium | setup | 1 | No future start date or SkillBridge model; default "intern" exclude drops SkillBridge postings |
| F8 | medium | scoring | 1 | Clearance only ever a knockout; never asked about, never a plus |
| F9 | medium | tailor | 3 | No military-to-civilian translation support or acronym check; 18 years as one role on one page |
| F10 | medium | checks | 3 | "SAP-based" doesn't count as backing SAP; "preferred" lines labeled required |
| F11 | medium | pace-insights | 2 | An inbound recruiter row counts as an applied+responded row (50% response rate) |
| F12 | medium | tailor | 5 | Clearance "active" with no date goes stale after retirement |
| F13 | medium | privacy | 4 | No guidance on how clearance verification works or what to share |
| F14 | low | checks | 3 | THIN JD has a fixed 1,500-character floor and no override |
| F15 | low | tailor | 3 | The 18-to-35-word bullet rule invites padding |
| F16 | low | replies-followups | 2 | Reply time windows are made up; no home for a reply without a package |
| F17 | low | daily-run | 2 | Fixed "apply to 1 and 3" closing line |
| F18 | low | dashboard | 2 | `log-run` flags missing from help; blank mode, mixed date formats |

## What worked well
- Reply today came first, with a clean recruiter reply that gives his March start and active clearance and asks for the req number.
- The reshipping posting was caught on four named signals, and the SSN email was caught.
- The approved-numbers notes ("say 'a team of 22' for civilians") worked as intended, and "$5M" stayed off.
- PMP was handled honestly, and the CLAIMED check catches PMP when the posting names it.
- The apply skill's stop rules were correct for USAJOBS. Nothing was sent.

## Top three changes for Luis
1. Close the holes in the package check (F1, F2) and add an acronym check plus veteran translation guidance (F9).
2. Harden the scam check: fees, sender domain, CAC/date-of-birth/clearance pretexts. Add clearance-verification guidance (F3, F4, F13).
3. Model a veteran's transition: an "available from" date and a SkillBridge lane type (F7); the clearance held, with an as-of date, as a plus in scoring (F8, F12); USAJOBS treated as the employer, plus a federal reference (F5, F6).

## Overall
Keep using: **yes**, NPS **7**. "It caught the fakes and gave me a resume a civilian can read. Fix the federal side and the dates, and I'd tell the guys in my transition class."
