---
name: dashboard
description: Shows and updates the Job Search Autopilot tracker and dashboard - rebuilds dashboard.html (today's queue, pipeline board, applications table, charts of applications per week, funnel and response rate by channel, setup progress), answers questions about the search from the tracker, logs news the user reports, and exports the tracker to Excel. Use when the user says "show my dashboard", "how is my search going?", "what's in my pipeline?", "I heard back from <company>", "I got rejected by <company>", "I applied to <company> myself", "mark <company> as ghosted", "export my tracker", or asks for job search stats.
license: MIT
---

# Dashboard and tracker

`data/tracker.csv` is the record (one row per role); `tools/tracker.py` is the only way to change it, so stages only move forward and every write is backed up. `dashboard.html` is a self-contained page built from it: it opens in any browser, offline, and works on a phone.

## Show the dashboard

1. `python3 tools/build_dashboard.py`
2. Tell the user it's `dashboard.html` in their job-search folder (send the file if a file-sending tool exists, so they can open it on their phone). Its views: **Today** (what to apply to, notes to send, what's coming up with links to prep guides, this week's numbers, follow-ups), **Pipeline** (a board by stage), **Applications** (searchable, sortable table), **Insights** (applications per week by channel, how far roles get, response rate by channel, where roles come from; each chart has a table view) and **Setup** (progress, with the phrase to say for each step).
3. If they want it as a link they can open anywhere and an artifact tool is available, publish it as a private artifact only on request: it contains their personal search data.

## Answer questions

Use `python3 tools/tracker.py stats --json`, `tracker.py list [--status S | --group G]` and `tracker.py followups`. Answer in a few lines with the numbers, then one observation that's actually useful ("Your four screens all came from referrals; none of the 18 cold applications has turned into a screen yet."). Draw a small chart inline only if they ask to see one.

## Log news the user reports

| They say | Do |
|---|---|
| "close the quiet ones" | `tracker.py close-quiet --dry-run`, show the list, then `tracker.py close-quiet` on a yes |
| "mark <company> ghosted" (several rows there) | ask which one by role or id; never guess |
| "why did you skip <company>?" | the row's skip reason from `tracker.py list` and the `checks.py match` lines for its posting |
| "take a light week" | `review.py light-week start` and say what changes |
| "N jobs a week" | `review.py set-pace <N>` and read back what changed |
| "coach me" | the **coach** skill |
| "update my situation" | the setup skill, phase 2's situation card |
| "I sent the ask to <name>" | `tracker.py referral <id> --status asked` (the referral hold starts now) |
| "apply anyway to <role I skipped>" | `tracker.py update <id> --status Shortlisted` (the override is recorded in the row's notes), then the tailor skill |
| "<name> referred me" / "<name> can't refer me" | `tracker.py referral <id> --status referred` (or `declined`); a held package goes back on the Apply list |
| "I heard back from <company>, screen on Thursday" | `tracker.py update <id> --status Screening --next_step "Recruiter screen" --next_step_due <date>`; offer interview prep if they want it |
| "<company> rejected me" | `--status Rejected --note "<what they said>"`; one line of perspective, no platitudes |
| "I applied to <company> myself" | `tracker.py add --company ... --role ... --url ... --status Applied --channel <how>` |
| "Withdraw / not interested in <company>" | Not applied yet: ask why in a word, then `python3 tools/passes.py pass <id> --reason <word>` (the apply skill, "Passing on a role"). Already applied: `--status Withdrawn` with the reason as a note |
| "Mark <company> as ghosted" | `--status Ghosted` |
| "I got an offer from <company>" | follow the **offer** skill: `--status Offer`, the row in `data/offers.csv`, and the comparison in `offers/compare.md` |

Find the id with `tracker.py list` or `tracker.py seen --company ... --role ...`. If several rows match, ask which. To move a stage backwards (a correction), add `--force`.

Rebuild the dashboard after any change.

## Export

`python3 tools/tracker.py export-xlsx` writes `data/tracker.xlsx` (needs `openpyxl`; install it with pip if missing). The CSV itself also opens directly in Excel, Numbers or Google Sheets.
