---
name: review
description: The week-one review for Job Search Autopilot, the monthly "what's working" look, and a tune-up any time after. Reads what the search did (roles found, shortlisted and skipped, packages built and sent, replies, which kinds of application got answers, edits to drafts, pace, plan usage) and adjusts criteria, thresholds, run size, sources, weekly targets and co-pilot or autopilot with the user, about 10 minutes. Use when the user says "review my first week", "week-one review", "review my job search", "tune my search", "how is my search going", "what's working in my search?", "why am I not getting matches", "I'm burned out", "take a light week", "N jobs a week", or when the digest or a scheduled reminder says a review is due.
license: MIT
---

# Review and tune the search

A week in, the user has seen real matches and real drafts, so this is the right time to fix what doesn't fit them. The review is a short conversation that changes settings with their agreement; it never changes anything on its own.

## 1. Get the numbers

In the job-search folder: `python3 tools/review.py week` (add `--since YYYY-MM-DD` for a later tune-up), `python3 tools/tracker.py stats` and `python3 tools/doctor.py`. Also look at the last few digests in `digests/` and at `data/today.json` for skipped roles and their reasons.

For the monthly look ("what's working in my search?", or when `python3 tools/insights.py due` exits 0), also run `python3 tools/insights.py`. It compares answer rates by where they applied, who got them in, fit, the "Is this real?" read, how fast they applied, cover letter or not, and source, using only applications old enough to have had an answer. Groups below `insights.min_sample` are "too few yet": never draw a conclusion from them.

## 2. Open with what happened, in four lines or fewer

For example: "Six runs. 48 roles found, 9 shortlisted, 5 packages built, 2 sent. No replies yet, which is normal in week one. Most skips were about pay below your floor." Then the health-check items, if any, in plain words.

## 3. Walk through six questions, one at a time

Use the hints from `review.py` (and, in the monthly look, the suggestions from `insights.py`) to choose which matter most; skip the ones the numbers already answer. Use AskUserQuestion for choices, with the option the numbers support first and marked "(Recommended)".

1. **Are these the right roles?** Show three shortlisted and three skipped roles, one line each. Ask what's off: titles, seniority, industries, locations, company size. Update `profile/criteria.md` and the searches (setup phase 2) for what they change; show the before and after. When answers are scarce after 30 or more applications, suggest three adjacent titles that fit the corpus (in a randomized trial, suggesting related titles raised interviews, most for people who had searched narrowly) and add the ones they pick as a lane.
2. **Is the bar right?** If good roles were skipped or weak ones shortlisted, adjust `scoring.propose_fit_cold` (and the other thresholds) by 5 points at a time, and say what that would have changed this week.
3. **Do the drafts sound like them?** Look at `feedback/edits.md`. A tag that keeps recurring becomes a proposed rule in `profile/style-rules.md`, worded and shown for their yes. If they rewrote most of a resume, ask what they changed and fix the corpus or the resume rules, not just the one file.
4. **Is the run the right size?** Packages waiting more than three days, or a plan usage limit reached, mean a smaller run (`run_profile` light, or fewer run days). Unused capacity and a strong week mean standard or deep. Say what changes in one line each.
5. **Is the pace sustainable?** `python3 tools/review.py pace`. A long search wears people down, and more applications past a point bring fewer interviews each. Ask how the week felt. Offer to change `pace.weekly_target_applications`, `pace.weekly_target_people`, `pace.rest_days` (days with no new search) or a light week; a target is a ceiling to stop at, not a quota.
6. **Co-pilot or autopilot?** Autopilot makes sense only if they sent several packages with little or no editing and want fewer clicks. Never push it; if they want it, run setup phase 6. If they're happy in co-pilot, keep it.

Also ask once whether the digest is reaching them where they read it, and offer "change my notifications" if not.

## Light week and pace

- "I'm burned out" or "take a light week": `python3 tools/review.py light-week start`. Half the applications for seven days and no new LinkedIn pages; interview prep, replies and offers as usual. It ends by itself; the run asks how it went.
- "N jobs a week": `python3 tools/review.py set-pace <N>` sets the cap, the weekly target, the run size and the run days together; read the changes back.
- "Why am I not getting interviews?" belongs to the **coach** skill: it looks at every stage, not just one.

## 4. Save and close

Every change goes through a read-modify-write of the file, never by retyping it. Then:

- `python3 tools/review.py done` (records the week-one review so the reminder stops), and for the monthly look `python3 tools/insights.py done`,
- `python3 tools/build_dashboard.py`,
- if `review.week_one_task` names a reminder task that is still enabled, disable it with the session's scheduling tools.

Close with a three-line summary of what changed and when the next run happens. Suggest the next review in about a month, or any time they say "tune my search". If something in the plugin itself got in their way, offer "send feedback".
