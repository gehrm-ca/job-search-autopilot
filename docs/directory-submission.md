# Directory submission: ready answers (not submitted)

Prepared for 1.7.0, updated for 1.7.1. Submitting is the maintainer's step: it needs their Claude account in the developer portal (claude.ai/directory/manage), a connected GitHub account that can push to this repository, and acceptance of the Anthropic Software Directory Terms and Policy. The 1.7 plan was to submit after the first pilot week; since 1.7.1 (security checks, signed releases) the recommendation is to submit without waiting, and fold pilot findings into the next release.

Steps: https://claude.com/docs/plugins/submit · Checklist: https://claude.com/docs/plugins/pre-submission-checklist

## Source

| Field | Answer |
|---|---|
| What would you like to submit? | Plugin bundle |
| Repository | `gehrm-ca/job-search-autopilot` |
| Plugin path | `plugins/job-search-autopilot` |
| Branch or tag | leave empty (follows `main`), or a release tag such as `v1.7.1` |

## Data handling

| Question | Answer |
|---|---|
| Does the plugin read or store personal data? | Yes. It reads the user's resume, writing samples, job-search email (through their own Gmail connector; setup has them block its send tool, so the plugin reads and drafts only), their LinkedIn connections export, and the names and email domains of people they emailed. It stores what it writes (career story, tracker, packages, notes, interview guides, a network map without email addresses) as files in the job-search folder on the user's own computer. |
| Does it send data to services other than its declared connectors? | Only one, and only if the user sets it up: a message to the user's own Telegram bot (api.telegram.org, via `tools/notify.py`). In autopilot mode it submits applications to employers' own forms, within the user's limits. Nothing else is sent: no server, no telemetry. Every note and email is a draft the user sends. |
| How long is data kept? | Until the user deletes the job-search folder or the files in it. The plugin keeps nothing anywhere else. |
| Is it intended for people under 18? | No. |

## Compliance

- Contact email: the maintainer's address (set it in the portal; not stored in this repository).
- The four acknowledgements: read them in the portal before selecting.

## Readiness against the checklist (1.7.1)

| Check | Status |
|---|---|
| `.claude-plugin/plugin.json` in the plugin folder, name `job-search-autopilot` (lowercase, hyphens, no reserved words) | Yes |
| `description`, `author`, `version`, `license` set | Yes (MIT; `LICENSE` file in the plugin folder too) |
| README in the plugin folder, 40+ words | Yes |
| README says what the plugin runs, reads and sends | Yes ("What it runs, reads and sends") |
| No `.DS_Store`, `Thumbs.db`, `__MACOSX`; no symlinks, submodules or LFS | Yes (`__pycache__` is git-ignored) |
| Every non-image file under 256 KiB; 512 files or fewer; no PDFs, zips or other binaries in the plugin folder | Yes (the guide PDF and the zip live outside the plugin folder) |
| No hooks, MCP servers or package launchers | Yes: the skills only tell Claude to run the scripts |
| No credentials in any file | Yes: the Telegram token is typed into a local script by the user and kept in their folder |
| `claude plugin validate .claude-plugin/marketplace.json` | Passes (run before each release) |
| Security review material | SECURITY.md (what it can do, how that is enforced, scanner results), `docs/audit-guide.md`, build-provenance attestations and `SHA256SUMS.txt` on each release; CodeQL, Bandit and Cisco's skill scanner on every change |

Name check to do in the portal: "Job Search Autopilot" is generic-sounding and could be held as **Name may be confused with an existing listing**; if so, answer the reviewer with the repository link and history.
