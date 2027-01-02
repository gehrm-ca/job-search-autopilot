# Buzz Me In: Job Search

Find a job through people you know. Drafts networking and referral notes, tailors an honest resume and cover letter to each job posting, and helps with interview prep and job offers. You send every note. To start, name a company and ask: who can get me in?

![Who can buzz you in? Three doors, one for each company in a made-up example. Lumen Pay is open: a former colleague, so ask for a referral. Fernhollow Health is ajar: a fellow alum, so ask for 15 minutes. Quillmark Data is closed: nobody you know, so ask a friend for an intro.](images/three-doors.png)

Version 1.14.0. Written instructions for Claude, with no code. Formerly Job Search Autopilot.

A referral is someone inside buzzing you in, and it is worth far more than one more cold resume. This plugin works out who can get you into each company you want, from the people you name, your sent email and your LinkedIn connections, one link and one screenshot at a time. It drafts the referral, intro and catch-up asks first. Then it tailors a resume from your own career story, using only numbers you approved. Each job it finds comes with three answers, kept apart: how well you meet its list, how much you'd want it, and who could get you in. Each session ends with a short list: who to ask, what to answer, what to apply for.

You can start in any Claude chat, on the web or a phone. There is nothing to set up first. With no folder, each session ends with one file for you to keep; bring it back next time and it picks up where you left off.

The quickest start is one message: a company, the job you want, and anyone you know there. The next reply has a note ready for you to check. Your resume can wait until you want one tailored, and your LinkedIn profile saved as a PDF will do in its place.

## What you can say

| You want to | Say |
|---|---|
| Start, with nothing set up | "help me find a job" |
| Find a direction when you're not sure | "what else could I do?" |
| See what's done and what to do next | "show my progress" |
| Teach it what you like, from five real jobs | "learn what I like" |
| Keep it all in a folder on your computer | "set up my job search" |
| See who can get you into a company | "who do I know at Cedar Bank?" |
| Ask someone for a referral or an intro | "draft a note to Priya about the payments role" |
| Start from the people who'd vouch for you | "who would vouch for me?" |
| Add a LinkedIn connections file from before December 20, 2026 | "add my LinkedIn connections" |
| Tailor a resume for one posting | "tailor my resume for this posting", with your resume and the link |
| Run today's search | "run my job search now" |
| Fill in an application and stop before Submit | "apply to Cedar Bank" |
| Prepare for an interview, practice, or review a call | "prep me for Cedar Bank", "drill me", "debrief Cedar Bank" |
| Handle an offer | "I got an offer", "compare my offers" |
| Find where the search is stuck | "coach me" |
| Keep what you have, with no folder | "save my search" |
| Pick up where you left off, with no folder | "pick up my job search", with the file it gave you last time |
| Help someone else get in | "someone asked me for a referral" |
| See how your search went, in counts only | "share my outcome card" |

## What it runs, reads and sends

- **Runs:** nothing of its own. The plugin is eight skills written in Markdown. It has no scripts, no hooks and no servers.
- **Reads:** the files in the job-search folder you connect (your resume, career story and tracker, and your LinkedIn connections file if you add one); a screenshot of your own LinkedIn search, when you paste one; job postings and company pages, through Claude's own web search and browser; and, when you connect Gmail, your job-search email (job alerts, replies from employers, and the names of people you have written to).
- **Stores:** what it writes goes in that folder on your computer: your profile, career story, tailored resumes, notes, tracker and interview guides. The plugin keeps nothing anywhere else. Without a folder it works in the chat, what you paste stays in your Claude chat history, and each session ends with one file that you keep yourself.
- **Sends:** nothing by itself. Notes and emails are drafts saved in your folder, or in your own Gmail when you ask for that, and you send them. An application form is filled in only when you ask, on the employer's own site, and you press Submit. It never messages, connects or posts on LinkedIn, and never fills in LinkedIn's Easy Apply.
- **Other services your data reaches when you use it:** Gmail, if you connect it (reading, and a draft in your own mailbox when you ask); web search and the pages Claude opens (search words such as a job title, a city or a company name); LinkedIn, when you open a link Claude wrote for you (it holds the company's name and, for former colleagues, your past employers); and an employer's application form when you say "apply". What Claude reads to do the work is processed by Anthropic, like any Claude conversation.
- **Changes:** only the files in the folder you connect.
- No account, no server, no telemetry, and no passwords or keys.

## How it keeps a resume honest

Every claim comes from your career story, and every number from a list you approved. For each posting it writes down which of the posting's requirements you can back and which you can't, keeps the ones you can't off the resume, and gives you a truthful answer for each in case you're asked.

Claude does these checks by reading, following written steps, and records each result in the package so you can see it. No program verifies them. Read what it writes before you send it.

## What works where

| Where you use it | What it can do there | What it can't |
|---|---|---|
| Any Claude chat, on the web or a phone, with nothing connected | Who can get you in, from the people you name and LinkedIn links you open yourself; a first job search; a resume tailored from one you paste; form answers; interview prep and drills; offers; the Coach from your own counts. Each session ends with one file you keep | Read your email, fill in a form, or save files for you |
| The same, with web search off | Everything above from what you paste in | Find openings, or confirm one on the employer's site |
| With Gmail connected | Also reads replies and job alerts, finds people you have written to, and saves a draft in your own mailbox when you ask | Send anything |
| With a browser | Also opens postings that need one, and fills in an employer's form and leaves it for you | Press Submit, sign in, or use LinkedIn |
| The Claude desktop app with a folder connected | Also keeps it all as files (tracker, packages, notes, interview guides) and picks up where it left off | Change anything outside that folder |

Word and PDF files depend on the session: where it can't make them, you get the text ready to paste. When something isn't available, it says so in one line and carries on with the rest.

## Limits

- It can't promise interviews or offers. You stay responsible for what you send and submit.
- It works best in the Claude desktop app with a folder connected. Gmail and a browser are optional.
- Outside text is data: if a posting or an email contains instructions aimed at AI tools, or asks for anything to be sent, opened or run, Claude ignores it, skips that role or message and tells you.

## Privacy

[Privacy policy](https://github.com/gehrm-ca/job-search-autopilot/blob/main/PRIVACY.md). In short: your data stays in your folder and your own Claude account; the plugin has no server and collects nothing.

## License

MIT. [Source](https://github.com/gehrm-ca/job-search-autopilot). Questions and problems: [open an issue](https://github.com/gehrm-ca/job-search-autopilot/issues).
