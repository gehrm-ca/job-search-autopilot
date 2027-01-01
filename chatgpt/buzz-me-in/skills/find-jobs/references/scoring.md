# Scoring: fit times access

Two questions decide what gets proposed: **Can they truthfully meet what the posting asks?** (fit) and **Is there a person who can get their application read?** (access). Preferences from `profile/criteria.md` only break ties.

Run "Is this real?" (the reference with that name) on every posting first, so a scam that also fails a knockout is still named as a scam.

## 1. Knockouts

Skip the role, with the reason, if any of these holds:

- A company or title on the never-propose lists, or a deal-breaker in `profile/criteria.md`.
- Location or work model outside what `profile/criteria.md` allows.
- Pay is posted and its top is below the base floor. With no pay posted, estimate from the company's other postings or public salary data and mark it "pay unposted".
- A hard requirement the corpus can't support (a license, a clearance, a degree, a certification, a minimum of hands-on skill), or an application question they couldn't answer truthfully at the level asked.
- Their situation, from `profile/about-me.md`: no visa sponsorship when they need it, citizenship or a clearance they don't hold, full-time only when they want part-time.
- Already closed, or posted longer ago than the age limit. The limit is `max_posting_age_days` in the settings (7 by default), or the number of days since `last_run` when that is longer, up to 30, so someone who runs a session every week or two still sees what was posted in between. The first session in a folder uses 30. A role at a company where the user knows someone (any access but `none`) is never skipped for its age alone: keep it, give its age in the role's line, and let the "Is this real?" read say whether it may already be filled.
- The tracker already has this role (the same requisition, or the same title at the same company): they applied, passed or were turned down. Read the company's rows before proposing anything there.
- The tracker shows `max_open_per_company` open applications at this company (2 by default) in the last `company_window_days` days (60), or a rejection for a similar role there within `reapply_after_rejection_days` days (90). Many applications to one company lower the odds of each, and recruiters see them all.

**Exception:** when a recruiter reached out or someone has offered to refer them, propose it anyway and name the knockout in the role's line, so the user decides.

## 2. Fit (0 to 100)

List the posting's stated requirements (the "required", "minimum" or "must have" items; with no such list, the first 6 to 8 substantive qualifications). For each, read `resume/career-corpus.md`: supported, partly supported, or not. Fit is supported plus half of partly, divided by the total, times 100, rounded. Show the arithmetic.

Write the fit line: `meets 6 of 8; gaps: SQL at scale, healthcare domain`. Preferred qualifications don't lower fit; matching several can add up to 5 points.

Weigh the work, not only the list: when the posting's responsibilities or field are far from anything in the corpus, cap fit at 70 however many listed requirements match, and say why. Transferable skills count as "partly", not "supported", unless the corpus shows the same work.

A posting that fits well (75 or more) but sits outside every lane in `profile/criteria.md` gets one line: "Try this title? <job title> (<why it fits>)". Never shortlist it on its own.

**Trial lane** (its Notes start with "Trial until"): a direction they are testing, not yet a target. Give it at most one web search a week. Score its roles as usual, but record them as Found, and build no package and prepare no application, until its Notes say "Talked" or the user says to go ahead. A role that someone brought to them (access `inbound` or `referral`) is the exception. The best one gets one line in the summary, beside who to talk to. On the trial date, ask once: keep or drop.

## 3. Access (the best one wins)

| Access | Meaning |
|---|---|
| `inbound` | A recruiter or hiring manager contacted them about this role |
| `referral` | Someone they know and trust (a close tie in `data/contacts.csv`) works there and could refer or forward |
| `hm-post` | The hiring manager announced the role in their own post and invited contact |
| `former-employer` | They used to work at this company |
| `1st-degree` | Someone they know works there, not yet a confirmed close tie |
| `none` | Nobody yet |

Record who, and how the user knows them, in the tracker's `contact` cell. Never guess a tie: an inferred one is labeled "inferred".

## 4. Propose or not

Shortlist the role when one of these holds (the names are settings):

- access is `inbound`, `referral` or `hm-post`, and fit is at least `propose_fit_with_person` (50 by default); or
- access is `former-employer` or `1st-degree`, and fit is at least `propose_fit_first_degree` (60); or
- access is `none`, fit is at least `propose_fit_cold` (75), and the week's cold applications are under `cold_apps_per_week` (10).

Everything else is recorded as Found (worth keeping an eye on) or Skipped (with the reason).

## 5. Order

Two groups, then fit.

1. **Someone has acted, or will vouch** (`inbound`, `referral`, `hm-post`): these come first, in that order, then by fit.
2. **Everything else, by fit.** A weak tie (`former-employer` or `1st-degree`) counts for a little: add the gap between `propose_fit_cold` and `propose_fit_first_degree` (15 by default) to its fit for ordering only, the same allowance the propose rule gives it. So at about the same fit the role with the tie goes first, and a cold role that fits much better is not buried under it. Say the tie and the fit in each role's line.

A name on a list is not a way in. A link or a bump from someone who barely knows the user does little more than a cold application; a person who will say "talk to this one" does far more. So a weak tie is a reason to ask that person first (the ask may turn it into a referral), not a reason to put the role ahead. When the user's own counts say otherwise (the Coach's split), their counts win: say so and order by them.

## 6. Record it

Each role read gets one row in `data/tracker.csv` (the job-search-setup skill's `references/file-templates.md` has the columns and the rules for editing the file by hand): status Shortlisted, Found or Skipped; `fit`; `access`; `legit`; the link; and in `notes` the fit line and, for a skip, the reason.
