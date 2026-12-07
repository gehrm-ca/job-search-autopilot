# Phase 6: co-pilot or autopilot (about 5 minutes)

Goal: the user chooses how much Claude does without asking, and understands exactly where the line is.

## 1. Explain the two modes, then ask

Say it plainly:

- **Co-pilot.** Every run, Claude finds roles, scores them, builds a tailored resume (and a cover letter when needed) for the best ones, and drafts notes to people who can help. The digest lists them. They reply "apply to 1 and 3" (or open a package and apply themselves). Claude fills in the application and stops at the Submit button for them to click.
- **Autopilot.** Same, and during the daily run Claude also submits the strongest matches on its own: only on simple application forms on the employer's own site, only up to a daily limit, only for postings that look real, and only when every question can be answered from `profile/about-me.md`. Everything else waits in the digest as "Ready to submit", and one reply ("submit all") clears it.

What stays the same in both: notes and emails to people are always drafts they send themselves (their name and relationships are on the line, and LinkedIn penalizes automated messaging); Claude applies on the employer's own site where it can, and never fills in LinkedIn Easy Apply (LinkedIn's rules prohibit automated tools there; LinkedIn-only roles come with answers ready for them to paste); Claude never creates accounts on job sites, types passwords, solves CAPTCHAs, takes assessments, or makes up an answer.

Honest limits of autopilot, said once: it needs the computer awake with the Claude desktop app open and a browser connected when the run happens; and Claude's own safety checks may still pause before some submissions, in which case those wait as "Ready to submit" rather than being lost.

Ask with a card ("Mode"): "Co-pilot (Recommended to start)" / "Autopilot". Suggest starting in co-pilot for a week to see the quality, then switching with "switch to autopilot".

## 2. If autopilot, set the limits

One card:
1. **Daily limit** ("Daily limit"): "1 a day" / "3 a day (Recommended)" / "5 a day".
2. **Bar to auto-submit** ("Minimum fit"): "Fit 85+ only" / "Fit 75+ (Recommended)" / "Fit 70+".
3. **Which forms** ("Sites", multi-select): "Greenhouse, Lever and Ashby (Recommended)" / "Workable and SmartRecruiters". Workday and other sites that need an account always wait for them, and LinkedIn is never on the list.
4. **Optional cover letters** ("Optional letters"): "Skip when optional (Recommended)" / "Always include one".

Then check `profile/about-me.md`: any field still "ask me" means forms with that question will wait. Offer to fill the gaps now.

## 3. How much each run does (plan usage)

Say it plainly: each run is a long piece of work for Claude (reading email and job pages, writing tailored resumes, checking them, sometimes using the browser), so it uses a real share of their Claude plan's usage, every day it runs. Then ask ("Run size"):

- "Light: 2 tailored applications, 2 notes, no LinkedIn reading, career pages once a week. Good on a Pro plan or if you hit usage limits."
- "Standard (Recommended): 4 applications, 4 notes, career pages twice a week, a second-opinion review of the best package."
- "Deep: up to 8 applications, LinkedIn hiring posts, a review of every package, full interview guides with drills."

Ask which Claude plan they're on (Pro, Max, Team or Enterprise) and set `claude_plan`; the health check uses it to warn when a run size is likely to hit the plan's usage limit. Set `run_profile`. Tell them they can change it any time ("switch to light mode"), and that interview prep always comes first when budget is short. Fewer run days (Mon, Wed, Fri) is the other way to save usage.

## 4. Cold volume

Confirm `volume.cold_apps_per_week` from phase 2 ("Your search sends at most 10 cold applications a week; applications where you know someone are never capped. Keep 10?").

## 5. Write

Set `mode`, the `autopilot` block, `run_profile` and `volume` in the config; set `setup.mode` to true; rebuild the dashboard.
