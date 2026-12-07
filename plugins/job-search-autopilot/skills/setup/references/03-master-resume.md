# Phase 3: master resume and career corpus (20 minutes now, more later)

Goal: a career corpus that holds every true fact, an approved-numbers list, and a clean master resume. Tailored resumes are always rewritten from the corpus, never pasted from the master.

## Ground rules

- **Never invent.** A missing number stays missing (a range, a proxy such as team size or markets, or a qualitative result instead). "I don't remember" is written down as such so it isn't asked again.
- **Every number gets a confidence tag:** `high` (they can name a document or dashboard), `medium` (they'd defend it in an interview), `estimate` (directionally right; always written with "about" or "~").
- **Conflicts are asked, never picked.** Two versions of a figure across uploads: show both, they choose; the other goes under "Not approved".
- **Story before numbers.** Let them tell it; pull the numbers out afterwards.

## 1. Build the corpus from the uploads (no questions yet)

Read every upload in `resume/uploads/` and the LinkedIn PDF. Fill `resume/career-corpus.md`: one block per role (newest first) with scope, accomplishments, tools, and ❓ wherever a field is empty or a claim has no result. Fill Part B (skills, tools, certifications, education, domains). Fill the Status table: one row per role with its count of ❓ gaps.

Pull every number in the uploads into a candidate list (number, the sentence it came from, which role).

## 2. Confirm the numbers (5 minutes)

Show the candidates in groups of up to four with AskUserQuestion (multi-select, "Which of these are accurate as written?"). For any not selected, ask what's right, or whether to drop it. Write confirmed numbers to `resume/approved-numbers.md` with IDs (N1, N2, ...), the approved phrasing, confidence, source ("2024 resume", "performance review") and notes. Dropped ones go under "Not approved".

## 3. Quick gap interview: the two most recent roles (10 to 15 minutes)

For each of the two newest roles, ask these four, one at a time, skipping any the corpus already answers:

1. "What did the team or product look like when you arrived, and when you left?"
2. "What was broken, and what did you fix?"
3. "Walk me through your proudest stretch there: what was the deadline, who was involved, what did you have to scramble on?"
4. "What did your manager praise you for? Quote it if you can."

After each story, climb the quantification ladder: a hard number? a range you'd defend? a proxy (people, markets, frequency, duration)? or a qualitative result (a promotion, adoption by other teams)? Write answers into the corpus immediately, and new numbers into `approved-numbers.md` once they confirm the phrasing.

Then: "Which one or two of these would you put on a resume sent to anyone?" Mark those **Tier 1** in the corpus.

The remaining roles go in the Status table as "next". Tell them: "Say 'next role' any time for a 15-minute session on the next one; the more the corpus holds, the better every tailored resume gets." For a "next role" session, add probes 5 to 8: "What would have slipped if you hadn't been there?", "What did you build, ship, save, grow, reduce or prevent?", "Who did you coach or promote, and what needed sign-off outside your team?", "What did you start that outlasted you?" Then a 3-minute forgotten-work sweep (reviews, recommendations, thank-you threads, awards).

## 4. Design choices

One AskUserQuestion card:
1. **Look** ("Resume look"): "Navy (Recommended)" / "Slate and teal" / "Classic black" / "Forest green". (A fifth theme, plum, is available on request.)
2. **Length** ("Length"): "Two pages (Recommended for 8+ years)" / "One page".
3. **Font** ("Font"): "Calibri (Recommended)" / "Arial" / "Georgia".
4. **Cover letters** ("Cover letters"): "Only when the form requires one (Recommended)" / "Whenever the form allows one".

Write `resume.theme`, `resume.pages`, `resume.font` and `cover_letter.when` to the config.

Then one plain question, only if their earliest role or degree is more than 15 years back: "Resumes usually show the last 15 years or so in detail and leave graduation years off once they're older than that, so the resume shows experience rather than age. Keep it that way?" Set `resume.graduation_year` ("auto" by default; "show" or "hide" if they want) and `resume.years_of_history` (default 15; older roles go in a one-line "Earlier experience").

## 5. Write the master resume

Write `resume/master-resume.md` in the format at the top of `tools/build_docs.py`, following the tailor skill's resume rules (see that skill's `references/resume-rules.md` if available; the short version: a tagline naming the role family and 2 or 3 domains, a 60 to 90 word profile without "I", 8 to 11 capabilities, 3 to 5 verb-first bullets for recent roles and 1 to 2 for older ones, only approved numbers, plain hyphens in dates, at most 800 words for two pages or 500 for one).

Build it: `python3 tools/build_docs.py resume resume/master-resume.md --out "resume/<First>_<Last>_Master_Resume.docx" --pdf`. Run `python3 tools/checks.py resume resume/master-resume.md` (numbers, graduation years and roles older than `resume.years_of_history`, credentials and never-say lines) and fix every finding before showing it: every tailored resume starts from this one. Send or point them to the file and ask for edits; apply them to the .md and rebuild.

## 6. Write

Set `setup.resume` to true once they're happy with the master. Rebuild the dashboard.
