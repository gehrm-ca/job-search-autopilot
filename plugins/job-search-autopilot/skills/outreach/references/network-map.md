# The network map (`tools/paths.py`)

Who can get the user into each target company, and how well they know them. Most hires that come through a person start with someone the user already knows, so the map comes before any application. Everything stays in the user's folder.

## Sources (`access.sources` in the config)

| Source | File | What it gives |
|---|---|---|
| `linkedin` | `data/private/Connections-<date>.csv` (moved there by `match_connections.py`) | Names, profile links, when they connected; company and title only in a full export taken before Dec 20, 2026 |
| `email` | `data/email-contacts.csv` (built below) | People the user wrote to, how often, when last, the company from their email domain |
| `corpus` | `resume/career-corpus.md` | The user's employers and dates: someone at a former employer who connected while the user was there worked with them |
| `schools` | the corpus's Education section | Alumni, and the LinkedIn alumni search for a company with no path |
| `named` | `data/contacts.csv` | People the user names, with how they know them (these win) |

Corrections live in `data/network-overrides.csv` (`paths.py tie` and `paths.py where`). `data/network.csv` is rebuilt from these each time: never edit it by hand.

## Build it

1. LinkedIn: if `match_connections.py --status` exits 1, ask for the export first (setup phase 5). A full export kept in `data/private/` stays the source of companies; a newer names-only file adds the people connected since.
2. Email (Gmail connected, read-only): search sent mail from the last three years, newest first, up to 300 threads. For each person the user wrote to, keep one row: `name`, `domain` (the part after the @, never the address), `first` and `last` (dates the user wrote to them), `sent` (messages the user sent them), `received` (their messages in the same threads), and `context` (at most eight words in your own words, such as "worked together at Northgate Bank"; never quoted message text). Skip mailing lists, no-reply senders, recruiters' automated mail, and the user's own addresses. Write `data/email-contacts.csv`; the build drops any cell that holds an address.
3. Run `python3 tools/paths.py build`. It prints how many people it found, how many work at target companies and how many have no company.
4. The tie pass: a LinkedIn export alone makes every tie "connected", so no path is warm yet. Run `python3 tools/paths.py people --tier 1` and ask once: "Who here do you know well, or worked with?" Record each answer with `paths.py tie "<Name>" close|colleague|acquaintance`. Two minutes here turns catch-ups into referral asks.
5. Show the tier-1 coverage: `python3 tools/paths.py coverage --tier 1`. Then the gaps: `python3 tools/paths.py gaps --tier 1`.

Rebuild weekly (the weekly review) and after any new export, email scan or named person.

## Names-only exports (from December 20, 2026)

LinkedIn's connections export stopped including company and title. When `paths.py build` says the export has names only, say so plainly and fill companies in this order:
1. Email domains (automatic).
2. The "who's where" pass: show the tier-1 companies and ask, "Who do you know at any of these?" Record each answer with `python3 tools/paths.py where "<Name>" "<Company>"`.
3. A company's LinkedIn People page in the built-in browser, read-only (`https://www.linkedin.com/company/<slug>/people/`, which lists the user's first-degree connections there). Each page counts against the run's `linkedin_page_budget`; never click Connect or Message, and stop at the budget.

Keep the full export taken before the cutoff: it is the record of where people worked then. Paths from it say "as of your LinkedIn export of <date>", so the user can judge whether it's still true.

## Tie strength

| Tie | When | Changed with |
|---|---|---|
| close | the user says so, or two-way email (3+ each way) in the last year | `paths.py tie "<Name>" close` |
| colleague | worked together: the user says so, an email context says so, or they're at a former employer and connected while the user was there | `... colleague` |
| emailed | the user wrote to them in the last two years | `... emailed` |
| acquaintance | wrote to them longer ago | `... acquaintance` |
| alumni | same school (the user says so) | `... alumni` |
| connected | LinkedIn only | `... connected` |
| stranger | never contacted | `... stranger` |

When the user corrects a tie ("Owen's a close friend", "I've never met Pia"), run `paths.py tie` with the one word and rebuild. Never upgrade a tie on a guess.

## Best path (`paths.py best "<Company>" --role "<title>" --json`)

Ranked: a person at the company with the strongest warm tie (a referral ask), then someone who can introduce (a close or emailed tie the user says knows people there: an intro ask), then alumni and connections there (a catch-up), then the recruiter. Each path carries a `why` built from the sources: "you said: worked together at Northgate Bank, 2017 to 2020; you emailed 6 times, last in June 2026". Show the why with every ask so the user can check it in a glance.

With no path, say so, then give the suggestions it returns: ask a close tie in the field, and the LinkedIn alumni search for the company and the user's school. A gap at a tier-1 company is worth one of the day's asks.

## Quiet search

When `situation.quiet_search.current_employer` is set, the build leaves out everyone at that company: they never appear as a path, an introducer or a reconnect.

## Privacy

`network.csv`, `asks.csv` and `email-contacts.csv` hold no email addresses and no message text. "Send feedback" never reads them, and they never leave the folder.
