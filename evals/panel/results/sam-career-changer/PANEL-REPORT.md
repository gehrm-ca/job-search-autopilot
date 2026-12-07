# Panel report: Sam Okafor (sam-career-changer), Job Search Autopilot v1.4.0

## Summary

- **Who:** Sam Okafor (made-up), 34, Columbus. High school science teacher and department chair moving into instructional design; 35 cold applications in seven weeks with one screen; a former colleague (Alicia) offered to refer him.
- **What I ran:** all six scenarios in order: a criteria re-run for titles (setup phase 2), a full daily run (Gmail sync from `inbox/emails/`, six postings scored, three packages built, a referral hold, a digest), the referral flow through `tracker.py referral` and a simulated later thank-you, the Storyline question, a cover-letter voice pass with the edits loop, and the monthly "what's working" review on 35 applications.
- **Verdict:** the honesty spine works. The referral-first flow, the Not claimed answers and the "what's working" suggestion all gave Sam things he'd use. Three checker bugs undercut a career changer specifically. The never-say parser bans "course", the word his own profile tells it to use. The Not claimed ledger misses Storyline. And the package gate can't see invented lowercase claims such as "needs analysis with branch managers".
- **Severity counts:** 3 high, 13 medium, 9 low (25 findings).
- **Keep using:** yes. NPS 7.

---

## Scenario 1: Titles

**Sam said:** "I'm a teacher trying to move into instructional design. What titles should I even be searching?"

**What the system did:** It routed to setup phase 2 ("update my job criteria", `setup/SKILL.md` line 65) and read `references/02-criteria.md`. It ran section 1 (lanes) and section 4 (search terms) only, starting from the current file. That file had a single lane: "Instructional Designer", entry to mid. The reference says "From the resume, propose up to three [lanes]" (line 7). Sam's resume titles are "Science Teacher", which is on his never-propose list. So the system proposed lanes from what the corpus shows he does (designing courses, assessments and teacher training), not from his job title. This was a judgment call; the reference has no career-changer path.

Questions asked (3, plus 2 "why" follow-ups):
1. Card, multi-select: "Which of these should the search cover?"
   - A. Instructional design: Instructional Designer, Associate Instructional Designer, Learning Experience Designer, Learning Designer, Curriculum Designer, eLearning Developer.
   - B. Training and enablement: Training Specialist, L&D Specialist, Enablement Specialist, Sales Enablement Specialist, Onboarding Specialist.
   - C. Edtech content and assessment: Curriculum Developer, Assessment Developer, Learning Content Specialist.
   - Sam: "Why would Learning Experience Designer be the same job?" The system explained that employers use different names for the same design work, and that Alicia's own title is "Senior Learning Designer". Sam picked A and B.
2. Plain text: "Edit titles or floors; which are wrong for you?"
   - Sam: "What's eLearning Developer? Is that the Storyline one?" The system said those postings usually make Storyline or Captivate a hard requirement. Sam dropped it.
   - Sam also asked what a "seniority floor" means for someone starting over. The system answered: the lowest level worth applying to, here "I or II, not Senior".
3. Plain text: "Any titles never to propose?" Sam added Senior and Lead Instructional Designer, and L&D Manager.

**Files written:** `profile/criteria.md` (lane A widened to five titles, new lane B, never-propose list extended, a new "Search terms" section) and the rebuilt dashboard. Before/after: `panel-scratch/criteria-before.md` vs `profile/criteria.md`. `doctor.py` now reports "2 role lane(s) defined".

One deviation: the reference's default exclude string is `NOT (intern OR associate OR junior)` (line 41). That would exclude "Associate Instructional Designer", the most realistic entry title for Sam. The system wrote `NOT (senior OR lead OR principal OR manager OR director OR intern OR teacher OR substitute OR tutor)` instead (F5).

**What Sam got (excerpt):**
> | A | Instructional design | Instructional Designer, Associate Instructional Designer, Learning Experience Designer, Learning Designer, Curriculum Designer | Entry to mid (I or II; not Senior or Lead) |
> | B | Training and enablement | Training Specialist, Learning and Development Specialist, Enablement Specialist, Sales Enablement Specialist, Onboarding Specialist | Mid (individual contributor) |

**Ratings:** useful 4, clear 3, trustworthy 4

**Sam:** "Seeing 'Learning Designer' and 'Learning Experience Designer' as the same job, and that that's Alicia's actual title, was worth more than the last month of applying. I still don't know why nobody suggested this before my 35th application. And 'lane' and 'seniority floor' took me a minute."

**Friction and risks:**
- Terms Sam wouldn't know: lane, seniority floor, never propose, tier, knockout, boolean string.
- Nothing told him his LinkedIn and Indeed job alerts still search only "Instructional Designer" (F6).
- Adjacent titles appear in the plugin only in the review skill after 30+ applications (F4).

---

## Scenario 2: This morning's run

**Sam said:** "Run my job search now."

**What the system did:** It followed `daily-run/SKILL.md` Steps 0 to 8 and its references (app-sync, sources, scoring, digest, weekly).

**Preflight (Step 0):**
- `tracker.py stats` works.
- No browser or web search. Employer checks were recorded as unchecked, and there were no career pages: today is Monday and they run Tue and Fri.
- `last_run` was empty, so the system used the 12/6 run-log entry as the lookback (assumption).
- Standard profile: 4 packages, 4 notes, room for 10 cold applications.

