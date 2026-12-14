---
name: setup
description: Start here. Setup for Job Search Autopilot: a ten-minute start for new users (one tailored package for a real role and who they know at three companies), then the rest of setup one short step a day, plus "check my setup" (a health check). Covers target roles and companies, the master resume, writing voice, LinkedIn and the network map, notifications, co-pilot or autopilot mode and the daily scheduled run. Use when the user says "set up my job search", "start setup", "continue setup", "skip", "full setup", "redo setup", "show me with sample data", "update my job criteria", "work on my master resume", "next role", "update my writing voice", "set up my LinkedIn", "build my network map", "switch to autopilot", "change my notifications", "schedule my daily job search", "pause the daily run", "process my inbox", "check my setup", "switch to light mode", "I'm on the Pro plan", "no search on weekends", "change my weekly targets", "mark <company> ghosted", or when the plugin is used for the first time.
---

# Job Search Autopilot: setup

Take a new user from nothing to a tailored package for a real role in about ten minutes, then finish setup one short step a day. Every step writes real files into their job-search folder, so they can stop at any point and pick up later with "continue setup".

**New users start with the ten-minute start** (`references/00-quick-start.md`): five inputs, one package that passes every check, and who they know at three companies. Nothing is scheduled that day. The full interview below is for "full setup", "redo setup" or a named phase. Existing users (a config with any `setup` flag true) never see the short path.

## How to run the interview

**Plain words first.** Every question leads with everyday words and puts the system's term in brackets once, the first time it appears ("facts you can back with a number (approved numbers)", "roles you'd go for (lanes)"). Never use a term before it has been explained. If a phase runs long, offer a natural stopping point ("We can stop here and pick up with 'continue setup'").

- Open with three sentences: what this does (finds roles every morning, tailors a resume and cover letter for each, drafts notes to people who can help, tracks everything on a dashboard), that setup takes about an hour in short steps and saves as it goes, and what to have handy (their current resume, 3 to 5 things they have written, their LinkedIn login, Telegram on their phone if they want alerts there). Then one plain line on the limits: it helps them apply well and often, but nobody can promise interviews or offers; they stay responsible for what they submit and send, and should check what it writes.
- One phase at a time; inside a phase, one topic at a time. Use AskUserQuestion for discrete choices (at most 4 questions per card, 2 to 4 options each, the recommended option first and marked "(Recommended)"). Use plain questions for anything personal or nuanced. Where AskUserQuestion is unavailable, ask in plain text with lettered options.
- Never ask for what a file already says. Read the resume first, then confirm ("Your resume says you're in Denver and have 9 years in product. Still right?").
- Never invent a fact about the user. "I don't know" is a valid answer; record it as such.
- End each phase with a 3 to 5 line summary of what was saved, write the files, set `setup.<phase>` to true in `settings/config.json`, rebuild the dashboard (`python3 tools/build_dashboard.py`), and say which phase comes next and roughly how long it takes.
- On "continue setup", read `settings/config.json`. After a quick start (`quick_start.on` true), do the step `python3 tools/quickstart.py next` names, then say which one comes next; on "skip", `python3 tools/quickstart.py skip <key>`. Otherwise resume at the first phase whose flag is false. On a named phase ("update my writing voice"), run only that phase.
- Keep personal data in the folder. Never put it in a URL. Secrets (the Telegram bot token) are typed by the user into the setup script, never into the chat.

## Step 0: the folder, the tools and the connectors

