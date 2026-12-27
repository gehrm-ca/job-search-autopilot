# Pilot kit (1.7.0)

A one-week pilot with five to ten peers who are job searching now. The goal is two numbers and one list: the median minutes to a first tailored package, the conversations started in week one, and the top setup problems (they become the FAQ in the guide and the README). Running the pilot is the maintainer's step; this is what to send and what to collect.

## Before day one

1. Each pilot user installs the plugin (README, "Install") and makes an empty Job Search folder.
2. Ask them to request their LinkedIn connections export first (Settings & Privacy, Data privacy, Get a copy of your data, Connections): LinkedIn emails it later. Since December 20, 2026 it has names only; anyone who kept an older full export should use that one.
3. After their first session, have them say "send feedback" once, so Claude asks where reports go: they give the maintainer's email and it's saved as `support.email` in their own folder. That's the only setting the pilot needs.

## Day one: the ten-minute start (time it)

They say "set up my job search" and give the five inputs. Claude starts a clock (`quickstart.py clock start`) and stops it when the first package passes every check (`clock package`). Ask each person afterwards:
- How many minutes did it feel like? (The card has the measured number.)
- Where did you wait, and where were you confused?
- Would you send the package as it is? If not, what would you change?

## Days two to seven

Nothing to do beyond normal use: each morning, the digest's asks, applications and one short setup step. Ask them to note any moment they got stuck, in their own words.

## End of the week: the outcome card

They say "share my outcome card". Claude runs `python3 tools/feedback.py outcome`, shows them the card (counts only: weeks active, applications, applications with a person, asks sent and answered, referrals, conversations started, first calls, offers, minutes to the first package, plugin version) and, only on their yes, drafts it as an email to `support.email` or gives them the GitHub issue link to paste into. No names, companies, titles or text are in it.

## What the maintainer collects

| From each person | Where it comes from |
|---|---|
| Minutes to the first package | the outcome card |
| Conversations started, asks sent, applications | the outcome card |
| Top three setup problems, in their words | a short reply or "send feedback" reports |
| Would they keep using it? (yes, maybe, no) and why | a short reply |

Release criteria the pilot settles: a median of ten minutes or less to the first package across the pilot, and the FAQ rewritten from what actually went wrong. Keep the replies outside this repository; only counts and generic problem descriptions go in `evals/` (no names, employers or details).

## After week one

- Rewrite "When setup gets stuck" (plugin README) and "If something isn't working" (the guide) from the top problems.
- Fix what strangers would hit first in the directory edition too: it has been in Anthropic's plugin directory since 2026-12-27 (`docs/directory-submission.md`).
- Re-run the user panel (`evals/panel/`) against 1.7 if the pilot raised anything the panel would catch.