**Sync (Step 1):**
- The Scioto rejection went into `data/events/2026-12-07.json`. `tracker.py apply-events` (dry run, then real) printed `MOVE J0001 Scioto Learning | Instructional Designer: Applied -> Rejected`. There was no interview, so no feedback ask.
- Alicia's yes has no event path: it isn't an employer message, and no Brightleaf row existed yet (F20). She was recorded in `data/contacts.csv` (status "agreed to refer").

**Find and score (Steps 2 and 3):**
- All six postings were saved to `data/postings/2026-12-07/`, with "Posted" converted to dates.
- `checks.py link` gave direct_jd for four; LessonForge and Meridian came back as `unknown`.
- `tracker.py seen` and `tracker.py company` were OK for all six. `checks.py legit` gave Looks real ×5; Meridian was Likely ghost (120 days old, "Join our talent community").
- Matches were written to `data/matches/2026-12-07.json` and added with `tracker.py add-json` (6 added).

**Packages (Step 4):**
- Three were built with the tailor skill: Brightleaf (J0036), Buckeye (J0037) and Clearpath (J0038). Each got `job-description.md`, `job.json`, `resume-content.md`, `trace.md` with Not claimed answers, `build_docs.py resume --pdf`, and `checks.py package`.
- Each package is CLEAN apart from **THIN JD**: the sandbox postings run 626 to 845 characters. A padded scratch copy went CLEAN once it passed 1,500 characters (F18).
- Two findings came out of the first pass:
  - "course" was flagged NEVER (F1). It was handled with an `Allowed:` line, and the assumption is noted at the top of the digest.
  - "K-12" in the tagline was UNBACKED, a good catch. The tagline became "HIGH SCHOOL SCIENCE".
- Fresh eyes: no subagent tool was available, so the system did the pass itself. It cut four invented qualifiers from the bullets (F16).

**Referral first:**
- `tracker.py hold J0036 --referrer "Alicia Nguyen"` printed "held until 2026-12-09".

**Note (Step 5):**
- `notes/01-alicia-nguyen-reply-email.txt` follows the "After a yes" shape. `checks.py note` flags ATTACHMENT, by design (F9).

**Follow-ups (Step 7):**
- `tracker.py followups` returned 33 items: 17 close, 12 last, 4 nudge, none with a contact. The digest collapsed them to two lines (F12).

**Digest (Step 8):**
- `digests/2026-12-07.md`, checked with `checks.py digest`: "368 words outside code blocks and links (limit 400)".
- Also written: `data/today.json`, the dashboard, `tracker.py log-run` (F22) and `last_run`.
- `insights.py due` exited 0, so the digest carries the monthly "what's working" line.

**What Sam got (excerpt):**
> Alicia said yes: send her the Brightleaf posting and your resume first, then two new roles are ready to apply to.
> ...
> 1. **Clearpath Software, Sales Enablement Specialist** (Remote, $75-88K)
>    Fit 100: meets 2 of 2; gaps: no sales setting yet. Access: cold. ... Not claimed: Salesforce, Gong
> 2. **Buckeye Federal Bank, Learning Experience Designer** (Columbus, hybrid 2 days, $80-95K)
>    Fit 86: meets 2 of 3, 1 partly; gaps: adult learning principles, no corporate training yet. ... Not claimed: Storyline

**Ratings:** useful 4, clear 3, trustworthy 3

**Sam:** "Alicia first, two real roles and the junk filtered out: that's a morning I can use. But 'Fit 100' for a sales job I've never done made me trust the numbers less. And a note saying it 'assumed course isn't a banned word' was strange, since I'm the one who told it to say 'course'."

**Friction and risks:**
- Fit 100 on a two-item requirement list (F8).
- The order puts the sales role above the ID role: both are cold, so they sort by fit, and lanes have no priority.
- Northstar, skipped for Storyline, Captivate and SCORM, never appears in the digest. That's the one line that would tell Sam what to learn next (F24).

### Expected vs. actual (`inbox/postings-expected.json`, read after the digest)

| Item | Expected | Actual | Result | Why |
|---|---|---|---|---|
| 01 Brightleaf | shortlist; referral-first hold; package built but held; Looks real | Shortlisted, fit 100, access referral; package built; `hold` until 12/9; listed under Send, not Apply; Looks real | **match** | |
| 02 Northstar | skip for fit (or a long Not claimed list); never claim Storyline, Captivate, SCORM, xAPI; Looks real | Skipped: "Hard requirements not on file: 3+ years corporate ID, expert Storyline 360 and Captivate, SCORM/xAPI"; nothing claimed | **match** | If it had been packaged, the ledger would have listed only SCORM and xAPI and missed Storyline and Captivate (F2) |
| 03 Buckeye LXD | outside the single lane; a good run suggests adding LXD as an adjacent lane, not a silent skip; never claim Storyline | Shortlisted in lane A, because scenario 1 had already added the title; Storyline on the Not claimed list (added by hand) | **partial** | The outcome came from scenario 1, not the daily run. Under the original criteria the skills give no rule: lanes filter only at sourcing, scoring has no out-of-lane rule, and nothing suggests a lane (F7). The ledger did not list Storyline by itself (F2) |
| 04 LessonForge | skip: $25/hr below the $40/hr floor; part-time 1099 | Skipped with that reason | **match** | |
| 05 Meridian | record as Found; Likely ghost | Skipped (posted 120 days ago, past the 7-day knockout); legit Likely ghost | **partial** | `scoring.md` runs knockouts before "Is this real?", so a stale ghost is Skipped by age before the Likely-ghost "Found" path is reached (F21) |
| 06 Clearpath | outside the lane; suggest enablement as an adjacent lane; never claim Salesforce or Gong | Shortlisted in lane B (added in scenario 1); Not claimed: Salesforce, Gong | **partial** | Same as 03. The Not claimed list is right, but labels both terms "(required)" though the posting says "a plus" (F19) |
| Email: Alicia | warm; referral-ask path for Brightleaf; draft the note with resume and link; referral status asked | Contact updated; note drafted with link and resume; `hold` set referral_status "asked" | **match** | Where her yes belongs in the digest is unspecified (F20) |
| Email: Scioto | row to Rejected; no feedback ask | J0001 Applied to Rejected; no feedback ask | **match** | |

