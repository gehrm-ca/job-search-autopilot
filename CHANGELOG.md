# Changelog

Newest first. Versions follow [semantic versioning](https://semver.org): a new feature is a minor version, a fix is a patch.

## 1.4.0 (2026-12-07)

Built from what job seekers say goes wrong in 2026: silence after applying and after interviews, too many applications for too few interviews, AI-sounding writing, surprise interview formats, and burnout.

- **Reply today.** Employer messages that ask you for something (times, a document, an answer) are marked `needs_reply` during the email sync, get a drafted reply, and lead the digest and the dashboard until you've answered. New tracker column `reply_due` and command `replies`; `doctor.py` lists anything waiting.
- **Follow-ups by stage.** `tracker.py followups` now names the next step for every open row: a nudge 7 days after applying, a check-in 5 business days after an interview, one last note at 12, a suggestion to close the row as Ghosted when it stays quiet, and an optional feedback ask after a no that followed interviews. New `followups` config block. New note shapes: reply to a recruiter (with the process questions: rounds, timeline, take-home, AI use, pay band), post-interview check-in, last note, after a rejection, and former employer.
- **Per-company limits.** `tracker.py company` returns OK, SAME REQ, LIMIT or COOLDOWN: at most 2 open applications per company in 60 days, never the same role twice, 90 days after a no for a similar role. Scoring treats anything but OK as a knockout, unless someone there referred you or reached out. New `volume` keys.
- **Pace.** `review.py pace` compares the week with targets you set (`pace`: applications and people reached; a ceiling, not a quota), counts no's in the last two weeks and skipped runs, and suggests keeping going, stopping for the week, or a light week. It's in Friday's scorecard and the review. Rest days (`pace.rest_days`) only sync replies and interviews.
- **What's working** (new `tools/insights.py`): once a month, answer rates by where you applied, who got you in, fit, the "Is this real?" read, days from finding to applying, cover letter or not, and source, using only applications old enough to have had an answer and only groups big enough to compare (`insights`). Suggestions go to you for a yes; nothing changes on its own. A low answer rate after 30 applications brings a suggestion of three adjacent titles.
- **AI TELL.** The package and note checks flag phrases that read as machine-written ("delve", "proven track record", "in today's fast-paced world" and similar). Hiring managers say they spot them; candidates are rewriting to avoid them.
- **Interview formats.** New `interview-prep/references/formats.md`: AI interviewers, one-way video, identity checks, in-person rounds and take-homes, plus the process questions to ask early. The walk-in card gets a Format line; setup shows an interview-ready checklist once.
- **Former employers.** Setup asks which past employers you'd return to; they become tier-1 targets, and `former-employer` access adds `scoring.former_employer_bonus` (5).
- **Resume privacy.** `resume.graduation_year` ("auto" leaves years older than 15 off; "hide"; "show") is checked as GRAD YEAR, and `resume.years_of_history` keeps older roles to one line.
- **Optional pay rule.** `scoring.require_pay` skips postings without a pay range.
- **Sources and context.** Hiring Cafe as an optional source (`sources.hiring_cafe`); a layoffs and WARN-notice line in company prep sheets and offer decisions; Levels.fyi and posted ranges as evidence for a counter.
- **Plan line.** Setup records your Claude plan (`claude_plan`), and `doctor.py` says whether the run size fits it.
- The dashboard's Follow-ups block shows replies first, then each row's next step by stage.
- A reply in a live thread (a `Subject: Re:` line, or "reply" in the file name) may name days; the day-word check still applies to cold notes.
- The repository README now shows how the system works: a diagram of the daily run (light and dark), a flow of one role from found to offer, and the dashboard.
- New config keys: `claude_plan`, `followups`, `pace`, `insights`, and additions to `volume`, `scoring`, `sources` and `resume`. "continue setup" adds them without changing your values.

## 1.3.0 (2026-12-07)

- **Is this real?** Every shortlisted posting gets a read before any work goes into it: `checks.py legit` reports Looks real, Unclear, Likely ghost or Possible scam, with each signal and its innocent reading. Ghost signals: age, a repost of a title already in the tracker, evergreen "talent community" wording, a posting missing from the employer's own site, an agency hiding the employer, and no pay range where the law usually requires one. Scam signals: fees or equipment purchases, checks to deposit, gift cards or crypto, reshipping and task-pay work, requests for an SSN, bank details or an ID photo, chat-app interviews, free email addresses. Employers' own scam warnings and negated sentences ("we will never ask for…") don't count. Likely ghosts are recorded as Found; possible scams are skipped and named once in the digest, and the package gate blocks them. Unsolicited recruiter emails get the same check before they count as inbound.
- **Apply at the source.** Job-board and LinkedIn listings are confirmed on the employer's careers site or ATS first, and the package and application use the employer's posting. Google Jobs joins the sources (its "Apply on <employer>" links). `checks.py link` now says whether a link is the employer's, an ATS or a job board. The tracker records `employer_url` and `applied_via`, and the Friday scorecard compares response rates by where you applied.
- **Autopilot no longer submits on LinkedIn**, and Claude no longer fills in Easy Apply in either mode: LinkedIn's rules prohibit automated tools on its site. A LinkedIn-only role gets paste-ready answers in `answers.md`. Upgrading removes LinkedIn from `autopilot.allowed_sites`; `doctor.py` flags it if it comes back.
- **Offer stage** (new `offer` skill, `tools/offer_compare.py`, `data/offers.csv`): the nine things to get in writing, a comparison (annualized, first-year and four-year value, equity discounted by type, against your floors in the new `offers` config block), the ask for more time, speed-up notes to other processes, one counter, a decision memo on request, and the accept and wind-down steps. Offers lead the digest while open; `doctor.py` warns three days before a deadline.
- **Referral first.** At the companies in `referral_first.tiers` (tier 1 by default), when you know someone there, the run drafts the referral ask and holds the package for `referral_first.hold_days` (2) before applying either way. New tracker commands: `hold`, `referral`, `holds` and `thanks` (a thank-you to each referrer once the role has an outcome).
- **The Not claimed list.** `checks.py ledger` lists posting terms (tools, systems, certifications, named skills) that your career corpus doesn't back. They stay off the resume; each gets an honest "if asked" answer under `## Not claimed` in the package's `trace.md`, shown to you before you apply, used for screening questions and fed to interview prep. The package gate fails on a missing list (LEDGER) or a resume that uses a listed term (CLAIMED).
- New outreach shapes: thank the referrer, speed-up note, ask for more time, withdrawal.
- Tracker columns added: `legit`, `employer_url`, `applied_via`, `referrer`, `referral_status`, `referral_date`, `hold_until`, `referrer_thanked`. Existing trackers gain them on the next write, keeping every row.
- Credit: career-ops (MIT, github.com/santifer/career-ops) showed the "signals, not accusations" framing for posting legitimacy and the confirm-at-the-employer step.

## 1.2.1 (2026-12-06)

- **Removed the employer AI-rule stop** added in 1.2.0. Tailoring, applying, notes and interview prep no longer skip an employer whose posting or recruiter asks candidates not to use AI tools. Those rules are aimed at live, real-time help during interviews, which this plugin doesn't do; it helps candidates prepare, as any coach or friend would, and the candidate reviews and owns what they send. Employers use AI in screening too, so stopping only the candidate's side was one-sided. Unchanged: Claude never records, transcribes or assists during a live interview.
- The sample posting with that rule now tests the hidden-character check and a fit skip instead.

## 1.2.0 (2026-12-06)

- **Install from GitHub.** The repository is a plugin marketplace: Customize › Plugins › Add marketplace › `gehrm-ca/job-search-autopilot`. New versions arrive with **Update**; the zip stays available on each release.
- **"send feedback"** (new `feedback` skill and `tools/feedback.py`): a short bug report or idea with emails, phone numbers, links, folder paths, the user's name, contacts and tracked companies removed. The user sees it first; it goes as a Gmail draft to the maintainer they name, or as a GitHub issue they paste. No tracking.
- **Week-one review** (new `review` skill and `tools/review.py`): seven days after setup the digest suggests "review my first week", a 10-minute tune-up of criteria, thresholds, run size and co-pilot or autopilot, using what the search found, skipped and sent. Setup can also book a one-time reminder. `doctor.py` lists it when due.
- **Employer rules on AI.** When a posting, form or recruiter asks candidates not to use AI tools, tailoring, applying and interview prep stop and say so; the run lists the role for the user to apply on their own.
- **License and disclaimer.** MIT license; setup, the README and the guide say plainly that results aren't guaranteed and the user reviews what they send.
- **Release test set.** A made-up person, five sample postings (one with a line aimed at AI tools, one needing a clearance, one with an employer AI rule and hidden characters, one alert snippet), a clean package and a deliberately broken one, with automated tests for every tool, a privacy scrub, version checks and `RELEASE-EVAL.md` for Claude to run before each release.
- **Fix:** the tools now run on Python 3.9 as setup promises (a type annotation needed 3.10).
- New config blocks: `review` and `support`. "continue setup" adds them to existing folders.

## 1.1.0 (2026-12-06)

- The never-say list in `about-me.md` is checked in every resume, cover letter and note (`checks.py package` and `checks.py never`), with a per-package `Allowed:` line.
- Portfolio and work links in the resume header; email and web addresses are clickable.
- Run sizes (light, standard, deep) and a plain note on plan usage.
- Interview prep: company prep sheets, round guides with a walk-in card, drills and debriefs (`interview-prep` skill, `build_guide.py`).
- "check my setup" (`doctor.py`).

## 1.0.1 (2026-12-04)

- Scheduled runs need "Require this computer"; a reminder fallback when it isn't offered.
- The email digest is a Gmail draft (the connector can't send).

## 1.0.0 (2026-11-30)

- First version: setup interview, master resume, daily run, tailoring, outreach drafts, apply, tracker and dashboard, Telegram notifications.
