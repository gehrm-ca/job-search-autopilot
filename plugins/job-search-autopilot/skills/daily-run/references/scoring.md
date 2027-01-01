# Scoring: fit times access

Two questions decide what gets proposed: **Can they truthfully meet what the posting asks?** (fit) and **Is there a person who can get their application read?** (access). Preferences from `criteria.md` only break ties.

## 1. Knockouts first

Skip the role, with the reason, if any of these holds:
- A company or title on the never-propose lists; a deal-breaker from `criteria.md`.
- Location or work model outside what `criteria.md` allows.
- A `skip` rule in `criteria.md`'s "Learned from roles you passed on" (`python3 tools/passes.py rules`): the note says `rule L<n>: <the rule>`, so forgetting the rule can reopen the role. A `lower` rule there isn't a knockout: it takes 10 off fit.
- Pay posted and its top is below the base floor (and total-comp floor). No pay posted: estimate from the company's other postings or public salary data and mark "pay unposted". If `scoring.require_pay` is true, no posted pay is itself a knockout ("no pay range posted"); many states now require one, so a missing range is common only where they don't.
- A hard requirement the corpus can't support (a license, a clearance, a degree, a certification, a minimum of hands-on skill they don't have), or an application question they could not answer truthfully at the level asked.
- Already closed, or posted longer ago than the age limit: `scoring.max_posting_age_days`, or the days since the last run when that is longer, up to 30 (the first run uses 30), so a user who runs it weekly still sees what was posted in between. A role at a company where the user knows someone (any access but `none`) is never skipped for its age alone: keep it and give its age in the role's line.
- Your situation: `python3 tools/checks.py match data/postings/<date>/<file>.md --company "<Company>"`. A KNOCKOUT line (excluded company, no visa sponsorship when it's needed, a higher clearance than they hold, full-time only for a part-time search, U.S. citizenship when they aren't a citizen) is a knockout with that line. PLUS lines (sponsors, a clearance they hold, SkillBridge) add `scoring.clearance_bonus` for a clearance match and go on the match line. NOTE lines (start date, AGE-CODED wording, a long process, an unpaid take-home) go on the match line as they are; they never skip a role on their own.
- Per-company limits: `python3 tools/tracker.py company "<Company>" --role "<Role>" --url <url>`. SAME REQ (they already applied to this role), LIMIT (already `volume.max_open_per_company` open applications there in the last `volume.company_window_days` days) or COOLDOWN (rejected for a similar role within `volume.reapply_after_rejection_days` days) is a knockout with the line it prints. Many applications to one company lower the odds of each, and recruiters see them all.

**Exception:** when access is `referral` or `inbound`, propose anyway and name the knockout in the role's line, so the user decides.

## 1b. Is this real?

Run it on **every** posting and every recruiter email, before the knockouts, so a scam that also fails a knockout is still named as a scam (and never reaches the user as an ordinary skip). Every digest says how many were read and how many looked like scams, even when the count is zero ("Checked 23 postings; none looked like a scam"). For each: `python3 tools/checks.py legit data/postings/<date>/<file>.md --employer <found | not_found | unchecked>` (add `--url` and `--posted` when the file lacks them). It reads the posting, the date and the tracker's history (the same title at the same company first seen 14 or more days ago is a repost), and prints a verdict with each signal and its innocent reading. These are signals, not accusations: say them that way.

| Verdict | What the run does |
|---|---|
| Looks real | Score as usual. |
| Unclear | Score as usual; the role's line in the digest starts "Check first:" with the signal. |
| Likely ghost | Record as Found, not shortlisted, with the reason, unless access is `inbound`, `referral` or `hm-post` (a person behind it is the best evidence it's real); then shortlist with "Check first:". |
| Possible scam | Record as Skipped with the reason and put one line under "Looks like a scam" in the digest. Never build a package, apply or reply. |

Record the verdict as `legit` in the matches file.

## 2. Fit (0 to 100)

List the posting's stated requirements (the "required", "minimum" or "must have" items; if there is no such list, the first 6 to 8 substantive qualifications). For each, check `resume/career-corpus.md`: supported, partly supported, or not. Fit = (supported + half of partly) ÷ total × 100, rounded.

Write the fit line: `meets 6 of 8; gaps: SQL at scale, healthcare domain`. Preferred qualifications don't lower fit; matching several of them can add up to 5 points.

Weigh the work, not just the list: when the posting's responsibilities or domain are far from anything in the corpus (a quota-carrying sales role for a teacher whose skills transfer), cap fit at 70 however many listed requirements match, and say why in the fit line. Transferable skills count as "partly", not "supported", unless the corpus shows the same work.

**Outside every lane:** a posting that matches the corpus well (fit 75 or more) but sits outside every lane gets one line in the digest: "Try this title? <title> (<why it fits>)". Never shortlist it on its own; if the user says yes, add the title to a lane.

**Trial lane** (its Notes start with "Trial until"): a direction they are testing, not yet a target. Give it at most one web search a week. Score its roles as usual, but record them as Found, and build no package and prepare no application, until its Notes say "Talked" or the user says to go ahead. A role that someone brought to them (access `inbound` or `referral`) is the exception. The best one gets one line in the digest, beside who to talk to. On the trial date, ask once: keep or drop.

## 3. Access (best one wins)

| Access | Meaning |
|---|---|
| `inbound` | A recruiter or hiring manager contacted them about this role |
| `referral` | Someone they know and trust (a close tie in `contacts.csv`) works there and could refer or forward |
| `hm-post` | The hiring manager announced the role in their own post and invited contact |
| `former-employer` | They used to work at this company (a "boomerang": applications to former employers draw interviews about twice as often as the same people's other applications, Huntr 2026) |
| `1st-degree` | A first-degree connection works there (`data/linkedin-matches.csv`), not yet a confirmed close tie |
| `none` | Nobody yet |

Record who in `access_who` (for example "Priya Shah, former colleague").

## 4. Propose or not

Shortlist the role when:
- access is `inbound`, `referral` or `hm-post`, and fit ≥ `scoring.propose_fit_with_person` (default 50); or
- access is `former-employer` or `1st-degree`, and fit ≥ `scoring.propose_fit_first_degree` (default 60); or
- access is `none`, fit ≥ `scoring.propose_fit_cold` (default 75), and the weekly cold limit has room.

Everything else is recorded as Found (worth keeping an eye on) or Skipped (with the reason).

## 5. Order and score

Order the shortlist by access (the table's order), then fit. Then compute `score` for sorting and the dashboard: fit, plus up to 10 for preferences (the user's top-ranked priorities in `criteria.md`: pay at or above target, a tier-1 company, the preferred work model and industry), plus 5 for a posting under 3 days old or closing within 3 days, plus `scoring.former_employer_bonus` (default 5) when access is `former-employer`. Cap at 100.

## 6. The matches file

`data/matches/<date>.json` is a list; each item:

```json
{"company": "Cedar Bank", "role": "Senior Product Manager, Payments", "url": "https://...",
 "employer_url": "https://boards.greenhouse.io/cedarbank/jobs/...", "legit": "Looks real",
 "source": "LinkedIn alert", "location": "Remote (US)", "work_model": "remote", "salary": "$165-195K",
 "date_found": "2026-12-01", "fit": 82, "access": "1st-degree", "score": 88,
 "status": "Shortlisted", "notes": "meets 7 of 8; gaps: card issuing. Access: Priya Shah (1st-degree)."}
```

Use `"status": "Skipped"` with the reason in `notes` for knockouts and possible scams, and `"Found"` for the rest.
