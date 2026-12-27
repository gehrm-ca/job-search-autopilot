# Directory submission: what to submit, and the answers

Updated 2026-12-27. **Status: published.** The directory edition was submitted on 2026-12-26 and has been [in the directory](https://claude.ai/customize/plugins/id/96b402d1-d398-4fce-8163-ebe36c945962%40anthropic-plugin-directory?via=directory) since 2026-12-27, labeled Community. The first version there was v1.10.0. The policy check refused v1.10.1 (below), so v1.10.2 is the next to send, by the steps under "A new version". The full edition is not submitted: it needs Verified status (below). Submitting and publishing are the maintainer's steps: it needs their Claude account in the developer portal (claude.ai/directory/manage), a connected GitHub account that can push to this repository, and their acceptance of the Anthropic Software Directory Terms and Policy.

Steps: https://claude.com/docs/plugins/submit · Checklist: https://claude.com/docs/plugins/pre-submission-checklist

## What happened on the first try

On 2026-12-26 the portal validated the full edition (`plugins/job-search-autopilot` at v1.9.0) and found one blocking rule that the published checklist doesn't list:

> Files outside the allowed list or over the size limit accepted only from Verified organizations.

For an organization without Verified status, a plugin folder may hold only Markdown, text, JSON, YAML and PNG, JPEG, GIF or WebP images, with files other than images under 500 KiB together. It may not hold a file that starts with `#!`, a file that the plugin's text names in a command, or anything in the list the portal prints with the finding. The full edition is 20 Python scripts, a dashboard template and data files, so it can't be listed without Verified status.

Two ways forward:

1. **Submit the directory edition** (done) (`directory/job-search-autopilot`): eight of the full edition's twelve skills, rewritten as instructions only, with no code. It was built to pass that rule; `tests/test_directory_edition.py` holds the rule as the portal stated it.
2. **Request Verified status** for the full edition (not requested): in the portal, Submissions, then Help and appeals, then Request verified. Anthropic's page says a request needs a paid plan and a proven domain, and that a person at Anthropic decides it. A domain ties the listing to whoever owns it, so weigh that against staying unnamed.

## The other findings, and what changed

| Finding on v1.9.0 | Result | What 1.10.0 does |
|---|---|---|
| Files outside the allowed list | Blocking | The directory edition has none: Markdown, one JSON manifest, one PNG, a license |
| May use a credential from the user's machine | Will be refused | The directory edition has no code and names no credential, environment value or key file. In the full edition the likely cause is the word list its scam detector uses to recognize a posting that asks for such files; it reads none. That stays, and would need explaining in an appeal |
| No icon | Warning | A square 1024-pixel PNG at `.claude-plugin/icon.png`, with `icon` set in `plugin.json`, in both editions. The portal reads it the first time a plugin is saved or submitted, so a new submission picks it up |
| Contains a download-and-run command | Warning | Same cause and same answer as the credential finding: the detector's word list in `checks.py`. The directory edition has no such words |
| Frontmatter value may be misread (`skills/setup/SKILL.md`) | Note | The description had a colon in it. Reworded in the full edition; every description in the directory edition is in double quotes |
| No privacy policy URL | Warning | `privacyPolicyUrl` in both `plugin.json` files, and a Privacy link in both READMEs, pointing at PRIVACY.md |

## How 1.10.0 went

| Step | Result |
|---|---|
| Validate | Nothing blocking and nothing refused. Directory lints and the name and publisher checks passed. Four warnings, all on listing fields in `plugin.json` that Claude Code itself ignores (`icon`, and three more); no action needed |
| Security scan | Passed within minutes, "with directory policy warnings". Their text wasn't recorded; it is on the plugin's Review tab, under "Other findings from the automatic checks" |
| Publish | By the maintainer on 2026-12-27; live in the directory the same day |

## The refusal of 1.10.1

An automatic check refused v1.10.1 on 2026-12-27 under "Directory policy", with one finding: **Needs a person's approval**. The live version was unaffected, and the security scan passed. The message lists examples and names no line:

> it might send data elsewhere [...] have Claude or the user install another plugin, or make a lasting change

What is known:

- The passages closest to those examples were already in v1.10.0, which passed. Another project reports the same files approved one day and refused two days later (https://github.com/nolawi/codegrowth/issues/240), so the check can change its mind.
- Others got the same finding for a README that told people to install a fuller plugin (https://github.com/yungSNAT/Laconic/pull/374).

v1.10.2 removes the passages in the directory edition that match: the section about the full edition, the scheduled task, the suggestion to change a Gmail setting, and Gmail drafts made without being asked. If it is refused too, open the finding's own details first (they may name a file), then appeal: an appeal is decided by a person, and this one is open until 2027-06-27.

The portal's Validate button is the authority, and only the maintainer can press it. It doesn't run the policy check; that runs after a version is sent.

## Source

| Field | Answer |
|---|---|
| What would you like to submit? | Plugin bundle |
| Repository | `gehrm-ca/job-search-autopilot` |
| Plugin path | `directory/job-search-autopilot` |
| Branch or tag | The newest release's tag, such as `v1.10.2` (a tag stays on its commit, so nothing new goes live until the tag is changed) |

One submission covers one repository and folder. The folder can't be changed after submitting; the tag can.

**A new version:**

1. Publish the GitHub release first, with its tag.
2. In the developer portal, open the plugin, then Settings. Change "Tracked branch or tag" to the new tag and select Save. That starts a new validation and scan. The live version stays up meanwhile.
3. When the new version shows Approved on the Versions tab, select Publish.

Don't change the tag again while a publish request is waiting: that cancels it. Never move a published tag. A version that fails the security scan holds up later ones until an Anthropic reviewer clears the plugin, so run every check here first.

## Data handling

The form has four questions with fixed choices.

| Question | Answer | Why |
|---|---|---|
| Does it read or store personal data? | **Reads and stores** | It reads the user's resume, job-search email (through their own Gmail connector) and the people they name, and writes a career story, a tracker, tailored resumes and notes into a folder on the user's own computer |
| Does it send data to services other than its declared connectors? | **Yes — listed in README** | Claude's web search and browser open job postings and company pages; with Gmail connected, notes are saved as drafts in the user's own mailbox; and on "apply", an employer's own form is filled in for the user to submit. The README's "What it runs, reads and sends" lists each. The plugin itself has no server and sends nothing |
| How long is data kept? | **Not retained** | The plugin keeps nothing. Everything is in the user's folder until they delete it |
| Intended for people under 18? | **No** | |

## Compliance

Four statements to confirm. For the directory edition all four can be confirmed truthfully:

- The terms and policy: read both before ticking.
- "The plugin's privacy policy accurately describes the data it handles": PRIVACY.md covers both editions.
- "The plugin does not exfiltrate credentials or execute code outside its declared MCP servers": the directory edition has no code and no servers. (The full edition has Claude run Python scripts, so this statement isn't true of it as worded.)
- Contact about the submission: the maintainer's address, set in the portal and not shown publicly. It isn't stored in this repository.

## Review and submit

Untick "Auto-publish passing versions" for now, so a new version goes live only when the maintainer publishes it.

## If validation finds something new

Send the finding's title, its result (Blocking, Will be refused, Policy hold, Warning or Note) and the file it names. The usual fixes:

- A word or pattern in a Markdown file: reword it, add the pattern to `COMMANDS` in `tests/test_directory_edition.py` so it can't come back, and rebuild.
- A hold on the name ("Name may be confused with an existing listing"): it is made of common words. Answer the reviewer with the repository link and its history.
- A hold for a reviewer is not a rejection: a person at Anthropic reads the version before it goes live.

## Readiness of the directory edition (1.10.0)

| Check | Status |
|---|---|
| Only Markdown, JSON and PNG files, plus the license | Yes (34 text files and one image) |
| No file starts with `#!`; no hooks, servers, commands, agents or package files | Yes |
| Files other than images under 500 KiB together, each under 256 KiB | Yes (about 190 KiB in all) |
| `plugin.json`: name, version, description, author, license, icon, privacy policy URL | Yes |
| README of 40 words or more that says what the plugin runs, reads and sends | Yes |
| Every skill description is one quoted line | Yes |
| No command, script name, credential or `@` in any Markdown file | Yes (`tests/test_directory_edition.py`) |
| `claude plugin validate directory/job-search-autopilot` | Passes |
| Tried in a fresh Claude session with the plugin installed | Yes, once, with the made-up test person: see `evals/v1.10.0.md` |
