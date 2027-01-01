# The ChatGPT version

For maintainers. What people need is in the [README](../README.md#using-chatgpt).

`chatgpt/buzz-me-in` is the directory edition with "Claude" changed to "the assistant", a few lines about the app rewritten, and OpenAI's manifest. `scripts/build_chatgpt_edition.py` builds it, and a test fails if it isn't current.

## How people get it

| Way | What it needs |
|---|---|
| ChatGPT desktop app or Codex, from this repository | `.agents/plugins/marketplace.json`. Codex reads it before `.claude-plugin/marketplace.json`; without it, people would get the full Claude edition. Checked in Codex CLI 0.180.0 on 2027-01-01 |
| `buzz-me-in-chatgpt.zip` from a release, in a browser | **Plugins > Add ZIP file**, which OpenAI doesn't show on every account. The copy is private and doesn't update itself |
| ChatGPT's plugin directory | Not open to us. See below |

## OpenAI's directory

Checked 2027-01-01. OpenAI takes public plugins that hold only skills from "selected publishers" (https://help.openai.com/en/articles/20001256-plugins-in-chatgpt). On 2026-12-26 its support said there were no criteria, no application and no date for reopening (https://community.openai.com/t/verified-developer-migration-completed-public-distribution-still-blocked/1432017). Submitting also needs a verified person or business, and the listing shows that name. A plugin with a public server could be submitted, but this one has no server on purpose.

## Testing a change in ChatGPT

Only a person signed in to ChatGPT can do this.

1. Build the zip: `python3 scripts/build_chatgpt_edition.py --zip`.
2. Under **Plugins**, remove the old one, add `dist/buzz-me-in-chatgpt.zip`, and check the version on its page. Attaching the zip to a chat isn't the same test.
3. In a new chat, pick **@Buzz Me In** and say what you're testing.

**What ChatGPT has taught us so far:** it keeps what comes before a draft and tends to drop what comes after it, so a skill's closing lines go above the draft. It searches any connected app that isn't ruled out. It rewords questions.
