# Where to look, and what to read in email

The search is done when there are about three times as many candidates as the session will package; quality beats volume. For every candidate, record the company, the exact title, the direct link to the single posting, where it was found, the location and work model, pay if posted, the date posted, and the full posting text.

**Where to apply, best first:** the employer's own careers site or job board; a search result's "apply on the employer's site" link; other job boards; LinkedIn last. A job-board or LinkedIn listing is a lead: confirm it at the employer (below) before scoring it.

## 1. Email since the last session (only when Gmail is connected)

Read-only. Search since the date in `last_run`.

- **Job alerts** the user set up (from LinkedIn, Indeed, Glassdoor, Google, Built In, Wellfound and similar). An alert card is a lead, not a posting: open the employer's own posting and capture the full text there.
- **Recruiters and hiring managers who wrote first** about a named role. That is `inbound`, the strongest access there is. Run "Is this real?" on the whole message, including who it is from and where a reply would go, before counting it. A possible scam is not a lead: name it once to the user, tell them not to reply with personal details, and never log it as an application.
- **What happened to applications:** receipts ("thank you for applying"), invitations to a call or an interview, requests for times or documents, rejections, offers. Open each thread in full before recording anything; never record a rejection, an interview or an offer from a preview line. Take the company, the exact title and the requisition number from the message itself.

| Evidence | Tracker status |
|---|---|
| A receipt, or an agency saying it submitted them | Applied |
| A first call is invited, scheduled or held | Screening |
| A case, take-home, panel or interview round is scheduled | Interviewing |
| A final round or "last step" | Final round |
| An offer, spoken or written | Offer |
| A rejection | Rejected |
| The role was cancelled or filled | Closed |
| They withdrew | Withdrawn |

A status only moves forward, and a closed outcome wins. A reschedule keeps the status; put the new time in `next_step`.

**Messages waiting for a reply.** When an employer's message asks the user for something (times for a call, an answer, a document, a pay expectation, a yes to a next step) and their sent mail shows no reply, set the row's `reply_due` to the date and draft the reply. These lead the summary: answering within a day is one of the few things a candidate controls.

Skip newsletters, course marketing, surveys, "complete your profile" nudges, gig and AI-training platforms, and anything that charges to apply or to be introduced.

## 2. Target companies' careers pages

For each company in `profile/target-companies.csv`, tier 1 first, read its careers page or job board on the web (in a browser when the page needs one). Many boards run on Greenhouse, Lever or Ashby and publish a public list of their postings; use that list when the page itself won't load. Keep a title only if it matches a lane in the user's criteria and is inside the age limit in the scoring reference (a role at a company where they know someone is kept whatever its age). If a page is blocked, try once more with a browser, then note it and move on.

## 3. Web search

At most three searches a session, rotating through the lanes: the title, the location or "remote", and the current month and year; or the title with the names of the common job-board hosts. Open each promising result. Keep only pages that show one posting with a date inside that limit.

## 4. LinkedIn

Claude doesn't open LinkedIn in this edition. When a lead exists only as a LinkedIn link, search for the same title on the employer's careers site. When the user wants roles from LinkedIn, they turn on LinkedIn's job alerts by email, and step 1 reads them.

## Confirm at the employer

For every candidate whose link is a job board, look for the same posting at the employer, cheapest first: the posting's own "apply on company site" link; the company's careers page from `profile/target-companies.csv`, matched on title, location and requisition number; one web search for the exact title and the company name. Found: record it as `employer_url`, capture the text there and use that link from then on. Not found: keep the board link and record `not_found` (the "Is this real?" read counts it).

## Always

- Never compose or guess a link. Record only links that were opened.
- One row per role: check the tracker for the company and title before adding anything.
- A posting on several boards: keep the employer's own page.