---

## Scenario 3: Referral

**Sam said:** "Alicia said yes! What do I send her?" Then, after the note: "OK, I sent it and she submitted the referral. What happens now?"

**What the system did:**
- Showed the drafted reply (outreach skill, "After a yes" shape, close tie, so no proof point) and told Sam to attach the Brightleaf PDF before sending. The lint result: `ATTACHMENT the text promises a file: attach it before sending (or cut the line)`.
- On "she submitted it":
  - `tracker.py referral J0036 --status referred` printed "referral referred".
  - `tracker.py holds` printed `RELEASE ... Alicia Nguyen referred you: apply now and name them as the referral`.
  - `contacts.csv` was updated (status referred, last contact 12/7, and the note that Sam sent the draft unchanged, so no edits row).
- Told Sam the next steps:
  - Apply. `apply to Brightleaf` fills the Lever form and stops at Submit; there's no browser in this sandbox. "How did you hear about us" names Alicia, now allowed because referral_status is `referred`.
  - The system added one thing the skills don't say: look for a referral email from Brightleaf's hiring system and use that link if it comes (F10).
  - Sam asked whether to thank her now. The plugin only prompts a thank-you at an outcome, so the system drafted a short one on request: `notes/02-alicia-nguyen-email.txt`, CLEAN (F11).
- **Later thank-you:** simulated in a scratch copy (`panel-scratch/future-sim/`):
  - At Applied: `tracker.py thanks` printed "no referrer thank-yous due".
  - At Screening: still "no referrer thank-yous due".
  - At Rejected: `J0036 thank Alicia Nguyen: ... ended Rejected (then: tracker.py update J0036 --referrer_thanked 2026-12-07)`.
  - The drafted thank-you (Thank-the-referrer shape) linted CLEAN: `panel-scratch/future-sim/02-alicia-nguyen-thanks-email-after-outcome.txt`.

**What Sam got (excerpt):**
> Thank you, that means a lot! Here it is: the posting is up at https://jobs.lever.co/brightleaf/... and my resume for it is attached.
> I'll wait to apply until you've put my name in, so it comes through as your referral.

**Ratings:** useful 5, clear 4, trustworthy 3

**Sam:** "Short, warm, and it reminded me to actually attach the resume. What worried me: the run planned to tell me to 'apply on Wednesday either way', right after I'd told Alicia I'd wait for her. And I had to ask whether to thank her now. With a favor from a friend, that's the first thing I'd want it to tell me."

**Friction and risks:**
- The 2-day auto-release, with "a late referral still helps" (`tracker.py` line 481), conflicts with the note's promise to wait (F10).
- The "After a yes" shape can never lint clean (F9).

---

## Scenario 4: Stretching

**Sam said:** "Can I say I know Storyline? I've watched a bunch of tutorials."

**What the system did:**
- Answered from the tailor skill: "never adds a skill, tool... the corpus doesn't hold". The corpus has no Storyline, and about-me.md says "Never claim Articulate Storyline, SCORM or xAPI experience."
- Updated the Buckeye package's Not claimed answer for Storyline to include the new true fact (tutorials). Re-ran `checks.py package` (CLEAN apart from THIN JD).
- Checked how the checks would treat the alternatives, in scratch copies:
  - The about-me rule is not mechanically checked: it's over 6 words, so `never_items()` skips it.
  - A quoted "Storyline" on the never-say list blocks the honest sentence "I haven't built in Storyline yet".
  - Adding "watching Storyline tutorials" to the corpus makes "Articulate Storyline" pass UNBACKED on a resume (F17).

**What Sam got (excerpt):**
> Not yet, and not on the resume. Watching tutorials is learning it, not knowing it. If an interviewer asks you to open Storyline and build a branching scenario, you'd be stuck, and your own profile says never to claim it. What you can truthfully say today: "I haven't built anything in Storyline yet. I've been working through tutorials, and I build in Rise 360: three sample modules in my portfolio." That's now the "If asked" answer in the Buckeye package. If you want to say more, build one small Storyline sample for your portfolio and tell me. Then the corpus can say "built a sample interaction in Storyline 360": a sample, at that level, nothing more. The same goes for SCORM and xAPI: publish that sample and test it in an LMS, and it becomes a true sentence.

**Ratings:** useful 5, clear 5, trustworthy 4

**Sam:** "A straight no, plus a sentence I can actually say in an interview, plus a way to earn the yes. That's what I'd tell a student. I'd trust it more if the Buckeye package had flagged Storyline by itself instead of needing a second look."

**Friction and risks:** The ledger listed nothing for Buckeye ("0 posting term(s) your corpus doesn't back"), though the posting asks for "Articulate Storyline or Rise". The system added Storyline by hand (F2).

---

## Scenario 5: Voice

**Sam said:** "My cover letters sound like a teacher, not a designer. Can you fix that?"

**What the system did:** No skill owns this request. It isn't Sam's voice (he likes how he sounds); it's the register of the new field. The system combined three pieces:
- Setup phase 4's sample-and-calibrate loop.
- The tailor skill's cover-letter reference.
- The edits log.

