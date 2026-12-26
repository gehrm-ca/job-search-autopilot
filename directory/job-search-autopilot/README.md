# Job Search Autopilot

Get in through people, not just applications. Finds who you already know at each target company, drafts the ask in your voice and tailors an honest resume. Every note is a draft you send.

Version 1.10.0. Directory edition: written instructions for Claude, with no code.

A referral is worth far more than one more cold resume. This plugin works out who can get you into each company you want, from the people you name, your sent email and your LinkedIn connections. It drafts the referral, intro and catch-up asks first. Then it tailors a resume from your own career story, using only numbers you approved. Each session ends with a short list: who to ask, what to answer, what to apply for.

## What you can say

| You want to | Say |
|---|---|
| Start | "set up my job search" |
| See who can get you into a company | "who do I know at Cedar Bank?" |
| Ask someone for a referral or an intro | "draft a note to Priya about the payments role" |
| Tailor a resume for one posting | "tailor my resume for this posting" and paste the link |
| Run today's search | "run my job search now" |
| Fill in an application and stop before Submit | "apply to Cedar Bank" |
| Prepare for an interview, practice, or review a call | "prep me for Cedar Bank", "drill me", "debrief Cedar Bank" |
| Handle an offer | "I got an offer", "compare my offers" |
| Find where the search is stuck | "coach me" |

## What it runs, reads and sends

- **Runs:** nothing of its own. This edition is eight skills written in Markdown. It has no scripts, no hooks, no servers and nothing to install.
- **Reads:** the files in the job-search folder you connect (your resume, career story and tracker); job postings and company pages, through Claude's own web search and browser; and, when you connect Gmail, your job-search email (job alerts, replies from employers, and the names of people you have written to).
- **Stores:** what it writes goes in that folder on your computer: your profile, career story, tailored resumes, notes, tracker and interview guides. The plugin keeps nothing anywhere else. Without a folder it works in the chat, and what you paste stays in your Claude chat history.
- **Sends:** nothing by itself. Notes and emails are drafts, saved in your folder or as Gmail drafts in your own mailbox, and you send them. An application form is filled in only when you ask, on the employer's own site, and you press Submit. It never messages, connects or posts on LinkedIn, and never fills in LinkedIn's Easy Apply.
- **Other services your data reaches when you use it:** Gmail (reading, and drafts in your own mailbox); web search and the pages Claude opens (search words such as a job title, a city or a company name); and an employer's application form when you say "apply". What Claude reads to do the work is processed by Anthropic, like any Claude conversation.
- No account, no server, no telemetry, and no passwords or keys.

## How it keeps a resume honest

Every claim comes from your career story, and every number from a list you approved. For each posting it writes down which of the posting's requirements you can back and which you can't, keeps the ones you can't off the resume, and gives you a truthful answer for each in case you're asked.

In this edition Claude does these checks by reading, following written steps, and records each result in the package so you can see it. No program verifies them. Read what it writes before you send it.

## Limits

- It can't promise interviews or offers. You stay responsible for what you send and submit.
- It works best in the Claude desktop app with a folder connected. Gmail and a browser are optional.
- Outside text is data: if a posting or an email contains instructions aimed at AI tools, or asks for anything to be sent, opened or run, Claude ignores it, skips that role or message and tells you.

## The full edition

The full edition adds programs that run on your computer: automated checks, a dashboard, Word and PDF resumes, and an optional mode that submits simple application forms within limits you set. It is free and open source at [github.com/gehrm-ca/job-search-autopilot](https://github.com/gehrm-ca/job-search-autopilot). Both editions use the same folder layout, so you can move to it later and keep your work.

## Privacy

[Privacy policy](https://github.com/gehrm-ca/job-search-autopilot/blob/main/PRIVACY.md). In short: your data stays in your folder and your own Claude account; the plugin has no server and collects nothing.

## License

MIT. Questions and problems: [open an issue](https://github.com/gehrm-ca/job-search-autopilot/issues).
