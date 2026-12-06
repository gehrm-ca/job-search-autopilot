# Sources

Work through these in order. Stop sourcing when you have about three times as many candidates as today's package limit; quality beats volume. Record for every candidate: company, role title, direct posting URL, source, location and work model, pay if posted, date posted, and the full posting text.

## 1. Gmail since the last run (when `sources.gmail_alerts` is on and Gmail is connected)

Search, with `after:YYYY/MM/DD` for the lookback:

- Job alerts: `from:(jobalerts-noreply@linkedin.com OR jobs-noreply@linkedin.com OR alert@indeed.com OR noreply@glassdoor.com OR builtin.com OR wellfound.com OR otta.com OR welcometothejungle.com OR ziprecruiter.com) -in:sent`
- Recruiter outreach about a specific role: `(opportunity OR "your background" OR "a role" OR "reach out") -from:me -category:promotions`, then read each thread. A recruiter or hiring manager who contacted the user about a named role is **inbound**, the strongest access there is.
- Company talent-community emails for target companies.

An alert card is a lead, not a posting: open the employer's own posting (its careers site or ATS) and capture the full text there. If the alert links only to a LinkedIn job page, read that page if a browser is available; otherwise search the company's careers page for the same title.

Skip: newsletters, "jobs you may be interested in" digests with no matching titles, gig and AI-training platforms, pay-to-apply or pay-to-intro schemes, and recruiter messages that hide the client's name and ask for personal data first.

## 2. Target company career pages (`sources.career_pages`)

On the run profile's `career_pages_days` (and on the first run): every tier 1 company; tier 2 on the last of those days each week. Use the cheapest reliable route:

| ATS | Fetch (public JSON) |
|---|---|
| Greenhouse | `https://boards-api.greenhouse.io/v1/boards/<slug>/jobs?content=true` |
| Lever | `https://api.lever.co/v0/postings/<slug>?mode=json` |
| Ashby | `https://api.ashbyhq.com/posting-api/job-board/<slug>?includeCompensation=true` |
| Anything else | the careers URL from `target-companies.csv`, read with web fetch, or the browser when the page needs JavaScript |

The slug is the last part of the board URL in `target-companies.csv`. Filter titles against the lanes' title keywords and exclude words in `criteria.md`; keep a role only if its posting date is within `scoring.max_posting_age_days` (or undated but new since the last run). If a fetch is blocked, try the browser once, then note it.

## 3. Web search (`sources.web_search`)

The run profile's `web_searches` per run (1 to 5), rotating through the lanes:
- `"<title>" site:boards.greenhouse.io OR site:jobs.lever.co OR site:jobs.ashbyhq.com <location or "remote">`
- `"<title>" "<industry>" hiring <location> <current month and year>`

Open each promising result; keep only single-posting pages with a date inside the window.

## 4. LinkedIn hiring posts (only when `sources.linkedin_hiring_posts` is on and a browser is signed in)

Search posts for `hiring "<title>"` (past 24 hours; past week on Mondays), at most about a third of the LinkedIn page budget. Keep a post when the author is the hiring manager or on the hiring team (not a staffing agency: a "talent" or "staffing" headline, a personal email, #c2c or #w2 tags), the location fits, and the title is in a lane. Find the matching posting on the company's site; without one, it is a note-only lead. A post with more than 100 reactions is crowded: keep it only at fit 60 or above and list it after quieter ones. Access for these roles is `hm-post`, and the author's name goes in `access_who`.

## 5. Hacker News "Who is hiring?" (only when `sources.hn_whos_hiring` is on)

On the first run on or after the 2nd of each month: find the thread through `https://hn.algolia.com/api/v1/search_by_date?tags=story,author_whoishiring&query=hiring`, then read its comments through the API and keep the ones matching a lane and location.

## Always

- Never compose or guess a URL; record only links you opened.
- Dedupe within the run on (company, title) and against the tracker with `tracker.py seen`.
- A posting on several boards: keep the employer's own page.
