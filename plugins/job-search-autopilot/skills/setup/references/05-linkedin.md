# Phase 5: LinkedIn (about 15 minutes, plus a download that arrives later)

Goal: a profile recruiters find for the right titles, job alerts flowing into Gmail for the daily run, and a map of who can get them into each target company.

Ground rule: Claude only reads LinkedIn and drafts text. It never posts, sends messages, connects, follows or edits the profile itself unless the user explicitly asks for that one action. LinkedIn restricts accounts that look automated, so every LinkedIn read stays slow and within the run's page budget.

## 1. Profile review

Get the profile: their LinkedIn PDF (inbox), or with their permission open their profile in the browser and read it. Then draft, paste-ready:
- **Headline** (up to 220 characters): the target title family, two domains, one proof point in plain words. Not "Open to work" (the green banner says that).
- **About**: the first two lines carry it (they show before "see more"); then 3 short paragraphs in their voice; end with what they're looking for.
- **Top skills**: the 5 to pin, using the words their target postings use.
- **Featured**: one or two items worth adding, if they have any (a case study, a talk, a launch).
- **Keyword gap**: compare their profile with three real postings from their tier-1 companies; list up to five terms the postings use that the profile lacks and that the corpus supports.

They paste the edits in themselves (or ask Claude to, one field at a time, in the browser).

**Open to Work:** recommend "Recruiters only" visibility with their exact target titles and locations.

## 2. Job alerts into Gmail

The daily run reads job-alert emails rather than loading LinkedIn search pages. Build 3 to 6 saved searches from the search terms in `criteria.md` (one per lane and location style). For each, give a link they can open, built only from LinkedIn's public search parameters, for example:

`https://www.linkedin.com/jobs/search/?keywords=%22senior%20product%20manager%22%20OR%20%22group%20product%20manager%22&location=United%20States&f_WT=2&f_TPR=r86400`

(`f_WT`: 1 on-site, 2 remote, 3 hybrid; `f_TPR=r86400`: past 24 hours; `f_E`: 4 mid-senior, 5 director.) They open each link, check the results look right, and switch on the job alert (daily, email). Suggest the same on one or two other boards they like (Indeed, Built In, Wellfound, Otta), each sending to the same Gmail.

If Gmail is not connected, say the daily run will rely on career pages and web search until it is.

## 3. Connections

Their own network is the biggest lever: roles where someone inside knows them get answers far more often than cold applications.

**Since December 20, 2026, LinkedIn's export has names only.** It leaves out each connection's company, title and email; names, profile links and connection dates stay. Ask for it anyway: names still feed the network map, and sent email, the "who's where" question and company People pages fill in companies (the outreach skill's `references/network-map.md`). If the user kept a full export from before that date, use that file instead: it still has companies.

1. On LinkedIn: Settings and Privacy, then Data privacy, then "Get a copy of your data". Choose "Want something in particular?", tick **Connections** only, and request the archive. LinkedIn emails a download link, usually within minutes (a larger archive can take a day or two).
2. When it arrives, they download it and drop `Connections.csv` into `inbox/`, then say "process my inbox".
3. Claude runs `python3 tools/match_connections.py`. It keeps only people at target companies (and at companies already in the tracker), drops email addresses, and writes `data/linkedin-matches.csv`. Show the count by company. The tool moves the full export to `data/private/Connections-<date>.csv` and keeps it: tell the user not to delete it. A names-only export (any taken since December 20, 2026) is explained, not matched; then ask who works where at the top companies.
4. Ask about the strongest ties at the top companies: "How do you know <name>?" Record close ties in `data/contacts.csv` (`tie`: close / acquaintance / stranger; `how_we_know`).

Don't wait for the download to finish setup; mark this step pending and move on.

## 3b. The network map (about 5 minutes)

The map puts every source of people together and finds the best way into each target company: the outreach skill's `references/network-map.md`. With Gmail connected, scan sent mail as that reference says (read-only, names and domains only), then `python3 tools/paths.py build`, the tie pass (`python3 tools/paths.py people --tier 1`: "who here do you know well?", recorded with `paths.py tie`), and `python3 tools/paths.py coverage --tier 1`. Say the result in one line ("You have a way in at 4 of your 6 top companies; 3 are people you know well") and the gaps with their first suggestion (`paths.py gaps --tier 1`). It works with whatever is there today; rebuild when the export arrives.

## 4. Hiring posts (optional)

Ask ("Hiring posts"): "Yes, scan them each run" / "Not now (Recommended to start)". Hiring managers often announce roles in their own posts before or alongside the listing; replying to the author is one of the warmest ways in. Scanning needs a browser signed in to LinkedIn while the run happens. Set `sources.linkedin_hiring_posts`.

## 5. Write

Set `setup.linkedin` to true (the connections step may still be pending; note it in the dashboard summary).
