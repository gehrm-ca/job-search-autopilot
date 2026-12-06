---
name: review
description: The week-one review for Job Search Autopilot, and a tune-up any time after. Reads what the search did (roles found, shortlisted and skipped, packages built and sent, replies, edits to drafts, plan usage) and adjusts criteria, thresholds, run size, sources and co-pilot or autopilot with the user, about 10 minutes. Use when the user says "review my first week", "week-one review", "review my job search", "tune my search", "how is my search going", "why am I not getting matches", or when the digest or a scheduled reminder says the week-one review is due.
---

# Review and tune the search

A week in, the user has seen real matches and real drafts, so this is the right time to fix what doesn't fit them. The review is a short conversation that changes settings with their agreement; it never changes anything on its own.

## 1. Get the numbers

In the job-search folder: `python3 tools/review.py week` (add `--since YYYY-MM-DD` for a later tune-up), `python3 tools/tracker.py stats` and `python3 tools/doctor.py`. Also look at the last few digests in `digests/` and at `data/today.json` for skipped roles and their reasons.

## 2. Open with what happened, in four lines or fewer

For example: "Six runs. 48 roles found, 9 shortlisted, 5 packages built, 2 sent. No replies yet, which is normal in week one. Most skips were about pay below your floor." Then the health-check items, if any, in plain words.

## 3. Walk through five questions, one at a time

Use the hints from `review.py` to choose which matter most; skip the ones the numbers already answer. Use AskUserQuestion for choices, with the option the numbers support first and marked "(Recommended)".

1. **Are these the right roles?** Show three shortlisted and three skipped roles, one line each. Ask what's off: titles, seniority, industries, locations, company size. Update `profile/criteria.md` and the searches (setup phase 2) for what they change; show the before and after.
2. **Is the bar right?** If good roles were skipped or weak ones shortlisted, adjust `scoring.propose_fit_cold` (and the other thresholds) by 5 points at a time, and say what that would have changed this week.
3. **Do the drafts sound like them?** Look at `feedback/edits.md`. A tag that keeps recurring becomes a proposed rule in `profile/style-rules.md`, worded and shown for their yes. If they rewrote most of a resume, ask what they changed and fix the corpus or the resume rules, not just the one file.
4. **Is the run the right size?** Packages waiting more than three days, or a plan usage limit reached, mean a smaller run (`run_profile` light, or fewer run days). Unused capacity and a strong week mean standard or deep. Say what changes in one line each.
5. **Co-pilot or autopilot?** Autopilot makes sense only if they sent several packages with little or no editing and want fewer clicks. Never push it; if they want it, run setup phase 6. If they're happy in co-pilot, keep it.

Also ask once whether the digest is reaching them where they read it, and offer "change my notifications" if not.

## 4. Save and close

Every change goes through a read-modify-write of the file, never by retyping it. Then:

- `python3 tools/review.py done` (records the week-one review so the reminder stops),
- `python3 tools/build_dashboard.py`,
- if `review.week_one_task` names a reminder task that is still enabled, disable it with the session's scheduling tools.

Close with a three-line summary of what changed and when the next run happens. Suggest the next review in about a month, or any time they say "tune my search". If something in the plugin itself got in their way, offer "send feedback".
