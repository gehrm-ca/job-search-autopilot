# Phase 1: basics (about 10 minutes)

Goal: the user's resume is in the folder and `profile/about-me.md` holds everything an application form asks.

## 1. Get the resume first

Ask them to attach their current resume (PDF or Word) to the chat, or drop it into the `inbox/` folder. More than one version is welcome (a product version and a program version, an older long one). Their LinkedIn profile as a PDF helps too (on their profile: More, then Save to PDF).

- Copy each original into `resume/uploads/` (keep the original filename; never edit the upload).
- Read every file fully. For a PDF or Word file, extract the text with the document tools available.
- If they have no resume at hand, continue; phase 3 builds one from the interview.

## 2. Pre-fill, then confirm

From the resume, pre-fill name, email, phone, city, LinkedIn URL, links, degrees and certifications. Ask for a portfolio or personal site and work links (GitHub, Dribbble, Behance) if the resume has none: for designers, developers, writers and researchers they matter as much as the resume, and they go in the resume header. Show them in one short list and ask "Anything to change?" Then ask only what the resume can't say, in one AskUserQuestion card where possible:

1. **Work authorization** (header "Work auth"): "Authorized to work here, no sponsorship needed (Recommended if true)" / "Authorized now, will need sponsorship later" / "Need sponsorship now". Then ask which countries, if they work across borders.
2. **Start date** ("Start date"): "Immediately" / "2 weeks' notice" / "1 month" / "Other".
3. **Relocation** ("Relocation"): "No" / "Within my region" / "Yes, for the right role".
4. **Self-identification** ("EEO answers"): "Decline to self-identify (Recommended)" / "Let me give my answers". If they choose to answer, take their answers in plain text.

Then in plain text:
- How should forms answer "salary expectations"? Offer three styles: a range they give, "open, depending on the full package", or a number. (The private floor is asked in phase 2 and is never typed into a form.)
- Anything they never want said or claimed (a former employer, a reason for leaving, a gap)?
- Are they currently employed, and how should a form or recruiter hear that? Some people prefer not to signal a search; respect that in every note.

## 3. Ready for interviews (one short list, shown once)

More employers now check that candidates are who they say they are, and more first rounds are video, AI-run or recorded. Show this list and ask them to tick it off before the first interview, not now:
- The phone number on the resume has a voicemail greeting with their name; the email they apply from is one they check daily.
- LinkedIn's employers, titles and dates match the resume (recruiters compare them, and identity checks often start there).
- A quiet spot with a working camera and microphone, and light in front.
- A photo ID they can show on camera if an employer asks (never send a scan to someone the "Is this real?" check flags).

## 4. Write

- `profile/about-me.md`: fill every field; write "ask me" for anything unanswered.
- `settings/config.json` (read-modify-write): `owner.name`, `owner.first_name`, `owner.last_name`, `owner.email`, `owner.timezone` (from the conversation's time tool, or ask: "Which time zone should the daily run use?").
- Set `setup.basics` to true and rebuild the dashboard.

Summary line example: "Saved your details and 14 application answers. Next: what you're looking for (about 15 minutes)."