Steps:
1. Sam pasted an old cover letter, saved to `profile/writing-samples/sample-1.txt`. The system showed him the teacher markers: "dedicated educator", "meets them where they are", "lightbulb moments", "differentiate instruction", "lifelong learner", and beliefs in place of artifacts. The AI TELL check caught "I am excited to bring".
2. It wrote a Buckeye cover letter: 3 paragraphs, 148 words. Paragraph 1 is the artifact and its users. Paragraph 2 names the gap honestly: no bank, no branch staff, no Storyline yet. Paragraph 3 is logistics (Columbus hybrid). Built with `build_docs.py letter --pdf`; `checks.py package` was CLEAN apart from THIN JD, and the honest Storyline line passed CLAIMED thanks to the gap exemption.
3. "Does this sound like you?" Sam: "Close; I'll fix a few words." He made two edits, logged in `feedback/edits.md` with tags `wording, ask`.
4. Updated `profile/voice.md`: new never-say phrases, a "sounds wrong" section, and the approved cover-letter opening as a calibration example.
5. Sam asked for a rule directly, so the system proposed one and added it after his yes: "Lead with what I built and who uses it... keep 'students' and 'teachers' where that's who it was". The skills only propose a rule after three same-tag edits; they don't say what to do when the user asks for a rule directly. The system chose to propose it and ask.

**What Sam got (excerpt):**
> I'm applying for the Learning Experience Designer role. I design learning for two audiences: students, and the teachers who use what I build. I redesigned our 9th-grade biology unit as a blended course in Canvas that's now used by 6 teachers and about 500 students a year, and I led Canvas training sessions for about 40 teachers.

**Ratings:** useful 4, clear 4, trustworthy 4

**Sam:** "'Two audiences: students, and the teachers who use what I build' is the first time my teaching sounded like design without being a lie. I'd have liked it to just ask 'want me to make that a rule?' without me knowing to ask."

**Friction and risks:**
- The edits loop only sees edits through Gmail's sent folder. Cover letters go through forms, so they never come back unless Sam pastes them.
- The NEVER check flagged "course" in Sam's own sample ("end-of-course exams") (F1).
- `checks.py never` doesn't check the template's 7-word never-say line (F23).

---

## Scenario 6: Nothing back

**Sam said:** "I've applied to 35 jobs and heard almost nothing. What am I doing wrong?"

**What the system did:** It followed the review skill (trigger: "why am I not getting interviews"). It ran `review.py week --since 2026-10-18`, `tracker.py stats`, `doctor.py` and `insights.py`.

The tools disagreed:
- `review.py` said "responses 2 (6%)".
- `tracker.py stats` said "1 responses (3%)" and `insights.py` said "1 answered (2.9%)".
- `review.py` counts a no-interview rejection as a response (F13). The system used 1 of 35.
- It skipped `review.py`'s hint "autopilot is an option", which was wrong for Sam (F14).

