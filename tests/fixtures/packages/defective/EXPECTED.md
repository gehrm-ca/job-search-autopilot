# What the defective package must trip

`tools/checks.py package` must report each of these on `Harbor_Health_Senior_PM_Member_Experience` (built with `tools/build_docs.py`):

| Finding | Planted where |
|---|---|
| UNSOURCED | "55%" in the resume (not an approved number) |
| GENERIC | "passionate about" in the resume; "ideal candidate", "excited to join" in the letter |
| UNBACKED | "Salesforce", from the posting, in nobody's corpus |
| JD ECHO | "turn what you learn into clear problem statements", copied from the posting |
| NEVER | "Brightwater Lending", on the person's never-say list |
| TRAP | "Harborlight", which the posting's AI-directed line asked for |
| LEDGER | "Salesforce" and "HIPAA", posting terms the corpus doesn't back, missing from a `## Not claimed` list in trace.md |

`tools/checks.py note notes/01-recruiter-message.txt --channel message` must flag the placeholder and the doubled sentence.
A resume built by hand with an en dash in a date range must trip DATE DASH (the test builds one).
