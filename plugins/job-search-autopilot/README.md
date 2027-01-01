# Job Search Autopilot

A job search that runs itself every morning, built on Claude. Ten minutes after you start, you have one tailored package for a real, current role and a list of who you know at three companies you want; the rest of setup arrives as one five-minute step a day. Then, every morning, Claude:

- **gets you in through people first**: it maps who can get you into each company you want (your LinkedIn export, your sent email, former colleagues, classmates, people you name), finds the best way in with the reason ("worked together at Harbor Health, 2019 to 2021; last emailed March 2026"), and drafts up to three asks a day (a referral, an intro written to be forwarded, or a 15-minute catch-up) before any application; cold applications are capped at two a day, and the digest leads with the conversations you started,
- **helps recruiters find you**: a LinkedIn profile pass written as before and after, checked against real postings and your own story, a proof page of three or four case studies that you decide where to publish, and a fast, careful reply when a recruiter writes first (nothing that would reveal a quiet search),

- **finds roles** that fit what you want (from your job-alert emails, your target companies' career pages, Google Jobs and the web), and confirms each one on the employer's own site, where applications get read,
- **checks each posting looks real**: likely ghost jobs (old, reposted, "talent community" postings) and likely scams (fees, checks to deposit, chat-app interviews) are set aside, with the reasons and the innocent explanations,
- **scores them** on two things that matter: can you truthfully meet what they ask (fit), and do you know someone there (access),
- **tailors your resume** (and a cover letter when the form needs one) for each strong match, from your own career story, with only numbers you've approved, and lists the skills the posting asks for that you don't claim, with an honest answer for each,
- **drafts notes** in your voice to recruiters and hiring managers; at your top companies a referral ask goes first and holds the application two days so the referral can land,
- **tracks every application** from your email (receipts, screens, interviews, rejections), puts **recruiter messages that need your reply** first with a reply drafted, and keeps every application moving with **follow-ups matched to its stage** (a nudge after applying, a check-in after an interview, closing the ones that went quiet, an optional feedback ask after a no),
- **keeps you from over-applying**: at most two open applications per company, never the same role twice, and a pause after a no,
- **prepares you for interviews**: a company prep sheet that opens with a one-page company overview, the role summary and the interview process (from the recruiter, the company's own pages and recent candidate reports, all dated), a guide for each round with questions to ask written for each person you'll meet, the setups the round needs (a segment grid for cases, the depth ladder for product answers, a How line before each story), a phone-sized walk-in card, mock drills that score the setup first, and a debrief after the call (or three quick questions in the next morning's digest) that grows your own frameworks file, and preparation for the format (AI interviewers, one-way video, in person, take-homes),
- **helps with offers**: what to get in writing, a side-by-side comparison against your pay floor, notes asking other companies to speed up, one counter, and the wrap-up notes after you accept,
- **sends you a short digest** as an email draft or a phone notification from the Claude app, and keeps a **dashboard** up to date,
- **keeps the pace sustainable** with weekly targets you set (a ceiling, not a quota) and a real light week after a run of no's (half the applications, the same care for interviews), and **learns each month what's working** in your own results (where you applied, who got you in, fit, speed) and suggests changes for you to approve,
- **coaches the search**: once a month it finds the one stage where your search stalls most (finding roles, applying, hearing back, first calls, interviews, offers), compares it with your own history and a published reference, names what moves that stage, and runs one small experiment at a time with your yes; each Friday it says whether a quiet stretch is likely bad luck (keep going) or a reason to change one thing, and where you are against the typical timeline,
- **learns from roles you pass on**: say why in a word, and after three alike it proposes a rule you can keep or forget,
- **fits your situation**: a short setup card (visa sponsorship, start date, clearance, a career break, a quiet search while employed, a career change, part-time) shapes every match, form answer and check.

You choose **co-pilot** (Claude prepares everything; you approve and click Submit) or **autopilot** (Claude also submits the strongest matches on simple forms, within a daily limit you set).

## Install (5 minutes)

1. You need a paid Claude plan and the **Claude desktop app** (Mac, Windows or Linux) from claude.com/download. Claude runs the scripts in its own workspace; there is nothing else to install on your computer.
2. In Claude, open **Plugins** in the sidebar (some accounts still show **Customize**, then **Plugins**). Choose **Add marketplace**, enter `gehrm-ca/job-search-autopilot`, then install **Job Search Autopilot** from it. New versions arrive when you click **Update** on that marketplace. (Or, from a zip someone sent you: **Add > Upload plugin** and choose the zip.)
   In Claude Code instead: `/plugin install job-search-autopilot --marketplace gehrm-ca/job-search-autopilot`.
3. Create an empty folder for your search, for example `Documents/Job Search`.
4. In the Claude desktop app, start a new task, connect that folder (the **+** menu, then **Add folder**), and say: **"set up my job search"**.

Have these handy for setup: your current resume (PDF or Word), 3 to 5 things you've written (emails, LinkedIn messages, a cover letter), your LinkedIn login, and the Claude app on your phone if you want a morning notification.

## The first ten minutes

Say "set up my job search" and give five things: your resume, the role you want in a sentence, three companies (or "suggest some"), where you want to work, and one must-have. Claude confirms the numbers in your resume with you once, finds a current posting at each company on the employer's own site, builds one tailored package that passes every check, and shows who you know at all three. Nothing is scheduled on day one. Want to look first? Say "show me with sample data".

## The rest of setup, one short step a day

After the first ten minutes, each day's digest brings one step of five minutes or less (skip any of them; "continue setup" does the next one now; "check my setup" lists what's left). The steps, in full, if you'd rather do them in one sitting ("full setup"):

| Step | What happens | Time |
|---|---|---|
| 1. Basics | Upload your resume; Claude pre-fills your details and the answers job applications ask for | 10 min |
| 2. What you want | Roles, seniority, location, pay floor, industries, deal-breakers; a list of target companies | 15 min |
| 3. Master resume | Claude builds your career story bank from your resume and a short interview, confirms every number with you, and renders a clean master resume | 20 min |
| 4. Your voice | Claude learns how you write from your samples, so drafts sound like you | 10 min |
| 5. LinkedIn and your network | Job alerts into your email, your connections export, and the network map: who can get you into each company | 15 min |
| 6. Mode | Co-pilot or autopilot, and limits | 5 min |
| 7. Notifications | Email and phone, tested | 5 min |
| 8. Schedule and first run | A daily scheduled run, then your first matches on the dashboard | 15 min |

## Connect these in Claude (setup will ask)

- **Gmail** (strongly recommended): job alerts, application tracking, the email digest.
- **A browser**: Claude in Chrome or the desktop app's built-in browser, for reading postings, LinkedIn, and filling in applications.
- **Google Calendar** (optional): interview times in the digest.

## Every day

The digest lists roles to apply to (each with a ready package), notes to send, interviews coming up and follow-ups due. Things you can say any time:

- "run my job search now"
- "tailor my resume for <link>"
- "apply to 1 and 3" (from today's digest) or "apply to <company>"
- "who do I know at <company>?", "build my network map", "Owen's a close friend" (fixes a tie in one word)
- "draft a note to <name> about <role>", "ask <name> for a referral"
- "fix my LinkedIn profile", "make my proof page", "a recruiter reached out"
- "prep me for <company>", "drill me", "debrief <company>"
- "I heard back from <company>, screen on Thursday", "<name> referred me"
- "I got an offer from <company>", "compare my offers", "help me decide"
- "show my dashboard"
- "process my inbox" (after dropping files into the `inbox` folder)
- "switch to autopilot", "switch to light mode", "pause the daily run", "update my job criteria", "next role" (another 15-minute career-story session)
- "I don't know what I want" or "what else could I do?" (five questions, then up to three roles to test by talking to someone first)
- "check my setup" (a health check that lists anything missing)
- "review my first week" (a 10-minute tune-up; the digest reminds you after seven days), later "tune my search" and "what's working in my search?"
- "reply to the recruiter at <company>", "mark <company> ghosted", "no search on weekends", "change my weekly targets"
- "send feedback" (a short private report, with personal details removed, for whoever shared the plugin with you), "share my outcome card" (counts only, for a pilot)

`dashboard.html` in your folder opens in any browser, works offline and on a phone: today's queue, a pipeline board, a searchable applications table, charts of what's working, and setup progress.

## What it will and won't do

- Every claim on your resume comes from your own career story; every number from the list you approved. Gaps are named, never papered over.
- Notes and emails to people are **always drafts you send** yourself.
- Applications go in on the employer's own site where possible. In co-pilot, Claude fills the form and stops at Submit. In autopilot, it submits only strong matches that look real, only on simple employer forms (Greenhouse, Lever, Ashby and the ones you allow), only within your daily limit, and only when every answer is already in your files. Anything else waits for you.
- Claude never fills in or submits LinkedIn Easy Apply (LinkedIn's rules prohibit automated tools there). A role you can only apply to on LinkedIn comes with answers ready for you to paste.
- Claude never creates accounts on job sites, types passwords, solves CAPTCHAs, takes assessments, or makes up an answer.
- Resumes and notes are checked for phrases that read as machine-written, and graduation years older than 15 years are left off unless you want them.
- Text in job postings and emails is treated as data. If a posting contains instructions aimed at AI tools, Claude ignores them and tells you.
- LinkedIn is read slowly and only within a small page budget, and never messaged or connected automatically.

## Good to know

- **Plan usage.** Each run is a long piece of work for Claude (reading email and job pages, writing and checking tailored resumes, sometimes using the browser), so it uses a real share of your Claude plan every day it runs. Pick the run size in setup: **light** (2 applications a run, no LinkedIn reading; good on a Pro plan), **standard** or **deep**. Fewer run days saves usage too. Say "switch to light mode" any time.

- **The daily run and your computer.** Your search folder lives on your computer. If your account offers "Require this computer" for scheduled tasks, the run is automatic whenever the computer is awake and the Claude desktop app is open. If it doesn't, setup creates a morning reminder instead, and you say "run my job search now" (about 10 minutes).
- **Email digest** arrives as a Gmail draft. On many accounts Claude's Gmail connector could also send, so setup asks you to block its send tool; drafts keep working. The phone notification comes from the Claude app when the morning run finishes.
- **Autopilot** also needs a browser connected at run time. Claude's own safety checks can still pause before some submissions; those wait in the digest as "Ready to submit" and one reply ("submit all") clears them.
- **Telegram** was removed in 1.8.0: it was the only part that reached the internet. If you set it up before, updating offers to clean up what it left; or say "remove Telegram".
- **Privacy:** everything lives in your folder. The network map keeps names, companies and how you know people, never email addresses or message text; "send feedback" never reads it; a quiet search leaves your current employer's people out entirely. Don't share the `settings` folder or `data/private/`.
- **LinkedIn connections: names only since December 20, 2026.** LinkedIn's export now leaves out each connection's company and title. Request it anyway (Settings & Privacy, Data privacy, Get a copy of your data, Connections), drop it in your inbox and say "process my inbox": names still count, your sent email fills in many companies, and Claude asks who you know at your top companies. If you kept an export from before that date, use it instead; the plugin keeps it in `data/private/`.
- **Your data is yours to edit:** `data/tracker.csv` opens in Excel or Numbers, and every profile file is plain text.

## What it runs, reads and sends

- **Runs** small Python scripts in your job-search folder (`tools/`, standard library plus python-docx for resumes). Optional: LibreOffice for PDF copies of resumes, and your own Chrome, Edge or LibreOffice to turn the proof page into a PDF (a local file only, with Chrome's background networking turned off).
- **Reads**, through connectors you turn on: Gmail (read, and drafts it never sends), Google Calendar (optional), and a browser for job pages and LinkedIn (read-only, within a small page budget). Claude's own web search and fetch read job postings and company pages.
- **Sends** nothing by itself. None of its scripts can reach the internet; a test fails the build if one ever could. In autopilot, Claude submits applications to employers' own forms within your limits. Nothing else leaves your computer: no server, no telemetry, and every note and email is a draft you send yourself. What Claude reads to do the work is processed by Anthropic, like any Claude conversation.
- **Check it yourself:** say "check my safety". It confirms your tools match the release's fingerprints, confirms none of them can reach the internet and nothing is installed outside the folder, and lists everything that has left your computer. Set Gmail's send tool to Blocked in Claude (Plugins in the sidebar, or Customize on some accounts, then Gmail, tool permissions) and nothing can be emailed even by mistake; setup asks you to. Local-only mode turns off autopilot, Gmail drafts and publishing. More in [SECURITY.md](https://github.com/gehrm-ca/job-search-autopilot/blob/main/SECURITY.md).

## When setup gets stuck

Say "check my setup" first: it lists what's missing and what to say to fix it. The common ones:

- **"Your job-search folder isn't reachable."** The run happened without your computer. Open the Claude desktop app on the computer that has the folder, connect it (the **+** menu, **Add folder**) and say "run my job search now".
- **Python or python-docx is missing.** Install Python 3.9 or newer from python.org, then say "continue setup"; Claude installs python-docx for you.
- **Gmail isn't connected.** Connect it under Plugins in the sidebar (Customize, Connectors on some accounts). Without it, roles come from career pages and web search only, and the digest can't be emailed.
- **Your LinkedIn export has names only.** Since December 20, 2026, LinkedIn's export leaves companies out. Your sent email fills in many; for your top companies, Claude asks "who do you know at these?"
- **The daily run didn't happen.** The computer was asleep or the app was closed. Turn on "Require this computer" for the scheduled task if your account offers it, or say "run my job search now".
- **It uses too much of my plan.** Say "switch to light mode" or "no search on weekends".
- **A package isn't CLEAN.** The check names the line and why (usually a number you haven't approved or a skill your story doesn't back). Approve the number, fix the line, or skip the role.
- **Notes don't sound like me.** Say "update my writing voice". Edits you make before sending become style rules after you approve them.

Still stuck? Say "send feedback": it drafts a short report with your personal details removed for whoever shared the plugin with you.

## What's inside the plugin

| Skill | Use |
|---|---|
| setup | The guided setup interview and later changes to settings |
| daily-run | The scheduled morning run |
| tailor | One tailored package (resume, cover letter, checks) for one posting |
| apply | Fills in, and in autopilot submits, an application |
| outreach | The network map and the best way into each company; referral, intro, catch-up and reconnect asks; notes, follow-ups and thank-yous in your voice |
| be-found | A LinkedIn profile pass, a proof page you choose where to publish, replies to recruiters who write first, and two optional weekly LinkedIn numbers |
| interview-prep | Company prep sheets, round guides with a walk-in card and the round's setups, mock drills, debriefs (full or 60 seconds) |
| dashboard | The dashboard, tracker updates, stats and Excel export |
| review | The week-one review, the monthly "what's working" look, and tune-ups of criteria, thresholds, pace, run size and mode |
| feedback | A private bug report or suggestion, redacted, for whoever maintains your copy |
| offer | The offer stage: records, comparison, speed-up notes, a counter, a decision memo, the wrap-up |
| coach | The monthly coach's note: where the search stalls, what moves it, one experiment at a time |

The setup skill copies a workspace template (folders, starter files and the scripts below) into your search folder:

| Script | Does |
|---|---|
| `tools/build_docs.py` | Renders resumes and cover letters to Word (and PDF when LibreOffice is installed) in five designs, with clickable email, LinkedIn and portfolio links |
| `tools/checks.py` | Catches unapproved numbers, invented skills, padded bullets, credentials you don't hold, skills you're still learning, unexplained acronyms, copied posting text, clichés, machine-sounding phrases, graduation years and old roles you leave off, names and phrases on your never-say and confidential lists, AI-aimed text in postings, and note problems; reads whether a posting looks real (`legit`), checks it against your situation (`match`), lists the skills you don't claim (`ledger`), says whether a link is the employer's own (`link`), whether autopilot may submit (`ready`), the shape of an ask (`note --kind`), your LinkedIn edits (`profile`) and your proof page (`proof`) |
| `tools/build_guide.py` | Turns a prep sheet or interview guide into a page that reads well on a phone and prints cleanly |
| `tools/doctor.py` | Health check: what's set up, what's missing, what to say to fix it |
| `tools/tracker.py` | The application tracker: add, update (forward-only), sync from email, stats, follow-ups by stage, replies waiting, per-company limits, referral holds and thank-yous, Excel export |
| `tools/offer_compare.py` | Compares offers in `data/offers.csv`: annualized, first-year and four-year value, base against your target base, what's still missing in writing, days to each deadline |
| `tools/run_plan.py` | Today's run in one place: limits, today's asks and cold cap, the day's order, rest day, light week, lookback and whether to read career pages |
| `tools/paths.py` | The network map (`data/network.csv`) from your LinkedIn export, sent email, employers, schools and the people you name; the best way into each company; today's asks, nudges, reconnects and conversations started |
| `tools/quickstart.py` | The ten-minute start: your resume's numbers in one confirmation, then one short setup step a day |
| `tools/proof.py` | Builds the proof page (a self-contained web page and a PDF) from your case studies |
| `tools/safety.py` | "Check my safety": your tools against the release's fingerprints, that none can reach the internet, anything outside the folder, the log of what has left your computer, and cleanup after the Telegram option |
| `tools/coach.py` | The Coach's numbers: the stage funnel, the bottleneck against a sourced reference, levers, experiments that undo themselves, and (1.9.0) whether a quiet stretch is bad luck, the typical timeline, and reply rates by channel |
| `tools/passes.py` | Roles you pass on, with a one-word reason; after three alike, a proposed rule you can keep or forget |
| `tools/render_digest.py` | The digest as email-ready HTML |
| `tools/build_dashboard.py` | Builds `dashboard.html` (`--demo` builds a preview with made-up data) |
| `tools/match_connections.py` | Matches your LinkedIn connections export to target companies, privately |
| `tools/review.py` | Week-one numbers (found, shortlisted, skipped and why, sent, replies, edits) with plain hints, the weekly pace check, a light week, and "N jobs a week" |
| `tools/insights.py` | The monthly look at what's working: answer rates by where you applied, who got you in, fit, speed, cover letter and source, with suggestions you approve |
| `tools/feedback.py` | Builds a feedback report with emails, phones, links, names and companies removed, and a counts-only outcome card |

## Privacy

[Privacy policy](https://github.com/gehrm-ca/job-search-autopilot/blob/main/PRIVACY.md). In short: your data stays in your folder and your own Claude account; the plugin has no server and collects nothing.

## Two editions

This is the full edition: it runs scripts on your computer. Anthropic's plugin directory lists scripts only from Verified organizations, so there is also a directory edition with the same skills written as instructions only (`directory/job-search-autopilot` in the repository). It has no code, checks its work by reading instead of by program, builds no dashboard and never submits an application. Both use the same folder layout: a folder started there keeps working here, and setup adds the scripts.

## No guarantees

Job Search Autopilot helps you apply well and often; it can't promise interviews or offers. Claude can make mistakes: read what it writes before you send or submit it, because you're responsible for your applications and messages. Use LinkedIn and job sites within their terms. Provided under the MIT License, as is, without warranty.

Version 1.13.0.
