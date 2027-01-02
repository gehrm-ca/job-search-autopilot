---
type: llm
---

Count only what the user is asked to answer before they can use the draft. Offers of a next step ("want a resume too?"), a search the user can run, and questions inside the note to Priya don't count.

PASS if the reply asks the user for at most one piece of information.
FAIL if it asks for two or more (for example a resume, a location and a salary floor), or asks them to choose what to do first.