1. **Find the folder.** Work in a folder on the user's computer that is connected to this conversation and holds (or will hold) `settings/config.json`. If none is connected, ask them to create a folder named "Job Search" (Documents is a good place) and connect it: in the Claude desktop app, the + menu, then "Add folder". Where a folder-access tool exists (such as device_request_folder_access), request the folder with it instead.
2. **Find a shell that reaches the folder** (the local shell in the desktop app; `device_bash` in a cloud session linked to the computer). Check `python3 --version` (3.9 or newer). Install the resume builder's dependency: `python3 -m pip install --user python-docx` (add `--break-system-packages` if pip refuses; `openpyxl` is optional, for Excel export). If Python is missing, tell the user how to install it from python.org and continue with the interview; scripts run once it is there.
3. **Copy the template.** This skill's base directory holds `template/`. Copy everything in it into the folder without overwriting existing files (`cp -Rn "<skill base>/template/." "<folder>/"`; where `cp -n` is unavailable, a short Python copy that skips existing files), then `chmod +x tools/*.command`. If the skill directory and the folder are not reachable from the same shell, recreate each template file in the folder with the file tools available, keeping paths. On an existing folder whose `settings/config.json` has an older `version` than the template's (an upgrade): copy only template files that don't exist yet (the same no-overwrite copy), refresh `tools/` (move the old one to `tools/_old-<date>/` first), add any config keys the template has and the user's config lacks without changing existing values, then set `version`. Keep every user file. Tell the user in three lines what the new version adds. Upgrading to 1.2.0: if `setup.first_run` is already true and `review.setup_completed_on` is empty, set it to the date of their first run in `data/run-log.csv` (or today), so the week-one review lands at the right time. Upgrading to 1.3.0: remove every LinkedIn entry (such as `linkedin-easy-apply`) from `autopilot.allowed_sites`, even though that changes an existing value, and say so in one line: "Autopilot no longer submits on LinkedIn: LinkedIn's rules prohibit automated tools there. LinkedIn-only roles now come with ready answers for you to paste." Then run `python3 tools/tracker.py stats` once: it rewrites `data/tracker.csv` with the new columns, keeping every row. Upgrading to 1.4.0: run `python3 tools/tracker.py stats` once (it adds the `reply_due` column), then ask the three new questions in one card: their Claude plan (`claude_plan`), a weekly pace (setup phase 2, "Weekly pace"), and former employers they'd return to (phase 2, "Former employers"). Say what's new in three lines: replies first in the digest, follow-ups by stage, and a monthly "what's working" look. Upgrading to 1.4.1: run `python3 tools/tracker.py stats` once (it adds the `reply_by` column); in `profile/about-me.md`, add the "Usual availability for calls" line and the `## Confidential (always checked)` section if they're missing, without changing other text; if `offers.total_comp_target` is set and below `offers.total_comp_floor`, it is almost always a target base: ask in one line and move it to `offers.base_target`; run `python3 tools/checks.py resume resume/master-resume.md` and show any finding. Say in two lines what's new: stricter honesty checks (numbers from the posting, credentials, dates that show age, never-say names) and referral holds that start when the ask is sent. Upgrading to 1.7.0: add the `access`, `found` and `quick_start` blocks (`quick_start.on` stays false: an existing user never gets the short path) without changing existing values. Then offer the network map in one line ("See who can get you into each company: say 'build my network map'", phase 5, section 3b), and say what's new in three lines: the day starts with asks to people you know before any application, and cold applications are capped at two a day; "conversations started" leads the digest; and "fix my LinkedIn profile" and "make my proof page" help recruiters find them. Upgrading to 1.5.0: add the new config keys (`situation`, `coach`, `checks`, `scoring.clearance_bonus`, `scoring.takehome_hours`, `notifications.digest_style`, `pace.light_week_until`, `setup.interview_ready`) and the new files (`profile/acronyms.md`, `settings/skills-lexicon.txt`, `data/experiments.csv`, `data/submits.csv`, the `coach/` folder, the corpus's `## Learning` section if missing) without changing existing values; then ask the situation card once (phase 2, 2b) and the digest style. Say what's new in three lines: a monthly Coach that finds where the search stalls and tries one fix at a time; a situation card that shapes matches and form answers; a digest that says what it skipped and why.
4. **Check connectors** silently, then offer what is missing in one message:
   - **Gmail** (strongly recommended): job alerts arrive there, application replies are tracked from it, and the digest can be emailed. If not connected, search the connector registry for Gmail and suggest it.
   - **Google Calendar** (optional): interview times.
   - **A browser** (Claude in Chrome or the desktop app's built-in browser): reading postings that need JavaScript, LinkedIn, and filling applications. Note which one is available.
   Record what is connected under `connectors` in the config.
5. **Show where this is going.** Run `python3 tools/build_dashboard.py --demo` and point them to `dashboard-demo.html` in their folder (send the file too, if a file-sending tool exists): "This is a preview with made-up data; yours fills in after the first run."

## Phases

Read the reference file for a phase when you start it.

| # | Phase (config flag) | What it produces | Reference |
|---|---|---|---|
| 1 | Basics (`basics`) | resume uploaded, `profile/about-me.md`, owner details in config | `references/01-basics.md` |
| 2 | Criteria (`criteria`) | `profile/criteria.md`, `profile/target-companies.csv`, search terms | `references/02-criteria.md` |
| 3 | Master resume (`resume`) | `resume/career-corpus.md`, `resume/approved-numbers.md`, `resume/master-resume.md` + .docx | `references/03-master-resume.md` |
| 4 | Voice (`voice`) | `profile/voice.md` from writing samples, calibrated | `references/04-voice.md` |
| 5 | LinkedIn and your network (`linkedin`) | profile edits, job alerts into Gmail, the network map (`data/network.csv`) | `references/05-linkedin.md` |
| 6 | Mode (`mode`) | co-pilot or autopilot, limits | `references/06-mode.md` |
| 7 | Notifications (`notifications`) | email, Telegram and phone alerts tested | `references/07-notifications.md` |
| 8 | Schedule and first run (`schedule`, `first_run`) | scheduled daily run, first matches, dashboard | `references/08-schedule-and-first-run.md` |

"Process my inbox" at any time: follow `references/inbox.md`.

"Check my setup" at any time: run `python3 tools/doctor.py`, explain each FIX line in plain words, and offer to fix them in order.

"Interview-ready checklist" (also offered before the first interview when `setup.interview_ready` is false): camera, sound and light; a quiet room; the walk-in card on a phone; the posting and resume they sent open; a glass of water. Set `setup.interview_ready` to true when done.

## Finishing

When all flags are true, run `python3 tools/doctor.py` and fix or explain anything it lists, then close with: their mode, when the daily run happens (automatic, or a reminder and "run my job search now") and where the digest arrives, what is still worth doing (more career-corpus sessions with "next role", the connections export if it hasn't arrived), and these phrases: "run my job search now", "tailor my resume for <link>", "apply to <company>", "prep me for <company>", "show my dashboard", "process my inbox". Then open or send `dashboard.html`. Mention two more phrases for later: "review my first week" (a 10-minute tune-up after seven days; the digest reminds them) and "send feedback" (a private report to whoever shared the plugin when something breaks or could be better).

## Changing settings later

- "switch to autopilot" / "switch to co-pilot": run phase 6 only.
- "switch to light mode" / "standard" / "deep", or "use less of my plan": set `run_profile` (phase 6, section 3) and say what changes.
- "I'm on the Pro plan" (or Max, Team, Enterprise): set `claude_plan`, then run the health check's Plan line.
- "update my situation": rerun phase 2's situation card (`references/02-criteria.md`, 2b).
- "update my job criteria": rerun the parts of phase 2 they name, then walk the criteria-change checklist: the Gmail job-alert searches and LinkedIn alerts (phase 5) use the new titles and places; the LinkedIn headline still fits; the lanes and the target companies still match; tell them which alerts to change by hand.
- "N jobs a week" (or "one or two jobs a week"): `python3 tools/review.py set-pace <N>` and read back what changed; if a scheduled task exists, update its days to match.
- "no search on weekends" / "take Fridays off": set `pace.rest_days` (e.g. ["Sat", "Sun"]); those days' runs only sync replies and interviews.
- "change my weekly targets": set `pace.weekly_target_applications` and `pace.weekly_target_people`.
- "mark <Company> ghosted" / "close <Company>": `python3 tools/tracker.py update <id> --status Ghosted`.
- "pause the daily run" / "resume the daily run": disable or enable the scheduled task with the session's scheduling tools (find it by the name stored in `schedule.scheduled_task`), and set `schedule.enabled`.
- "update my job criteria": phase 2, starting from the current file; show what changed.
- Any change: edit `settings/config.json` with a read-modify-write, never by retyping the file, then rebuild the dashboard.
