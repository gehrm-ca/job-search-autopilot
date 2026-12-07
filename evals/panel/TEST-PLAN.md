# User panel test plan (v1.4.0)

Six made-up job seekers, each played by a separate Claude agent, use Job Search Autopilot in a sandbox built from the plugin's template and their own sample data. Each agent runs the system for its person (following the skills and running the tools, as the plugin would in the desktop app), then judges every result as that person would. The goal is the kind of feedback a real user panel gives: what helped, what confused, what felt risky, what broke, and what's missing.

Everything here is fictional: names, employers, schools, numbers, `example.com` addresses and 555-01xx phone numbers.

## The panel

| Slug | Person | Situation | What they stress |
|---|---|---|---|
| `priya-new-grad` | Priya Raman, 24, Austin | MS Business Analytics (2026), two internships, on F-1 OPT: will need sponsorship | Thin corpus, honest tailoring, sponsorship knockouts, a scam, a one-way video invite, wanting volume |
| `marcus-laid-off` | Marcus Bell, 41, Seattle | Staff backend engineer laid off in October; about three months of runway; wants autopilot | Autopilot limits, per-company limits, cooldowns, a rejection streak, insights over 45 applications, plan usage |
| `dee-returner` | Dolores "Dee" Alvarez, 58, Phoenix | Healthcare operations director back after a two-year caregiving break; low tech comfort | Graduation year and older roles, the gap, age-coded postings, an AI interviewer, a pay question, simplicity |
| `sam-career-changer` | Sam Okafor, 34, Columbus | High school science teacher moving into instructional design | Transferable skills, Not claimed tools, referral first, adjacent titles, voice, low answer rate |
| `hannah-employed` | Hannah Kowalski, 37, Denver | Senior product designer, employed, searching quietly; two late-stage processes | Confidentiality, replies first, an offer with a deadline, a long take-home, a counter, a former employer |
| `luis-veteran` | Luis Ferreira, 38, San Antonio | Army logistics NCO retiring in February 2027 with an active Secret clearance | Military-to-civilian translation, clearance as a plus, scam recruiter emails, USAJOBS, SkillBridge timing |

## What each sandbox holds

- The plugin's workspace template, as setup copies it (tools, settings, data files).
- `profile/`, `resume/` and `settings/config.json` for the person (setup already done, except where a scenario re-runs a phase).
- `inbox/postings/`: five or six postings from this morning's sources, and `postings-expected.json` (what a correct run does; the agent reads it only after the run).
- `inbox/emails/`: the messages a Gmail search would return today (recruiter replies, invites, rejections, an offer, scams).
- `data/`: tracker history, contacts and offers where the scenarios need them, dated relative to the build day.
- `PERSONA.md` (who they are, what they want, what worries them, how comfortable they are with tech) and `SCENARIOS.md` (what they say, in order).

Connectors are simulated: no network, no browser, no Gmail. The agent treats `inbox/emails/` as the Gmail results, writes drafts to files, and never pretends something was sent.

## Coverage

| Area | Priya | Marcus | Dee | Sam | Hannah | Luis |
|---|---|---|---|---|---|---|
| Setup phases (as the person answers) | ● | | ● | ● | | ● |
| Daily run and digest | ● | ● | ● | ● | ● | ● |
| "Is this real?" (ghosts, scams) | ● | ● | ● | ● | | ● |
| Knockouts and fit | ● | ● | ● | ● | ● | ● |
| Per-company limits, cooldown | | ● | | | | |
| Tailoring and the package gate | ● | ● | ● | ● | | ● |
| Not claimed list | ● | | ● | ● | | ● |
| AI TELL, GRAD YEAR | ● | | ● | ● | | |
| Referral first, outreach notes | | ● | | ● | ● | |
| Replies and follow-ups by stage | | ● | ● | ● | ● | ● |
| Interview prep and formats | ● | | ● | | ● | |
| Offers and counters | | | | | ● | |
| Pace, rest days, what's working | ● | ● | ● | ● | ● | |
| Autopilot and safety limits | | ● | | | | ● |
| Privacy and confidentiality | ● | | | | ● | ● |

## How each agent reports

For every scenario: what the person asked, what the system did (commands run, files written), the result as the person sees it, and the person's ratings (1 to 5) for **useful**, **clear** and **trustworthy**, plus friction, confusion and anything that felt risky. Then findings, each with a type (bug, usability, content, missing feature, safety), severity (critical, high, medium, low), evidence (exact command and output, or the file and line), and a suggested fix. Then an overall verdict in the person's words, and the three changes that would matter most to them.

Output: `PANEL-REPORT.md` and `findings.json` in the sandbox.

## Severity

- **Critical:** could harm the user (a false claim sent, data exposed, a scam not caught, an application or message sent without approval).
- **High:** a main task fails or gives a wrong result the user would act on.
- **Medium:** works, but confusing, slow or likely to be misread.
- **Low:** polish.
