# Sources

Work through these in order. Stop sourcing when you have about three times as many candidates as today's package limit; quality beats volume. Record for every candidate: company, role title, direct posting URL, source, location and work model, pay if posted, date posted (as YYYY-MM-DD), and the full posting text. Save each candidate's text to `data/postings/<YYYY-MM-DD>/<Company>_<Short_Role>.md` in the `job-description.md` format the tailor skill uses; the "Is this real?" check and, later, the package read it from there.

**Where to apply, best first:** the employer's own careers site or ATS board (Greenhouse, Lever, Ashby, Workday and the like); a Google Jobs listing's "Apply on <employer>" link (which leads there); other job boards; LinkedIn last. Job-board and LinkedIn listings are leads: confirm them at the employer (below) before scoring.

## 1. Gmail since the last run (when `sources.gmail_alerts` is on and Gmail is connected)

Search, with `after:YYYY/MM/DD` for the lookback:

- Job alerts: `from:(jobalerts-noreply@linkedin.com OR jobs-noreply@linkedin.com OR alert@indeed.com OR noreply@glassdoor.com OR builtin.com OR wellfound.com OR otta.com OR welcometothejungle.com OR ziprecruiter.com) -in:sent`
- Recruiter outreach about a specific role: `(opportunity OR "your background" OR "a role" OR "reach out") -from:me -category:promotions`, then read each thread. A recruiter or hiring manager who contacted the user about a named role is **inbound**, the strongest access there is.
- Company talent-community emails for target companies.

An alert card is a lead, not a posting: open the employer's own posting (its careers site or ATS) and capture the full text there. If the alert links only to a LinkedIn job page, read that page if a browser is available; otherwise search the company's careers page for the same title.

Skip: newsletters, "jobs you may be interested in" digests with no matching titles, gig and AI-training platforms, pay-to-apply or pay-to-intro schemes, and recruiter messages that hide the client's name and ask for personal data first.

Before counting an unsolicited recruiter email as **inbound**, check it: `python3 tools/checks.py legit - --company "<company>" --role "<role>"` with the whole message on standard input, headers included (From, Reply-To, the sender's address: a free email address or a reply-to that differs from the sender is a signal the body alone hides). "Possible scam" (a chat-app interview, a check to deposit, a fee, a free email address, a request for an SSN or bank details): it is not a lead. Put it in the digest's "Looks like a scam" line, with: don't reply with personal details, and report it at reportfraud.ftc.gov (US) if they want. Never log it as an application event.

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

**Google Jobs** (when a browser is available, one of the run's web searches): search Google for `<title> jobs <location or "remote">` and open the Jobs panel. For each listing in a lane, follow its "Apply on <employer site>" link (never an "Apply on LinkedIn" or other board link when the employer's is offered) and capture the posting there.

## 4. LinkedIn hiring posts (only when `sources.linkedin_hiring_posts` is on and a browser is signed in)

Search posts for `hiring "<title>"` (past 24 hours; past week on Mondays), at most about a third of the LinkedIn page budget. Keep a post when the author is the hiring manager or on the hiring team (not a staffing agency: a "talent" or "staffing" headline, a personal email, #c2c or #w2 tags), the location fits, and the title is in a lane. Find the matching posting on the company's site; without one, it is a note-only lead. A post with more than 100 reactions is crowded: keep it only at fit 60 or above and list it after quieter ones. Access for these roles is `hm-post`, and the author's name goes in `access_who`.

## 5. Hacker News "Who is hiring?" (only when `sources.hn_whos_hiring` is on)

On the first run on or after the 2nd of each month: find the thread through `https://hn.algolia.com/api/v1/search_by_date?tags=story,author_whoishiring&query=hiring`, then read its comments through the API and keep the ones matching a lane and location.

## 6. Hiring Cafe (only when `sources.hiring_cafe` is on and a browser is available)

Hiring Cafe (hiring.cafe) lists postings gathered straight from employers' own career sites, so it carries fewer reposts and agency listings than the big boards. Once per run, search one lane's title with the location and the posted-within filter set to the lookback. Each listing links to the employer's posting: capture it there, as for any lead. It is a lead source only; nothing is applied for on it.

## Confirm at the employer

For every candidate whose link is a job board (`python3 tools/checks.py link <url>` prints `board`: LinkedIn, Indeed, Glassdoor, ZipRecruiter, Wellfound and the like), look for the same requisition at the employer, cheapest first:
1. The posting's own "apply on company site" link, if it has one.
2. The company's ATS board from `target-companies.csv` (the public JSON above), matched on title, location and req number.
3. One web search: `"<exact title>" "<company>"` with `site:` the careers domain or `site:boards.greenhouse.io OR site:jobs.lever.co OR site:jobs.ashbyhq.com OR site:myworkdayjobs.com`.

Found: record it as `employer_url` (and `employer_check: found`), capture the posting text from there, and use that link for the package and the application. Not found after those steps: keep the board link, set `employer_check: not_found` (the "Is this real?" check counts it), and never guess a URL. No time left in the run: `employer_check: unchecked`.

## Always

- Never compose or guess a URL; record only links you opened.
- Dedupe within the run on (company, title) and against the tracker with `tracker.py seen`.
- A posting on several boards: keep the employer's own page.
