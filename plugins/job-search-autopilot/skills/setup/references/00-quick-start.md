# The ten-minute start (new users)

Goal: in about ten minutes, one tailored package ready to send for a real, current role, plus who the user knows at three companies they want. Everything else in setup arrives later as one short step a day. Nothing is scheduled today.

Who gets it: a new folder (no `settings/config.json` yet, or every `setup` flag false). An existing user never sees it; "continue setup" for them is the upgrade path in SKILL.md.

## 0. Start the clock (silently)

Copy the template (SKILL.md Step 0, items 1 to 3; connectors are checked in item 4 without a separate message). Set `quick_start.on` to true and run `python3 tools/quickstart.py clock start`.

## 1. Five inputs, one message (2 minutes)

Open with three lines on what the plugin can and can't do (SKILL.md Step 0, item 5: only this folder; the scripts can't reach the internet; nothing sent but drafts you send; Claude's own processing by Anthropic). Then ask for all five at once, in plain words:
1. Their resume (upload, or paste it).
2. The role they want, in a sentence ("a senior data analyst on a retail team"), or "not sure".
3. Three companies they'd love to work for, or "suggest some" (then look at up to eight employers and suggest the three with the newest matching postings, none older than 30 days, with each posting's age; with fewer than three, say so and ask them to name the rest).
4. Where: a city, remote, or both.
5. One must-have ("at least $95K base", "no night shifts", "fully remote").

Don't ask anything else today, with one exception: if the role is "not sure", follow `not-sure.md` now, then carry on with the role they pick. If none appeals, carry on with the nearest role to their last job and say that's what you did.

If they say "show me with sample data" first, run `python3 tools/build_dashboard.py --demo` and open or send `dashboard-demo.html` (under a minute), then come back to the five inputs.

"Suggest some": three employers that hire for that role in that place now, each with a current matching posting (web search), one line on why each. They pick or swap.

## 2. Write the basics from what they gave (no questions)

- `profile/about-me.md`: name, email, phone and links from the resume header only. Config `owner` the same.
- `profile/criteria.md`: lane A from the role sentence (title family and 2 to 3 titles to search), the location, and the must-have as a knockout or a floor. Leave the rest of the template as it is.
- `profile/target-companies.csv`: the three companies, tier 1, with their careers page and ATS (web search).
- `resume/career-corpus.md`: a draft from the resume, one `### Company | Title | Mon YYYY - Mon YYYY | City` heading per role with its bullets, then `### Education`. First line: "Draft from your resume; the short interviews add what it leaves out."

## 3. One confirmation for the numbers (1 minute)

`python3 tools/quickstart.py numbers <resume file>` lists each resume line that claims a number. Show the list and ask once: "Which of these are right as written? Say 'all', the ones that are, and any that are estimates." Then `python3 tools/quickstart.py approve <resume file> --ids <ids> --estimate <ids>` (or `--all`). These become the approved numbers; a number they don't confirm stays out of everything you write.

## 4. One current posting per company (2 minutes)

For each company, find the one open role closest to the role sentence on its own careers page or ATS board, and confirm it there (`python3 tools/checks.py link <url>` says `direct_jd`). Skip anything older than 30 days or outside the location. Save each to `inbox/postings/` and add it: `python3 tools/tracker.py add --company "<Company>" --role "<title>" --url <url> --status Found`. If a company has nothing that fits, say so in one line and keep going with the other two.

## 5. One tailored package (3 minutes)

Pick the best of the three (fit to the role sentence and the must-have) and follow the **tailor** skill for it: resume only, plus a cover letter only when the posting requires one. Run `python3 tools/checks.py package <dir>` and fix every finding until it says CLEAN. Then `python3 tools/quickstart.py clock package` and `python3 tools/tracker.py update <id> --status "Package ready" --package applications/<dir>`.

## 6. Who they know there (1 minute)

Before reading their mail, if Gmail is connected and `safety.gmail_send_blocked` isn't true, ask them to block Gmail's send tool (Plugins in the sidebar, or Customize on some accounts, then Gmail, tool permissions; 30 seconds) and record it. Ask: "Do you know anyone at <A>, <B> or <C>, even a little?" Record each name in `data/contacts.csv` with how they know them. With Gmail connected, search sent mail for each company's email domain (read-only; names and domains only, per the outreach skill's `references/network-map.md`) and write what you find to `data/email-contacts.csv`. Then `python3 tools/paths.py build` and `python3 tools/paths.py best "<Company>"` for each. Show one line per company: the best way in and why, or "no one yet" with its first suggestion.

## 7. Close (under a minute)

Show, in this order: the package (where it is, the one thing to check before sending), the warm paths, and the first setup step from `python3 tools/quickstart.py next`. Say plainly that nothing is scheduled yet: tomorrow, "run my job search now" does a full run, and each day's digest brings one setup step of five minutes or less (each can be skipped). "Continue setup" any time does the next step now. One line on what to expect: searches take three to four months for most people (the typical first offer comes around day 102), and Friday's digest says whether a quiet week is bad luck or a reason to change something. `python3 tools/quickstart.py status` and `python3 tools/doctor.py` list what's left.

Then one optional line, unless they came through `not-sure.md` or have just said no to it: "Want up to three roles you may not have considered? Five questions, five minutes." Follow `not-sure.md` on a yes.

Rebuild the dashboard (`python3 tools/build_dashboard.py`) and open or send it.

## Timing

Aim for ten minutes from the first message to the CLEAN package, not counting the user's own reading. If a step runs long (a slow careers page, a long resume), skip ahead and say what was left for tomorrow. `python3 tools/quickstart.py clock show` gives the minutes from start to first package.
