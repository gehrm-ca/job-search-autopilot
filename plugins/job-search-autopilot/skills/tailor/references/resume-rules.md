# Resume rules

These produce the kind of resume recruiters read in 30 seconds and applicant tracking systems parse cleanly. `profile/style-rules.md` overrides anything here when the user has said otherwise.

## Format (rendered by `tools/build_docs.py`)

- US Letter. Two pages for 8 or more years of experience (at most 800 words), one page otherwise (at most 500). Never three.
- No tables, columns, text boxes, icons, photos or color blocks: they break ATS parsing.
- Date ranges with a plain hyphen and spaces: `Jan 2021 - Present`. The builder converts dashes in role dates; the checks flag any left elsewhere.
- Filename from the builder: `First_Last_Company_Role.docx`, at most 70 characters.

## Header

- `# FIRST LAST`
- `tagline:` the posting's title family plus two or three domains the posting cares about, e.g. `SENIOR PRODUCT MANAGER | PAYMENTS & RISK PLATFORMS`. Never a generic "Experienced Professional".
- `contact:` city and state (or "Remote, US"), phone, email, LinkedIn URL, and the portfolio or personal site from `profile/about-me.md` when there is one. Never a street address.
- `links:` (optional second line) for work links that matter to this role, labeled: `Portfolio: site.com/work | GitHub: github.com/you`. Always include the portfolio for design, engineering, writing and research roles, and the specific case study or repo when it matches the posting. The builder makes every address clickable.

## Section order

1. **PROFESSIONAL PROFILE** (EXECUTIVE PROFILE for director-level and above)
2. **SELECTED IMPACT** (optional, 3 to 4 lines, for senior or metrics-heavy roles): `<result phrase> | <employer>`, approved numbers only.
3. **CORE CAPABILITIES** (the header may name what the posting values, e.g. PROGRAM & DELIVERY CAPABILITIES)
4. **PROFESSIONAL EXPERIENCE**
5. **EARLIER EXPERIENCE** (optional: older roles compressed to one line or one bullet each)
6. **EDUCATION** (and certifications, or a separate CERTIFICATIONS & TOOLS section)

## Profile

Three or four sentences, 60 to 90 words, no "I":
1. `<Role family> leader with <N>+ years <doing the posting's core job> across <2 to 4 industries>.`
2. What they do, in the posting's verbs (this is where posting vocabulary belongs).
3. Scale: team size, budget, users, markets, using approved numbers.
4. Optional: credentials the posting asks for.

## Core capabilities

8 to 11 noun phrases in Title Case separated by ` • `, in the posting's vocabulary, only for skills the corpus supports. More than 11: group them with bold labels (`Delivery | Roadmapping • OKRs • Release Planning`). A tool or method the user has never used never appears here.

## Length that fits the career

The rules scale with the corpus, never the other way round:
- **Bullet length** follows what the corpus block holds: 12 to 35 words. A short block makes a short bullet; never pad to reach a length.
- **Pages** follow depth, not years: one page under five years of history; two pages when three or more roles each hold three or more corpus blocks (an 18-year military career is several roles, not one).
- **The profile** has three shapes: early career (what they studied and built, and the work they want), career changer (the work they're moving to, then the transferable proof), returner (the experience, then one plain line on the break if they want it). Never invent seniority for any of them.

## Experience bullets

- Rewritten for this posting from the corpus; never pasted from the master.
- Verb first; past tense (present tense for the current role); one sentence of 18 to 35 words.
- Shape: scope, who they worked with, outcome. "Led a 6-person squad with Risk, Legal and Engineering to rebuild card onboarding, cutting approval time 40% for 2M applicants."
- Numbers sit inside the sentence, never as a leading "+38%". No arrows, no "0→1" (write "0-to-1"), no bold inside bullets.
- Name the stakeholder functions the posting names. Never internal code names or confidential figures.
- Per role: 3 to 5 bullets for the two most recent, 2 to 3 for the next, 1 to 2 for older ones. Lead each role with the bullet most relevant to the posting.
- The lead story from `trace.md` appears in the first role where it fits, and in the profile or selected impact.

## Honesty and over-tailoring

- A requirement the corpus doesn't support is never claimed. Put the strongest adjacent evidence forward instead; the cover letter (if any) may name the gap.
- Posting language is welcome in the tagline, profile verbs and capabilities. Bullets stay in the user's own words: six or more words copied from the posting is flagged.
- Only numbers from `resume/approved-numbers.md`, phrased as approved; estimates carry "about" or "~".
- Write like a person: short, concrete, the user's own words. Words that read as machine-written (see AI TELL in the checks) make a reader doubt everything else on the page.

## Leave out

Photos, date of birth, marital status, full street address, salary history, "references available on request", objective statements, graduation years older than 15 years (`resume.graduation_year`: "auto" leaves them off, "hide" always, "show" never; checked automatically), detail on roles older than `resume.years_of_history` years (default 15: those go in one "Earlier experience" line with employers and titles, no bullets), and anything listed under "Never say or claim" in `profile/about-me.md` (short phrases there are checked automatically in every resume, letter and note; longer lines are rules to follow).

## Government and academic resumes

Some public-sector postings (for example US federal roles) expect month/year dates, hours per week and location for every role, and run longer. Use `meta:` lines under each role and `--font Arial`, keep two pages as the target, and ask the user for any missing hours or grades rather than guessing.
