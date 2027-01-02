# Scoring: fit, access and want

Two questions decide what gets proposed: **Can they truthfully meet what the posting asks?** (fit) and **Is there a person who can get their application read?** (access). A third, **How much would they want it?** (want), orders roles that are close, and keeps work from going into a job they'd turn down. Show all three apart, never blended into one number.

Run "Is this real?" (the reference with that name) on every posting first, so a scam that also fails a knockout is still named as a scam.

## 1. Knockouts

Skip the role, with the reason, if any of these holds:

- A company or title on the never-propose lists, a deal-breaker in `profile/criteria.md`, or a rule marked `skip` under "Learned from roles you passed on" there (name the rule).
- A must-have in `profile/criteria.md` that the posting plainly fails. When the posting says nothing about it, that isn't a knockout: name it as a question in the role's line.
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

## 4. Want (0 to 10)

From `profile/criteria.md`, or from what they've said in this chat when there is no file. It says nothing about whether they'd get the job.

1. **List what they want.** What matters most counts 3 for the first, 2 for the second and 1 for the third. Then 1 each for an industry they want, the company size or stage they prefer, their target pay, and the work model they prefer. Count nothing twice: when remote is one of the three, leave out work model.
2. **Mark each** met, partly or not. Partly is half: a posted range that starts below the target but reaches it, or stays between the floor and the target; a hybrid job when they want remote and can live with its office days. What the posting, a page you opened and the user all leave unsaid (growth, a good manager, the culture) counts half too, and is named as a question to ask, so a posting that says little isn't flattered by it.
3. **Want** is the points met, divided by the points counted, times 10, rounded (a half rounds up).
4. **Take 2 off** for each rule marked `lower` that applies. It never goes below 0. An industry under "Avoid" scores 0 on its line and caps want at 3, however good the rest is.

Write the want line: `want 8 of 10: remote yes, payments yes, company larger than they like; pay not posted` (3 for remote, their first; 2 for payments, their second; 0 for size; half a point for the pay: so 5.5 of 7).

**When fewer than 3 points could be marked from something said,** write `want not known yet`. Never guess it from the resume. The five-job exercise fills it in ("learn what I like", the preferences reference in the job-search-setup skill).

**When fit and want disagree, say so:**

- **A good fit they wouldn't want** (want 3 or less, and nobody has acted or will vouch): record it as Found, name what it misses, and build nothing until they say so: "You meet 7 of 8, but it's fully on-site at a company of 40,000. Want it anyway?"
- **A stretch they'd love** (want 8 or more, nobody there, fit from `propose_fit_with_person` up to `propose_fit_cold`): too thin to send cold, and worth asking about if someone there will vouch. Record it as Found with that question: "You'd want this one, and it's a stretch. Who do you know there?"

## 5. Propose or not

Shortlist the role when one of these holds (the names are settings):

- access is `inbound`, `referral` or `hm-post`, and fit is at least `propose_fit_with_person` (50 by default); or
- access is `former-employer` or `1st-degree`, and fit is at least `propose_fit_first_degree` (60); or
- access is `none`, fit is at least `propose_fit_cold` (75), and the week's cold applications are under `cold_apps_per_week` (10).

A want of 3 or less is the exception in section 4: Found, not shortlisted, unless someone has acted or will vouch.

Everything else is recorded as Found (worth keeping an eye on) or Skipped (with the reason).

## 6. Order

Two groups, then fit, with want for roles that are close.

1. **Someone has acted, or will vouch** (`inbound`, `referral`, `hm-post`): these come first, in that order, then by fit plus want.
2. **Everything else, by fit.** A weak tie (`former-employer` or `1st-degree`) counts for a little: add the gap between `propose_fit_cold` and `propose_fit_first_degree` (15 by default) to its fit for ordering only, the same allowance the propose rule gives it. So at about the same fit the role with the tie goes first, and a cold role that fits much better is not buried under it. Then add want (0 to 10, or 5 when it isn't known yet), also for ordering only: it settles roles that are close, and never lifts a job they can't back far above one they can.

A name on a list is not a way in. A link or a bump from someone who barely knows the user does little more than a cold application; a person who will say "talk to this one" does far more. So a weak tie is a reason to ask that person first (the ask may turn it into a referral), and moves the role up by that allowance and no more. When the user's own counts say otherwise (the Coach's split), their counts win: say so and order by them.

Each role's line gives the three, in this order: `Fit 81. Want 8 of 10. Way in: Priya Shah, former colleague.` With nobody there: `Way in: nobody yet.`

## 7. Record it

Each role read gets one row in `data/tracker.csv` (the job-search-setup skill's `references/file-templates.md` has the columns and the rules for editing the file by hand): status Shortlisted, Found or Skipped; `fit`; `access`; `legit`; the link; and in `notes` the fit line, the want line and, for a skip, the reason.
