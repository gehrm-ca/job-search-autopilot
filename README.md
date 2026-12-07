# Job Search Autopilot

A daily job search that runs itself in Claude. After a one-hour setup conversation, Claude finds roles that fit every morning, confirms them on the employer's own site and screens out likely ghost jobs and scams, tailors a resume and cover letter for each strong match from the user's own career story (listing any asked-for skills the user doesn't claim), drafts notes to people who can help (referral first at top companies), tracks every application from email, puts recruiter replies first, follows up at each stage, preps them for every interview format, helps compare and negotiate offers, keeps the pace sustainable, fits the user's situation (visa sponsorship, a clearance, a career break, a quiet search, a career change), coaches the search each month (where it stalls, what moves that stage, one experiment at a time), and sends a short digest. Co-pilot (the user clicks Submit) or autopilot (Claude submits the strongest matches on simple employer forms, within limits; never on LinkedIn).

This repository is a Claude plugin marketplace with one plugin: [`plugins/job-search-autopilot`](plugins/job-search-autopilot). Its [README](plugins/job-search-autopilot/README.md) is the user guide.

## How it works

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/how-it-works-dark.png">
  <img alt="How a daily run works. Comes in: job-alert emails, target companies' career pages, Google Jobs and web search, recruiter and interview emails, plus the career story, numbers, voice and criteria from setup. The daily run: 1 sync your inbox, 2 find new roles, 3 check it's real, 4 score fit and access, 5 tailor and check, 6 draft notes, 7 send you a digest. You decide: reply to recruiters, send the notes, click Submit, walk in prepared, weigh offers. Tomorrow starts from today: follow-ups by stage, a weekly pace check, a monthly look at what's working, and your edits become style rules." src="docs/img/how-it-works-light.png">
</picture>

### One role, start to finish

```mermaid
flowchart TD
    found(["A new role is found"]) --> real{{"Is this real?"}}
    real -->|possible scam| aside["Set aside, named once in the digest"]
    real -->|looks real| score{{"Fit, and who you know there"}}
    score -->|below your bar| watch["Kept as Found, not proposed"]
    score -->|shortlisted| pkg["Tailored package, every check passes"]
    pkg -->|top company, someone to refer you| hold["Referral ask drafted, a short hold"]
    hold --> apply
    pkg --> apply["You apply on the employer's own site"]
    apply --> wait{{"An answer?"}}
    wait -->|quiet for a week| nudge["A nudge drafted"]
    nudge --> wait
    wait -->|quiet for five weeks| ghost["Closed as ghosted"]
    wait -->|a recruiter writes| reply["Reply drafted, first in the digest"]
    reply --> rounds["Interviews: a prep guide each round, a check-in when it goes quiet"]
    rounds -->|an offer| offer["Offers compared side by side, a counter drafted"]
    rounds -->|a no| feedback["An optional note asking for feedback"]
```

### What you see each morning

The digest arrives by email, Telegram or phone notification, and the dashboard (a single offline page in your folder) shows the same day at a glance. Sample data:

<img alt="The dashboard's Today view with sample data: four roles worth applying to, each with fit, who you know there and its tailored package, plus this week's numbers and upcoming interviews." src="guide/dashboard-crop.png" width="820">

## Install

You need a paid Claude plan and the Claude desktop app.

1. In Claude, open **Customize** in the sidebar, then **Plugins**.
2. Choose **Add marketplace** and enter `gehrm-ca/job-search-autopilot`.
3. Install **Job Search Autopilot** from it.
4. Make an empty folder for the search (for example `Documents/Job Search`), start a new task, connect the folder (the **+** menu, then **Add folder**) and say **"set up my job search"**.

New versions: click **Update** on the marketplace in Customize > Plugins. Your job-search folder is never touched by an update; the next "continue setup" adds anything new without overwriting your files.

No marketplace? Each [release](https://github.com/gehrm-ca/job-search-autopilot/releases) has `job-search-autopilot.zip` (upload it with **Add > Upload plugin**) and a printable setup guide.

In Claude Code: `/plugin install job-search-autopilot --marketplace gehrm-ca/job-search-autopilot`.

## What's in the repo

| Path | What it is |
|---|---|
| `.claude-plugin/marketplace.json` | The marketplace listing |
| `plugins/job-search-autopilot/` | The plugin: skills (setup, daily-run, tailor, apply, outreach, interview-prep, offer, dashboard, review, feedback) and the workspace template with its Python tools |
| `tests/` | The release test set: a made-up person, seven sample postings (including a likely ghost job and a scam), a clean and a deliberately broken package, and the automated tests |
| `RELEASE-EVAL.md` | The end-to-end check Claude runs on the test set before a release |
| `scripts/` | Build the zip, check versions, make a test sandbox, and the privacy scrub |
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
