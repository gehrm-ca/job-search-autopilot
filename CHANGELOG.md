# Changelog

Newest first. Versions follow [semantic versioning](https://semver.org): a new feature is a minor version, a fix is a patch.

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
