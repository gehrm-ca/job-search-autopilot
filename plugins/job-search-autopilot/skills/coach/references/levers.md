# Levers by stage

Each lever has an id (used with `coach.py propose --lever`), what the system can change or prepare, what only the person can do, and what it costs them. Pick the one that fits the person, not the one that looks most impressive. The ids match `LEVERS` in `tools/coach.py`.

## Finding (good fits found per week)

| Lever | The system | The person | Cost |
|---|---|---|---|
| `adjacent-titles` | Proposes three titles their corpus supports; adds one as a lane on a yes. If they want something different, offers the five questions in the setup skill's `references/not-sure.md` | Picks which | A few minutes |
| `more-sources` | Turns on another source (Hiring Cafe, HN Who's Hiring, LinkedIn hiring posts) | Nothing | A little more run time |
| `career-pages` | Reads target companies' career pages more often | Adds five companies to the list | More run time |
| `loosen-knockout` | Shows the knockout that skipped the most good fits | Decides whether it still holds | None, if it no longer matters to them |

## Applying (shortlisted roles sent within a week)

| Lever | The system | The person | Cost |
|---|---|---|---|
| `smaller-queue` | Fewer packages a run | Applies within three days of a package | None |
| `autopilot` | Submits simple employer forms within the autopilot rules | Agrees to the rules | Less control; every submit is recorded |
| `apply-session` | Puts the Apply list first | Blocks 20 minutes on run days | 20 minutes |

## Hearing back (applications that got a reply)

| Lever | The system | The person | Cost |
|---|---|---|---|
| `more-asks` | Drafts the day's asks to people the user knows first and lowers cold applications to one a day | Sends the asks | Ten minutes a day |
| `referral-first` | Holds tier 1 and 2 packages for a referral ask | Sends the asks | A few notes a week |
| `hiring-manager-note` | Drafts a short note to the hiring manager | Sends it | Five minutes each |
| `employer-site` | Finds the employer's own posting | Applies there | None |
| `top-need-first` | Leads the resume with the posting's top need | Nothing | None |
| `apply-fast` | Skips postings older than five days | Applies the same week | Fewer roles |
| `widen-location` | Offered only when 80% or more of the last 90 days' applications were remote; shows the hybrid and onsite roles within a commute that the search left out, and adds them to `profile/criteria.md` on a yes | Says where, and how far they'd travel | Office days |
| `apply-then-note` | Sets `followups.note_on_apply`: a short note to the recruiter or hiring manager drafted with each application, and one follow-up 3 days later (a last one at 10), instead of the first nudge at 7 days | Sends them | Five minutes per application |
| `build-network` | Drafts alumni, former-professor and event notes | Sends two a week | Time |

Huntr's 2026 reports link replies with tailored resumes, employer career sites and fewer, better-aimed applications; the tool's reference for this stage comes from the same source.

## Screens (first conversations that move on)

| Lever | The system | The person | Cost |
|---|---|---|---|
| `pitch` | A recruiter-screen drill with a 60-second pitch built on the role's top need | Practices it out loud | 15 minutes |
| `pay-first` | The words to ask for the range first | Uses them | None |
| `reply-fast` | Drafts replies the same day | Sends within a day | None |

## Interviews (processes that reach an offer)

| Lever | The system | The person | Cost |
|---|---|---|---|
| `weakest-dimension` | Drills aimed at the lowest rubric dimension from the debriefs | Two sessions a week | 30 minutes each |
| `story-bank` | A story map in each guide | Nothing | None |
| `debrief` | A scored debrief, or the three quick questions in the next digest | Answers them, or says "debrief <company>" | 1 to 10 minutes |
| `setup-first` | The round's setups in each guide (segment grid, depth ladder, How line), scored first in drills | Lays the setup down in the first two minutes | 20 minutes a round |

## Offer (offers at or above target)

| Lever | The system | The person | Cost |
|---|---|---|---|
| `nine-items` | The ask for everything in writing | Sends it | None |
| `one-counter` | One counter with its evidence | Makes the call | A conversation |
| `timing` | Asks for time; drafts speed-up notes to other processes | Sends them | None |

## Reading a result

- Under `coach.min_sample` rows since the start, the answer is "too early to say". Keep going or end it; don't read meaning into it.
- "Better" or "worse" means more than 20% away from the baseline. Anything closer is "about the same".
- A result is linked with the change, not proof of it: the market moves too. Say so once.