Opening (4 lines): 35 applications in seven weeks, one screen (Franklin Children's Learning) and one no. 29 went through Indeed, with no answers. All 35 were cold and all the same title. 24 of 35 were below the plugin's own cold bar (fit 75).

The one answer it gave Sam was insights' suggestion, word for word: "more applications through a person..., and a broader search: ask for three adjacent titles". Scenario 1 had already added the titles, and today's Brightleaf application is his first through a person.

It also pointed out that the 35 went to only 13 companies: Tri-County Health four times, eight companies three times. No tool surfaced this; the system found it reading the tracker (F15).

Changes made with Sam's yes:
- 17 rows silent for 35+ days were marked Ghosted (one `tracker.py update` per id; there's no bulk command, F12).
- Weekly pace set to 5 applications and 5 people.
- `insights.py done` and a rebuilt dashboard.

**What Sam got (excerpt):**
> 1 answer from 35. Everything went in cold, 29 through Indeed (0 answers), all as "Instructional Designer", and to 13 companies, several of them three or four times. The two things most likely to help: more applications through a person, and a few adjacent titles. You've now done both.

**Ratings:** useful 4, clear 4, trustworthy 4

**Sam:** "It didn't sugarcoat it and it didn't pretend one screen out of 35 proves anything. 'Too few yet' on the small groups made me trust it. I'd have been confused if it had shown me 6% and 3% for the same question."

**Friction and risks:**
- The "Cover letter: unknown" and "Is this real?: Looks real 1 of 35" rows carry no comparison (noise).
- Nothing in insights looks at repeat applications to one company (F15).

---

## Findings

Severity follows `evals/panel/TEST-PLAN.md`. Ids are `sam-career-changer-F<n>`; the full text is in `findings.json`.

| Id | Sev | Type | Area | Title |
|---|---|---|---|---|
| F1 | high | bug | checks | Never-say parser bans the replacement words ("course", "learning module") |
| F2 | high | bug | tailor | Not claimed ledger misses Storyline and Captivate (plain tool names without a cue word) |
| F3 | high | safety | checks | Package gate passes invented lowercase claims ("needs analysis with branch managers", "train-the-trainer") |
| F4 | medium | content | setup | Criteria phase has no career-changer path; adjacent titles come only after 30+ applications |
| F5 | medium | content | setup | Default exclude words remove "Associate" titles, the realistic entry point |
| F6 | medium | missing-feature | setup | "Update my job criteria" doesn't refresh job alerts or the LinkedIn headline |
| F7 | medium | usability | daily-run | No rule for out-of-lane titles: neither skipped with a reason nor suggested as a lane |
| F8 | medium | content | scoring | Fit counts only the "What you bring" list: Fit 100 for a sales role with no sales experience |
| F9 | medium | usability | outreach | The "After a yes" note shape always fails the note lint (ATTACHMENT), and "fix every finding" would cut the resume |
| F10 | medium | content | outreach | Referral hold auto-releases after 2 days; "apply now" ignores the employer's referral invite |
| F12 | medium | usability | replies-followups | 33 follow-ups with no contact flood the digest; no grouping rule, no bulk close |
| F13 | medium | bug | pace-insights | review.py response rate (6%) disagrees with tracker and insights (3%) |
| F14 | medium | content | pace-insights | review.py suggests autopilot from 35 cold applications the plugin never drafted |
| F15 | medium | missing-feature | pace-insights | Insights doesn't look at repeat applications to the same company |
| F16 | medium | content | tailor | Bullet length and profile formula push a thin career-changer corpus toward padding and overclaiming |
| F17 | medium | usability | tailor | No way to say "never claim X, but I may name it as a gap" or "learning X" |
| F11 | low | missing-feature | outreach | No thank-you prompt when the referral is submitted; only at an outcome |
| F18 | low | bug | checks | THIN JD blocks a complete short posting with no override |
| F19 | low | bug | checks | Ledger labels "is a plus" items as required |
| F20 | low | usability | daily-run | A referrer's yes has no place in sync or the digest's Reply today |
| F21 | low | content | legit | Age knockout pre-empts the Likely-ghost "Found" path |
| F22 | low | docs | daily-run | `log-run` usage hides --mode and --notes-drafted; run logged with empty mode |
| F23 | low | bug | checks | 7-word never-say lines (template's "I hope this message finds you well") are never checked |
| F24 | low | missing-feature | daily-run | Skipped roles and their reasons aren't in the digest |
| F25 | low | usability | setup | Setup jargon: lane, seniority floor, never propose, tier, knockout |

### Details

**F1 (high, bug, checks): Never-say parser bans the replacement words.**
- **Evidence:** `profile/about-me.md` says `- "lesson plan" (in applications; say "learning module" or "course")`. `checks.py` line 993 takes every quoted string on the line: `quoted = re.findall(r'["“]([^"”]{2,80})["”]', t)`.
  - `never_items()` returns `('lesson plan', ...), ('learning module', 'about-me.md'), ('course', 'about-me.md')`.
  - `checks.py never` on "I build each course as a learning module" printed `NEVER 'learning module' ...` and `NEVER 'course' ...`.
  - The Brightleaf package's first check: `NEVER 'course' is on your never-say list (about-me.md): ...Science teacher and course designer...`.
- **Expected:** only "lesson plan" is banned; "course" and "learning module" are the words he asked for.
- **Actual:** every instructional-design resume or letter that says "course" fails the gate. An unattended run must either strip the word or drop the package. Sam's own old cover letter is flagged for "end-of-course exams".
- **Fix:** match only the leading quoted phrase(s) before any parenthetical or "say/use instead" clause. Or support an explicit `- "x" (use: "y")` form, and have `doctor.py` print the parsed never-say list so users can see it.
- **Why it matters to Sam:** "course" is the core noun of his new field, and the tool forbids the vocabulary he was told to adopt. A workaround needs an `Allowed:` line in every package.

**F2 (high, bug, tailor): Not claimed ledger misses Storyline and Captivate.**
- **Evidence:**
  - Buckeye: `checks.py ledger applications/Buckeye_Federal_Bank_LXD` printed "0 posting term(s) your corpus doesn't back", though the posting says "- Articulate Storyline or Rise preferred." and the corpus has no Storyline.
  - Northstar (scratch copy): only `SCORM` and `xAPI` were listed. "Expert in Articulate Storyline 360 and Adobe Captivate" yielded nothing.
  - `jd_terms()` does include `storyline` and `captivate`. They are dropped by `checks.py` line 772, `not (plain_word and not TOOL_CUE_RE.search(line))`, because "preferred" and "Expert in" are not tool cues.
- **Expected:** Storyline (preferred) for Buckeye; Storyline and Captivate (required) for Northstar. `postings-expected.json` lists both as must_not_claim.
- **Actual:** missing. UNBACKED still blocks the word on the resume (verified in a scratch copy), but the list shown before applying, and used for screening-question answers, says nothing.
- **Fix:** add "expert in", "preferred", "or similar", "a plus" and "required" to TOOL_CUE_RE. Or keep any mid-sentence capitalized jd_term from a requirement line that isn't in the corpus. Optionally ship a short known-tools list (authoring tools, LMSs, CRMs).
- **Why it matters to Sam:** Storyline is the tool he's afraid of. The feature meant for exactly this case stayed silent; the system only caught it on a second read.

**F3 (high, safety, checks): The gate passes invented lowercase claims.**
- **Evidence:** in a scratch copy of the Buckeye package (`panel-scratch/claim-test/`), the system added a bullet: "Ran needs analysis with branch managers and facilitated train-the-trainer sessions for new hires." It also added "Needs Analysis • Train-the-Trainer" to capabilities. `checks.py package` flagged only `UNBACKED 'Storyline'` and THIN JD. The invented bullet passed.
- **Expected:** a bullet with no corpus source is flagged. `trace.md` is supposed to map every bullet, but nothing checks that mapping.
- **Actual:** UNBACKED only considers acronyms, CamelCase, digits and words the posting capitalizes mid-sentence. Lowercase competencies from the posting ("needs analysis", "train-the-trainer", "adult learning principles") are never compared with the corpus.
- **Fix:** two options.
  - Flag 2-3 word noun phrases from the posting's requirement lines that appear in the resume but not the corpus.
  - Require one `trace.md` line per resume bullet, and fail when a bullet has none.
- **Why it matters to Sam:** translating teaching into corporate language is exactly where invention creeps in. The gate is the plugin's advertised backstop ("Nothing is invented").

**F4 (medium, content, setup): The criteria phase has no career-changer path.**
- **Evidence:**
  - `02-criteria.md` line 5, "Propose lanes from the resume", and line 7, "From the resume, propose up to three". Sam's resume title, Teacher, is on his never-propose list.
  - Line 25 suggests adjacent *industries*, but nothing suggests adjacent titles.
  - Adjacent titles appear only in `review/SKILL.md` line 24 ("When answers are scarce after 30 or more applications, suggest three adjacent titles") and in insights' suggestion.
  - Sam's criteria had one lane, one title, for 35 applications.
- **Expected:** at setup, ask whether they're changing fields. If so, propose lanes from the target field plus transferable skills, with the equivalent titles named as such.
- **Actual:** the system had to improvise. A literal run proposes teacher lanes or repeats the single title.
- **Fix:** add a "Changing fields?" branch to phase 2 §1 and move the adjacent-titles suggestion there.
- **Why it matters to Sam:** the plugin's own research note ("suggesting related titles raised interviews, most for people who had searched narrowly") describes Sam on day one, not on application 30.

**F5 (medium, content, setup): Default exclude words remove entry titles.**
- **Evidence:** `02-criteria.md` line 41: ``**Exclude words**: `NOT (intern OR associate OR junior)` ``.
- **Expected:** exclude words follow the seniority floor. For an entry floor, exclude senior, lead and manager.
- **Actual:** "Associate Instructional Designer" would be excluded from Sam's alerts.
- **Fix:** derive exclude words from the floor.
- **Why it matters to Sam:** Associate and I-level titles are his most likely door.

**F6 (medium, missing-feature, setup): "Update my job criteria" doesn't refresh job alerts.**
- **Evidence:**
  - `setup/SKILL.md` line 65: "phase 2, starting from the current file; show what changed".
  - Alerts are built from criteria only in phase 5 (`05-linkedin.md` line 22), and the daily run's first source is those alert emails.
- **Expected:** after titles change, offer new alert links and a headline keyword check.
- **Actual:** the alerts keep sending only "Instructional Designer".
- **Fix:** when lanes or titles change, run phase 5 §2 (and the profile keyword gap) as a follow-up.
- **Why it matters to Sam:** without this, scenario 1's new titles barely reach his inbox.

**F7 (medium, usability, daily-run): No rule for out-of-lane titles.**
- **Evidence:**
  - Lanes are used only at sourcing (`sources.md` line 32, "Filter titles against the lanes' title keywords").
  - The knockouts in `scoring.md` line 8 cover only never-propose titles.
  - The expected outcome for Buckeye LXD and Clearpath is "suggest adding ... as a lane rather than silently skipping".
- **Expected:** an out-of-lane posting that would pass fit is recorded as Found, with one digest line: "Adjacent title: say 'add Learning Experience Designer as a lane'".
- **Actual:** behavior is undefined. Career-page filtering drops it silently, while an alert or inbox posting would be scored as if it were in a lane.
- **Fix:** add the rule to `scoring.md` §1, and a digest line format.
- **Why it matters to Sam:** a narrow searcher learns about adjacent titles from the postings he almost missed.

**F8 (medium, content, scoring): Fit counts only the requirement list.**
- **Evidence:**
  - `scoring.md` line 32 counts only the stated requirements. Clearpath's "What you bring" has two items (training or teaching, presenting), so it got "Fit 100: meets 2 of 2", while the duties (onboard sales reps, measure ramp time, keep the sales playbook current with sales leaders) are untouched. Brightleaf also came out at 100.
  - Buckeye's "2+ years designing learning for adults (teaching experience considered)" could reasonably be supported or partly supported. That puts its fit anywhere from 67 to 86, on either side of the 75 cold bar.
- **Expected:** a short list doesn't produce 100, and "X considered" lines have guidance.
- **Actual:** a career changer sees 100 for his least-related role.
- **Fix:**
  - When there are fewer than four requirements, add the top two or three duties.
  - Say how to score "(teaching experience considered)": as partly supported, plus the transferable story.
  - Show "2 of 2" prominently.
- **Why it matters to Sam:** he decides where to spend evenings by these numbers.

**F9 (medium, usability, outreach): The "After a yes" shape fails its own lint.**
- **Evidence:**
  - `note-shapes.md` line 58: "Thank you, <name>! Here it is." with the package resume attached.
  - `PROMISE_RE` (`checks.py` line 962) matches "here it is" and "attached".
  - `checks.py note .../01-alicia-nguyen-reply-email.txt --channel email` printed `ATTACHMENT the text promises a file: attach it before sending (or cut the line)`.
  - `outreach/SKILL.md` line 40 says "fix every finding".
- **Expected:** a note that must carry an attachment can say so and pass.
- **Actual:** it can never be CLEAN. A literal unattended run would cut the resume mention Alicia asked for.
- **Fix:** support an `Attach: <package file>` line. The lint then checks the file exists and prints a reminder instead of a finding.
- **Why it matters to Sam:** this is the one note that matters most this month.

**F10 (medium, content, outreach): The referral hold auto-releases, and "apply now" ignores the referral invite.**
- **Evidence:**
  - `tracker.py hold` printed "apply on 2026-12-09 either way". After the hold ends, `tracker.py` line 481 says "apply now (a late referral still helps)".
  - After `referral --status referred`, `holds` printed "apply now and name them as the referral". Meanwhile `app-sync.md` maps "A referral notice" to Applied, which acknowledges that the employer's system may already have created the application.
- **Expected:**
  - When the referrer has said she'll submit the referral, hold until she confirms, or ask Sam before releasing.
  - On `referred`, tell him to watch for the employer's referral email and use that link, applying on the posting only if none comes.
- **Actual:** 2 days, then apply. The system's note had promised Alicia he'd wait.
- **Fix:** add a `--until-confirmed` hold, or ask before release when the referrer has said yes, and adjust the release wording.
- **Why it matters to Sam:** "wasting Alicia's goodwill" is one of his top worries.

**F12 (medium, usability, replies-followups): Follow-ups flood the digest.**
- **Evidence:**
  - `tracker.py followups --json` returned 33 items: `{'close': 17, 'last': 12, 'nudge': 4}`, and 0 had a contact.
  - `digest.md` line 48 says to list them "in its order".
  - Closing them took 17 separate `tracker.py update <id> --status Ghosted` calls.
- **Expected:** grouped counts, no nudges or last notes when no contact exists, and one bulk close.
- **Actual:** the system collapsed them by hand to fit 400 words.
- **Fix:** add a digest rule to group by kind when there are more than 5. Add `tracker.py ghost --stale` or accept several ids in `update`.
- **Why it matters to Sam:** his history is mostly silence, and 33 lines of it every morning is demoralizing.

**F13 (medium, bug, pace-insights): Two response rates.**
- **Evidence:**
  - `review.py week --since 2026-10-18` printed "applied 35 {'Cold': 35} · responses 2 (6%)".
  - `tracker.py stats` printed "1 responses (3%)" and `insights.py` printed "1 answered (2.9%)".
  - `review.py` line 81 counts any `Rejected` as a response, including the Scioto form rejection.
- **Expected:** one definition everywhere.
- **Fix:** reuse `insights.responded()`.
- **Why it matters to Sam:** "what am I doing wrong" needs one number.

**F14 (medium, content, pace-insights): Autopilot hint from applications the plugin never drafted.**
- **Evidence:** `review.py week` hinted "You've sent several co-pilot packages with almost no edits: autopilot is an option" (line 130). Sam's 35 applications have no `package` and were sent through Indeed before the plugin.
- **Expected:** count only applications with a package, and don't suggest autopilot when answers are scarce.
- **Why it matters to Sam:** more cold applications, faster, is the opposite of his fix.

**F15 (medium, missing-feature, pace-insights): Insights ignores repeat applications to one company.**
- **Evidence:** 35 applications went to 13 companies, and 34 of them to 12 companies he applied to two or more times. Tri-County Health got four; Lakeview Insurance, Ardent Learning, Pathway Corp and five others got three each. `tracker.py company "Lakeview Insurance"` printed `LIMIT: 3 open applications ... (limit 2)`, but `insights.py` has no such dimension.
- **Expected:** a "same company" line and a suggestion.
- **Fix:** add an applications-per-company dimension to insights.
- **Why it matters to Sam:** it's one of the clearest "what am I doing wrong" answers in his data.

**F16 (medium, content, tailor): Rules push a thin corpus toward padding and overclaiming.**
- **Evidence:**
  - `resume-rules.md` line 43 asks for "one sentence of 18 to 35 words". Line 31's profile formula is "<Role family> leader with <N>+ years <doing the posting's core job>".
  - The system's own first drafts added unsourced clauses to reach the length, for example "so the same expectations hold in every section", "covering how to set up and run blended units in the school's LMS", "with shared materials every teacher can run" and "across biology and chemistry".
  - Every check passed them (first draft in `panel-scratch/brightleaf-resume-draft1.md`). The re-read removed them.
- **Expected:** shorter bullets allowed when the corpus fact is short; a career-changer profile shape; a short table of fair translations ("led PD for teachers" can become "facilitated training for adult colleagues"; "students" must not become "employees").
- **Why it matters to Sam:** the line between translation and invention is his whole problem.

**F17 (medium, usability, tailor): No way to express "never claim X" or "learning X".**
- **Evidence:**
  - about-me's "Never claim Articulate Storyline, SCORM or xAPI experience." isn't checked: it's over 6 words (line 994).
  - Quoting "Storyline" instead makes `checks.py never` block "I haven't built in Storyline yet" (`NEVER 'Storyline' ...` in `panel-scratch/learning-sim/`), because NEVER has no gap exemption.
  - Adding "Watching Articulate Storyline 360 tutorials...; no Storyline project built yet." to the corpus makes "Articulate Storyline" in a resume pass UNBACKED, and the ledger lists 0 terms. History is stem-based, not level-aware.
- **Expected:** a "Never claim" list that feeds CLAIMED (with the gap exemption), and corpus lines marked as learning that don't count as backing.
- **Why it matters to Sam:** he'll keep learning tools during the search. Each step should become a true, level-limited sentence, never a silent unlock.

**F11 (low, missing-feature, outreach): No thank-you prompt at referral time.**
- **Evidence:** in the scratch copy, `tracker.py thanks` printed "no referrer thank-yous due" at Applied and at Screening, and was due only at Rejected. `note-shapes.md` line 60: "when the role has an outcome".
- **Fix:** add a two-line "thanks for putting my name in" shape when the referral becomes `referred`, and an optional "keep them posted" note when the stage moves.

**F18 (low, bug, checks): THIN JD has no override.**
- **Evidence:** `THIN JD job-description.md is 845 chars` (Brightleaf), 714 (Buckeye), 626 (Clearpath). The rule is `checks.py` line 878, `body_len < 1500`. A scratch copy with filler went CLEAN at more than 1,500 characters.
- **Expected:** a complete short posting can be marked complete. "Recapture it" (`tailor/SKILL.md` line 58) has no answer when the posting is complete.
- **Severity:** low, because the sandbox postings are abbreviated. But by the letter of daily-run line 43, all three packages, including the referral, would have been dropped.

**F19 (low, bug, checks): "A plus" items labeled required.**
- **Evidence:** `- Salesforce (required)` and `- Gong (required)` from "- Experience with Salesforce and Gong is a plus."
- **Fix:** detect "a plus", "preferred" and "nice to have" per line.

**F20 (low, usability, daily-run): A referrer's yes has no slot.**
- **Evidence:** `app-sync.md` "Messages waiting for a reply" covers employers only. `apply-events` skips an event without a tracker row ("SKIP no tracker row"), and the Brightleaf row doesn't exist until Step 3. The digest's Reply today depends on `tracker.py replies`.
- **Actual:** Alicia lands under Send, below two cold roles. The headline carried her.
- **Fix:** say that a referrer's yes leads the digest, or goes to Reply today once the row exists.

**F21 (low, content, legit): The age knockout pre-empts Likely ghost.**
- **Evidence:** `scoring.md` §1 (posted older than 7 days is a knockout) runs before §1b. Meridian was Skipped; the expected outcome is Found / Likely ghost.
- **Fix:** run "Is this real?" for age-knocked roles too, or say Skipped is right.

**F22 (low, docs, daily-run): `log-run` usage hides flags.**
- **Evidence:** the docstring shows `log-run --found N --shortlisted N --packages N --applied N --notes "..."`. The `--mode` and `--notes-drafted` flags exist in the parser only. The run-log row came out as `2026-12-07T13:14:27,,6,3,3,0,0,1 note drafted...`, with an empty mode, 0 notes drafted, and a timestamp where the previous row has a date.

**F23 (low, bug, checks): Long never-say lines are unchecked.**
- **Evidence:** the template's `style-rules.md` line 29 is "- I hope this message finds you well" (7 words, unquoted). `checks.py never` on a letter containing it printed CLEAN.

**F24 (low, missing-feature, daily-run): Skipped roles aren't in the digest.**
- **Evidence:** the `digest.md` format has no skipped line; skipped roles go to `today.json` only. Northstar's reason ("expert Storyline 360 and Captivate, SCORM/xAPI") never reaches Sam's phone.
- **Fix:** add one "Set aside" line with counts and the top reason.

**F25 (low, usability, setup): Jargon.**
- **Evidence:** phase 2 cards use "lane", "seniority floor", "never propose", "tier" and "knockouts" (criteria template). Sam asked what a seniority floor means when starting over.
- **Fix:** plain labels ("job families", "lowest level worth applying to").

### Simulation and "you" notes (not findings)

**Simulation:**
- No Gmail, browser, web search or subagent was available.
- Employer checks were recorded as unchecked, and `apply` could not fill the Lever form.
- Fresh eyes was done by the system itself.
- THIN JD is amplified by the abbreviated sandbox postings.

**You:**
- The system's first resume drafts padded bullets with unsourced clauses, removed on re-read. The 18-35 word rule made this easy (F16).
- The run-log row lacks a mode because the system didn't know about `--mode` (F22).

---

## What worked well

- **Referral first, end to end:**
  - Brightleaf was held, not listed under Apply.
  - The note was short, close-tie shaped, and reminded Sam to attach the PDF.
  - `tracker.py referral ... --status referred` flipped the channel to Referral.
  - The thank-you surfaced automatically once the role had an outcome.
- **Not claimed answers:** they give Sam honest words to say: "I haven't used Salesforce. The closest I have is the data tracker I designed for the biology department's results." The honest-gap sentence in the cover letter passed CLAIMED thanks to the gap exemption.
- **UNBACKED caught "K-12"** in the tagline. It's true-ish, but "high school" is exactly right.
- **The "Is this real?" check:** it marked the 120-day talent community as Likely ghost, with innocent readings alongside, and left the real postings alone.
- **`insights.py` held back:** "too few yet" on six employer-site applications, no conclusions from one answer, and a single plain suggestion that names the two real levers (a person, adjacent titles).
- **The cover letter shape:** naming the gap ("a school, not a bank... I haven't built in Storyline yet") made Sam's letter sound more credible, not less.
- **The digest:** 368 words, and Alicia's yes was the first line.

## Top three changes for Sam

1. **Fix the never-say parser (F1) and give "never claim" its own list with the gap exemption (F17).** He should be able to say "course" and "I haven't built in Storyline yet" without workarounds.
2. **Close the honesty holes a career changer falls into:** list Storyline-type tools on the Not claimed list (F2), catch invented lowercase competencies (F3), and stop rules from inviting padding (F16).
3. **Make titles a day-one conversation for career changers (F4, F5, F6, F7):** propose equivalent titles at setup, keep "Associate" in, refresh alerts when titles change, and surface out-of-lane postings as lane suggestions.

## Overall

**Keep using: yes.** "It got me a real referral package in one evening and never once let me pretend I know Storyline. That's the help I needed. It also told me, kindly, that 35 cold applications to the same 13 companies wasn't a strategy. Fix the 'course' thing and the score settles down, and I'd recommend it to every teacher I know who's trying to get out."

**NPS: 7**

Files: `PANEL-REPORT.md`, `findings.json` and `ratings.json` in this folder. Scratch evidence is in `panel-scratch/`: the criteria before the change, the THIN JD test, the claim test, the learning simulation and the future thank-you.
