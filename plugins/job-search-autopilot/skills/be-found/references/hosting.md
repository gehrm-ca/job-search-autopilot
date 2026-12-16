# Where the proof page lives

Ask once, with these four choices, and say the trade-off in a line each. The user picks; nothing is published before that.

| Choice | What it takes | Good when |
|---|---|---|
| A Claude artifact page | Claude publishes the checked `index.html` as a private artifact; the user shares its link when they're ready | They want a link today with no account to set up |
| GitHub Pages | A free GitHub account; they create a repository, upload `index.html`, and turn on Pages (Settings, Pages, deploy from the main branch) | They want a stable address like `name.github.io/proof` |
| Their own site | Upload `index.html` (and `proof.pdf`) to the site's host | They already have a personal site |
| The PDF only | Nothing to host; attach `proof.pdf` when it helps | A quiet search, or they'd rather not have a public page |

After they choose:
- **Claude artifact:** publish `profile/proof/index.html` as is (it is self-contained), then give them the link. Sharing it is their step.
- **GitHub Pages or their own site:** give the steps for their choice, one at a time, and ask for the address once it's live. Claude doesn't sign in or upload for them.
- Save `found.proof_url` and `found.proof_host` in the config (read-modify-write), and log it: `python3 tools/safety.py record --channel publish --to "<host>" --what "proof page"`. Not in local-only mode: there, the PDF only.

Rebuild and re-check (`proof.py build`, then `proof.py check`) whenever the corpus or the approved numbers change, and republish only on their yes.

In a quiet search, recommend the PDF only, or a page with the current employer hidden (the build does that automatically).
