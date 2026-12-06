# Scoring: fit times access

Two questions decide what gets proposed: **Can they truthfully meet what the posting asks?** (fit) and **Is there a person who can get their application read?** (access). Preferences from `criteria.md` only break ties.

## 1. Knockouts first

Skip the role, with the reason, if any of these holds:
- A company or title on the never-propose lists; a deal-breaker from `criteria.md`.
- Location or work model outside what `criteria.md` allows.
- Pay posted and its top is below the base floor (and total-comp floor). No pay posted: estimate from the company's other postings or public salary data and mark "pay unposted".
- A hard requirement the corpus can't support (a license, a clearance, a degree, a certification, a minimum of hands-on skill they don't have), or an application question they could not answer truthfully at the level asked.
- Posted longer ago than `scoring.max_posting_age_days`, or already closed.

**Exception:** when access is `referral` or `inbound`, propose anyway and name the knockout in the role's line, so the user decides.

## 2. Fit (0 to 100)

List the posting's stated requirements (the "required", "minimum" or "must have" items; if there is no such list, the first 6 to 8 substantive qualifications). For each, check `resume/career-corpus.md`: supported, partly supported, or not. Fit = (supported + half of partly) ÷ total × 100, rounded.

Write the fit line: `meets 6 of 8; gaps: SQL at scale, healthcare domain`. Preferred qualifications don't lower fit; matching several of them can add up to 5 points.

## 3. Access (best one wins)

| Access | Meaning |
|---|---|
| `inbound` | A recruiter or hiring manager contacted them about this role |
| `referral` | Someone they know and trust (a close tie in `contacts.csv`) works there and could refer or forward |
| `hm-post` | The hiring manager announced the role in their own post and invited contact |
| `former-employer` | They used to work at this company |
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

Order the shortlist by access (the table's order), then fit. Then compute `score` for sorting and the dashboard: fit, plus up to 10 for preferences (the user's top-ranked priorities in `criteria.md`: pay at or above target, a tier-1 company, the preferred work model and industry), plus 5 for a posting under 3 days old or closing within 3 days. Cap at 100.

## 6. The matches file

`data/matches/<date>.json` is a list; each item:

```json
{"company": "Cedar Bank", "role": "Senior Product Manager, Payments", "url": "https://...",
 "source": "LinkedIn alert", "location": "Remote (US)", "work_model": "remote", "salary": "$165-195K",
 "date_found": "2026-12-01", "fit": 82, "access": "1st-degree", "score": 88,
 "status": "Shortlisted", "notes": "meets 7 of 8; gaps: card issuing. Access: Priya Shah (1st-degree)."}
```

Use `"status": "Skipped"` with the reason in `notes` for knockouts, and `"Found"` for the rest.
