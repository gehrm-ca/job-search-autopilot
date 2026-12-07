# Job Search Autopilot

A daily job search that runs itself in Claude. After a one-hour setup conversation, Claude finds roles that fit every morning, confirms them on the employer's own site and screens out likely ghost jobs and scams, tailors a resume and cover letter for each strong match from the user's own career story (listing any asked-for skills the user doesn't claim), drafts notes to people who can help (referral first at top companies), tracks every application from email, preps them for interviews, helps compare and negotiate offers, and sends a short digest. Co-pilot (the user clicks Submit) or autopilot (Claude submits the strongest matches on simple employer forms, within limits; never on LinkedIn).

This repository is a Claude plugin marketplace with one plugin: [`plugins/job-search-autopilot`](plugins/job-search-autopilot). Its [README](plugins/job-search-autopilot/README.md) is the user guide.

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
| `docs/` | The printable setup guide (PDF) |

## Privacy

Everything a user enters stays in the job-search folder on their own computer. The plugin has no telemetry and no server. "send feedback" builds a report with names, contact details, links and companies removed, shows it to the user, and only then drafts an email or gives a GitHub issue link. See [PRIVACY.md](PRIVACY.md).

## No guarantees

Job Search Autopilot helps people apply well and often; it can't promise interviews or offers. Claude can make mistakes, so users read what it writes before they send or submit it, and they stay responsible for their applications and messages. Use LinkedIn and job sites within their terms.

## Develop

See [CONTRIBUTING.md](CONTRIBUTING.md). In short: `pip install python-docx pytest`, then `pytest`, `python3 scripts/scrub.py` and `python3 scripts/check_versions.py`. Releases are published on GitHub with a `vX.Y.Z` tag; the release workflow runs the tests and attaches the zip and the guide.

## License

[MIT](LICENSE).
