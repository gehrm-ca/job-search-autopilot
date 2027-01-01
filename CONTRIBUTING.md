# Contributing

Thanks for helping. Bug reports and ideas are welcome as [issues](https://github.com/gehrm-ca/job-search-autopilot/issues); users can also say "send feedback" inside Claude, which writes a redacted report for them to paste.

## What's in scope right now

Through March 2027 the full edition (`plugins/job-search-autopilot`) takes security and bug fixes only. New behavior goes into the no-code edition (`directory/job-search-autopilot`) and comes with a case in `evals/behavior/` that shows it working, with and without the plugin.

## Set up

```
git clone https://github.com/gehrm-ca/job-search-autopilot
cd job-search-autopilot
python3 -m pip install python-docx pytest
pytest
```

The tools in `plugins/job-search-autopilot/skills/setup/template/tools/` use the Python standard library, except `build_docs.py` (python-docx) and the optional Excel export (openpyxl). They must run on Python 3.9; CI tests 3.9 and 3.12.

## Try a change on the made-up person

```
python3 scripts/make_sandbox.py /tmp/jsa-sandbox --with-postings --with-packages
cd /tmp/jsa-sandbox && python3 tools/doctor.py
```

The sandbox is a job-search folder for Jordan Lee, a fictional payments product manager (`tests/fixtures/person`), with the seven sample postings in `inbox/postings/` and the two golden packages in `applications/`. To try the skills themselves, connect the sandbox folder in the Claude desktop app with a local copy of the plugin installed, and follow `RELEASE-EVAL.md`.

## Rules for changes

- **No real people.** Examples, fixtures and templates use made-up names, `example.com` addresses and 555-01xx phone numbers. `python3 scripts/scrub.py` fails if a private term of the maintainer's appears; CI runs it on every push.
- **Skills are instructions for Claude**, written as directives, plain and specific. Keep each SKILL.md under about 3,000 words and move detail into `references/`.
- **Never add tracking**, network calls from the tools (since 1.8.0 there are none), or anything that sends on the user's behalf. Notes and emails stay drafts.
- **New tool behavior gets a test** in `tests/`. Keep tests fast and offline.
- **Upgrades must keep user files.** A new config key goes in the template's `settings/config.json`; setup's upgrade step adds missing keys without changing existing values.

## Release

1. Update the version in `plugins/job-search-autopilot/.claude-plugin/plugin.json`, the plugin's entry in `.claude-plugin/marketplace.json`, the template's `settings/config.json`, the "Version x.y.z." line in the plugin README, and add a `CHANGELOG.md` section. `python3 scripts/check_versions.py` must pass.
2. Run `RELEASE-EVAL.md` with Claude on the test set and record the result in the pull request.
3. If the setup guide changed, rebuild `docs/Job Search Autopilot - Setup Guide.pdf` (`guide/README.md`).
4. Merge to `main`, then publish a release for tag `vX.Y.Z` on `main` (Releases › Draft a new release on GitHub, or `gh release create vX.Y.Z --target main`). The release workflow checks the versions against the tag, runs the tests, and attaches the zip and the guide with notes from the changelog.
