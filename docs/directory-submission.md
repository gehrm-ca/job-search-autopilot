# Directory submission: what to submit, and the answers

Updated 2026-12-28. **Status: published.** The directory edition was submitted on 2026-12-26 and has been [in the directory](https://claude.ai/customize/plugins/id/96b402d1-d398-4fce-8163-ebe36c945962%40anthropic-plugin-directory?via=directory) since 2026-12-27, labeled Community. The first version there was v1.10.0. The policy check refused v1.10.1 to v1.10.4 (below), so v1.10.5 is the next to send, by the steps under "A new version". The full edition is not submitted: it needs Verified status (below). Submitting and publishing are the maintainer's steps: it needs their Claude account in the developer portal (claude.ai/directory/manage), a connected GitHub account that can push to this repository, and their acceptance of the Anthropic Software Directory Terms and Policy.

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

v1.10.2 removes the passages in the directory edition that match: the section about the full edition, the scheduled task, the suggestion to change a Gmail setting, and Gmail drafts made without being asked. The finding didn't come back on v1.10.2.

## The refusal of 1.10.2

Refused on 2026-12-27 with one finding, **Text changed in a plugin with commands**. This one names files and says what it matches:

> code blocks, install, download, or shell commands, package manager names

It goes on to list names of settings or credentials files, variables, web addresses, hook names, agent file names, option flags, steps that start another AI agent, character codes, and links that aren't plain. The way out it gives is to remove all of those, or undo the text changes. It also says that it matches words and can flag harmless text.

It named five files, each for "download, web address, or link". Comparing them with the five files before and between them in the list that it didn't name shows what it matched:

| | A bare `name.md` | A web address |
|---|---|---|
| The five named files | In four | In the fifth |
| The five passed over | None | Only the README's plain links |

Paths with a folder in front, names ending in .csv or .json, and dotted settings names were in files it passed over. The list may stop at five files, so nothing is known about the rest.

What other authors report about the same check:

- Any code block holds up every later text change (https://github.com/imsaif/design-with-claude/pull/65).
- A sister rule, "Names a new web address", compares each file with the live version and counts a new `.md` name as an address (https://github.com/vetkuro/race-engineer/pull/26).
- Links in `plugin.json` passed for some and not for others. Ours weren't named.

v1.10.3 removes everything on the list from the directory edition. `scripts/directory_words.py` checks for it, and compares each file with the live version (`scripts/directory_live_names.json`).

## The refusal of 1.10.3

Refused on 2026-12-28 with the same finding, again naming five files for "download, web address, or link": the apply and interview-prep skills, the company prep sheet, the round guide and the package files. Compared with every other file in the edition, the five share one thing that none of the others has: a name straight after a placeholder folder, as in `applications/<folder>/answers.md`. The script skipped it, because it treated any name with a folder in front as safe. A placeholder that ends the name (`digests/<date>.md`) and a folder that ends on its slash (`interviews/<Company>/`) were in files it passed over.

v1.10.4 writes those names beside their folder instead, and the script has the rule.

## The refusal of 1.10.4

Refused on 2026-12-28 with one finding, **Names a new web address**: "This update names a web address that the live version doesn't have". It named no address and no file. "Text changed in a plugin with commands" didn't come back.

- No file in v1.10.4 has a web address, dotted name or file name that the same file lacks in v1.10.0.
- 14 files had a path, a folder or a bare `.md` that was new to that file. v1.10.5 writes all 29 in words.
- The comparison is made file by file: race-engineer 0.8.4 was refused with one name that was new to one file and present in others, and 0.8.5 passed without it (https://github.com/vetkuro/race-engineer/pull/26).
- The finding can also be a false alarm. Baremetal Jobs 1.0.15 was refused with it for plain sentences with no address in them (https://github.com/anderb2021/baremetal-jobs-plugin/pull/19).

v1.10.5 was refused with the same finding on 2026-12-28, so none of those 29 was the cause. It was appealed (CASE-DD398328).

## 1.10.6 and 1.10.7

- **1.10.6** (2026-12-31, branch `directory-listing-text`) is the live 1.10.0 with only the version and description changed. Refused with "Text changed in a plugin with commands", naming five files that are identical to the live ones: the rule fires on any text change while the live text holds matching words. Appealed (CASE-C240C62F).
- **1.10.7** has 1.10.5's text, 1.10.6's description, seven renamed skills and a first use that needs no folder and no setup. It isn't sent. **Send it only after the 1.10.6 appeal is decided**, because a new version closes an open appeal unless it is refused for the same reasons.
- **Its display name is Buzz Me In: Job Search** (`displayName` in `plugin.json`). The ID stays `job-search-autopilot`: changing it would cut off everyone who has the plugin. The checklist holds a display name that could be mistaken for another plugin or a known brand for a reviewer. If that happens, answer with the repository link and its history.
- **Its README shows one picture** (`images/three-doors.png`), written as plain Markdown as the checklist asks. `scripts/directory_words.py` lists the image's path as the one accepted new name. Whether the policy check counts it as a new address isn't known. If it does, take the picture out of this README; nothing else depends on it.
- **Send 1.12.0, not an earlier one.** It has the picture's new headline ("Who can buzz you in?"), which the v1.11.0 tag doesn't, and the limit on where "who can get me in?" looks.
- Expect 1.10.7 to need an appeal too. The comparison seems to be file by file, so every file in a renamed folder may count as new, with every file name in it.
- **1.11.0** (released on GitHub 2027-01-01, not sent to the directory) is 1.10.7 plus one new reference file and a few lines in setup, find-jobs and the Coach. 1.12.0 replaces both, and 1.11.1, as the next version to send. The new file names no path, file or address, because in a new file every one would count as new. If 1.11.0 goes, use its number in the next step.
- To send it: set the tracked branch or tag to `v1.12.0` (already released on GitHub). When it is live, empty `RENAMED` and `ACCEPTED` in `scripts/directory_words.py` and run it with `--pin v1.12.0`.
- **1.13.0** (2027-01-01, not released when this was written) adds one file to keep for people with no folder, a Due list, a fixed posting-age rule, two sourced referral figures, the referrer's side of an ask and a counts-only outcome card. No new file and no new reference: the text goes into files the edition already has. Once it is released on GitHub, it replaces 1.12.0 as the version to send, and the tag and the `--pin` above become `v1.13.0`.
- **1.14.0** (2027-01-01, not released when this was written) changes the shortlist's order, adds detail to the Due list and the outcome card, and adds a "What works where" table to this edition's README. No new file. 1.13.0 was never released on its own, so a 1.14.0 release carries both and is the version to send: `v1.14.0`.

**If a version is refused:** appeal, whatever the finding. Other authors report a further one, "Earlier versions didn't pass", which only an appeal clears (https://github.com/nitinjain999/platform-skills/pull/321). An appeal is decided by a person, one is allowed for each refusal, and the reason to give is that the plugin holds no code and the words it matched are file names in the user's own folder.

The portal's Validate button is the authority, and only the maintainer can press it. It doesn't run the policy check; that runs after a version is sent.

## Source

| Field | Answer |
|---|---|
| What would you like to submit? | Plugin bundle |
| Repository | `gehrm-ca/job-search-autopilot` |
| Plugin path | `directory/job-search-autopilot` |
| Branch or tag | The newest release's tag, such as `v1.10.5` (a tag stays on its commit, so nothing new goes live until the tag is changed) |

One submission covers one repository and folder. The folder can't be changed after submitting; the tag can.

**A new version:**

1. Publish the GitHub release first, with its tag.
2. In the developer portal, open the plugin, then Settings. Change "Tracked branch or tag" to the new tag and select Save. That starts a new validation and scan. The live version stays up meanwhile.
3. When the new version shows Approved on the Versions tab, select Publish.
4. Once it is live, run `python3 scripts/directory_words.py --pin vX.Y.Z` and commit the result, so the next version is compared with it.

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

- A word or pattern in a Markdown file: reword it, add the pattern to `scripts/directory_words.py` so it can't come back, and rebuild.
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
