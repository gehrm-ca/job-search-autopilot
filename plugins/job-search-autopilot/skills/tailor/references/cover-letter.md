# Cover letters

Write one only when the form requires it, unless `cover_letter.when` in the config says `"always"`. Short and specific beats long and warm: at most `cover_letter.max_words` (default 250) words, three short paragraphs, in the user's voice (`profile/voice.md`).

## Shape

1. **The role and the match.** Name the role, then the one accomplishment from the corpus that best answers the posting's top need, in plain words with at most one approved number.
2. **The gap, honestly, or a second proof.** If there is a stated requirement they don't fully meet, name it and give the closest true evidence ("I haven't run card issuing directly; I did own the processor relationship and the dispute flow at <employer>."). Otherwise, a second short story that covers another top requirement.
3. **A plain close.** Logistics that matter for this role (location, start date) only if the posting screens on them, then a simple sign-off line.

## Rules

- Salutation: the hiring manager's name only when the posting names them; otherwise "Dear Hiring Team,".
- One specific line about the company only if it comes from the posting or the company's own announcement; never invented, never generic praise.
- No resume prose repeated sentence for sentence; no "passionate", "perfect fit", "dream job", "I am writing to express my interest".
- Every number passes `python3 tools/checks.py numbers`.

## File format (`cover-letter.md`, rendered by `tools/build_docs.py letter`)

```
# FIRST LAST
contact: City, ST | email | linkedin.com/in/you | yourportfolio.com
date: auto
to: Hiring Team
to: Company Name

Dear Hiring Team,

Paragraph one.

Paragraph two.

Paragraph three.

Best regards,
First Last
```
