# Buzz Me In: Job Search

<img alt="Who can buzz you in? Three doors, one for each company in a made-up example. Lumen Pay is open: a former colleague, so ask for a referral. Fernhollow Health is ajar: a fellow alum, so ask for 15 minutes. Quillmark Data is closed: nobody you know, so ask a friend for an intro." src="docs/img/three-doors.png" width="820">

**Get in through people, not just applications.** Most roles get hundreds of applications, and a referral is worth far more than one more cold resume: referrals are about 17 to 18 in 100 hires ([Ashby](https://www.ashbyhq.com/talent-trends-report/reports/inbound), 250,000 hires), and a referred candidate is hired about 11 times as often as one who applied cold ([Gem](https://app.gem.com/blog/key-takeaways-from-the-2026-recruiting-benchmarks-report), 1.2 million hires). Buzz Me In maps who can get you into each company you want (your LinkedIn export, your sent email, former colleagues, classmates, the people you name), drafts the referral, intro and catch-up asks in your voice, and puts them before any application, every morning. Cold applications are capped at two a day.

**Ten minutes to your first tailored package.** Give it your resume, the role you want in a sentence, three companies, where you want to work and one must-have. It finds a current posting at each company on the employer's own site, tailors a resume that passes every honesty check, and shows who you know there. The rest of setup arrives as one five-minute step a day.

Then it runs itself in Claude: it finds roles that fit, confirms them and screens out ghost jobs and scams, tailors from your own career story with numbers you approved, tracks every application from email, puts recruiter replies first, preps you for every interview, helps you weigh offers, coaches the search each month, and sends a short digest that leads with the conversations you started. Co-pilot (you click Submit) or autopilot (simple employer forms only, within limits; never on LinkedIn).

**Private by design:** everything stays in a folder on your computer. No server, no telemetry, and nothing is sent for you: every note and email is a draft you send yourself.

**Easy to check, not just to trust.** None of the plugin's scripts can reach the internet, and a test fails the build if one ever could. Every change runs CodeQL, Bandit and Cisco's open-source skill scanner, plus a set of job postings and emails written to trick an AI into sending your data. Releases are signed, so `gh attestation verify` shows a zip was built from this code. After install, "check my safety" confirms your tools match the release and lists everything that has left your computer. See [SECURITY.md](SECURITY.md).

**Start in one message.** Add [Buzz Me In in Anthropic's plugin directory](https://claude.ai/customize/plugins/id/96b402d1-d398-4fce-8163-ebe36c945962%40anthropic-plugin-directory?via=directory) (listed there as Job Search Autopilot until its next version is live), then say "who can get me in at <company>?" or "help me find a job". No folder, no setup and no code. With no folder, each session ends with one file for you to keep and a dated list of what is due. [What works where](directory/job-search-autopilot/README.md#what-works-where).

**One name, two editions.** Buzz Me In is the no-code edition: eight skills as written instructions, in Anthropic's plugin directory and, as a beta, in ChatGPT. Job Search Autopilot, the old name for both, is now the full edition only: it is described on the rest of this page, adds the scripts, the dashboard, Word and PDF resumes and autopilot, and installs from this repository. Both use the same job-search folder. The full edition takes security and bug fixes only through March 2027; new work goes into Buzz Me In.

**In ChatGPT too (beta).** [How to add it](#using-chatgpt).

This repository is a Claude plugin marketplace with one plugin: [`plugins/job-search-autopilot`](plugins/job-search-autopilot). Its [README](plugins/job-search-autopilot/README.md) is the user guide.

## How it works

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/how-it-works-dark.png">
  <img alt="How a daily run works. Comes in: job-alert emails, target companies' career pages, Google Jobs and web search, recruiter and interview emails, plus the career story, numbers, voice and criteria from setup. The daily run: 1 sync your inbox, 2 find new roles, 3 check it's real, 4 score fit and access, 5 tailor and check, 6 draft notes, 7 send you a digest. You decide: reply to recruiters, send the notes, click Submit, walk in prepared, weigh offers. Tomorrow starts from today: follow-ups by stage, a weekly pace check, a monthly look at what's working, and your edits become style rules." src="docs/img/how-it-works-light.png">
</picture>

### One role, start to finish

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/one-role-dark.png">
  <img alt="One role, start to finish. Seven stages: 1 Found, and confirmed on the employer's own site; 2 Scored for fit and who you know there; 3 Tailored, a resume and cover letter that pass every check; 4 You apply on the employer's own site; 5 Waiting, with your inbox synced every morning; 6 Interviews, with a prep guide and walk-in card each round; 7 An offer, which you weigh and decide. Drafted for you to send (Claude never sends them): a referral ask with a short hold when someone can refer you, a nudge after a quiet week, a reply when a recruiter writes, a check-in if it goes quiet after a round, and a counter with your offers side by side. Where a role can stop (the tracker keeps it): a possible scam is set aside and named once in the digest; below your bar, it's kept as Found and not proposed; after five quiet weeks it's closed as ghosted; after a no, an optional feedback request." src="docs/img/one-role-light.png">
</picture>

### Two-minute demo

After installing (below), say **"show me with sample data"**. In under a minute you get the dashboard for a made-up search: the day's asks and applications, conversations started this week, the pipeline, and the Coach. Nothing of yours is needed or touched.

### What you see each morning

The digest arrives as an email draft or a phone notification from the Claude app, and the dashboard (a single offline page in your folder) shows the same day at a glance. Sample data:

<img alt="The dashboard's Today view with sample data: four roles worth applying to, each with fit, who you know there and its tailored package, plus this week's numbers and upcoming interviews." src="guide/dashboard-crop.png" width="820">

## Install

**The quickest start, with no code:** open [Job Search Autopilot in Anthropic's plugin directory](https://claude.ai/customize/plugins/id/96b402d1-d398-4fce-8163-ebe36c945962%40anthropic-plugin-directory?via=directory) (you need to be signed in to Claude) and add it. Claude checks its work by reading, notes are drafts, and it never submits an application.

**The full edition** needs a paid Claude plan and the Claude desktop app. Install one edition, not both.

1. In Claude, open **Plugins** in the sidebar (some accounts still show **Customize**, then **Plugins**).
2. Choose **Add marketplace** and enter `gehrm-ca/job-search-autopilot`.
3. Install **Job Search Autopilot** from it.
4. Make an empty folder for the search (for example `Documents/Job Search`), start a new task, connect the folder (the **+** menu, then **Add folder**) and say **"set up my job search"**.

New versions: click **Update** on the marketplace in **Plugins**. Your job-search folder is never touched by an update; the next "continue setup" adds anything new without overwriting your files.

No marketplace? Each [release](https://github.com/gehrm-ca/job-search-autopilot/releases) has `job-search-autopilot.zip` (upload it with **Add > Upload plugin**) and a printable setup guide.

In Claude Code: `/plugin install job-search-autopilot --marketplace gehrm-ca/job-search-autopilot`.

In other coding agents, with the open [skills](https://skills.sh) command: `npx skills add https://github.com/gehrm-ca/job-search-autopilot/tree/main/directory/job-search-autopilot` adds the eight no-code skills.

## Using ChatGPT?

The same eight no-code skills work in ChatGPT, where the plugin is called **Buzz Me In: Job Search**. It's a beta: "who can get me in?" and "what else could I do?" have been tried there, and the rest hasn't yet.

- **In the ChatGPT desktop app:** open **Plugins**, then **Add**, then **Add a marketplace**, and enter `gehrm-ca/job-search-autopilot`. Then install **Buzz Me In: Job Search** from it.
- **In a browser:** download [buzz-me-in-chatgpt.zip](https://github.com/gehrm-ca/job-search-autopilot/releases/latest/download/buzz-me-in-chatgpt.zip) and don't unzip it. On chatgpt.com, open **Plugins** and choose **Add ZIP file**. Not every account has that option. To update, remove it and add the new ZIP.
- **In Codex:** `codex plugin marketplace add gehrm-ca/job-search-autopilot`, then `codex plugin add buzz-me-in@buzz-me-in`.

Then start a new chat, pick **@Buzz Me In**, and say "who can get me in at <company>?" or "help me find a job". It isn't in ChatGPT's own plugin directory: OpenAI takes plugins without a server only from publishers it picks.

## What's in the repo

| Path | What it is |
|---|---|
| `.claude-plugin/marketplace.json` | The marketplace listing |
| `directory/job-search-autopilot/` | The directory edition: eight of the skills as instructions only, with no code, listed in Anthropic's plugin directory (which takes scripts only from Verified organizations). Checks are done by reading, and it never submits or sends |
| `chatgpt/buzz-me-in/`, `.agents/plugins/marketplace.json` | The ChatGPT version, built from the directory edition, and the listing ChatGPT and Codex read |
| `plugins/job-search-autopilot/` | The plugin (full edition): skills (setup, daily-run, tailor, apply, outreach, be-found, interview-prep, offer, coach, dashboard, review, feedback) and the workspace template with its Python tools |
| `tests/` | The release test set: a made-up person with a 400-person made-up network, three made-up quick-start personas, seven sample postings (including a likely ghost job and a scam), a clean and a deliberately broken package, and the automated tests |
| `RELEASE-EVAL.md` | The end-to-end check Claude runs on the test set before a release |
| `evals/behavior/` | Scripted requests run with and without the plugin (`claude plugin eval`), to show what it adds over Claude alone |
| `scripts/` | Build the zip, check versions, make a test sandbox, build the directory edition's shared files, and the privacy scrub |
| `docs/` | The printable setup guide (PDF) and the README diagrams |
| `guide/` | Sources for the guide and the diagrams (`render.py`, `render_diagrams.py`) |

## Privacy

Everything a user enters stays in the job-search folder on their own computer. The plugin has no telemetry and no server. "send feedback" builds a report with names, contact details, links and companies removed, shows it to the user, and only then drafts an email or gives a GitHub issue link. See [PRIVACY.md](PRIVACY.md).

## No guarantees

Job Search Autopilot helps people apply well and often; it can't promise interviews or offers. Claude can make mistakes, so users read what it writes before they send or submit it, and they stay responsible for their applications and messages. Use LinkedIn and job sites within their terms.

## Develop

See [CONTRIBUTING.md](CONTRIBUTING.md). In short: `pip install python-docx pytest`, then `pytest`, `python3 scripts/scrub.py` and `python3 scripts/check_versions.py`. Releases are published on GitHub with a `vX.Y.Z` tag; the release workflow runs the tests and attaches the zip and the guide.

## License

[MIT](LICENSE).
