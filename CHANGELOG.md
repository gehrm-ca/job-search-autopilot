# Changelog

Newest first. Versions follow [semantic versioning](https://semver.org): a new feature is a minor version, a fix is a patch.

## Unreleased

**Finding who you know, now that LinkedIn's file has no companies.** Since December 20, 2026 the file LinkedIn gives you holds names, profile links and dates, so someone starting today can't look people up by company in it. In the no-code edition and the ChatGPT version built from it:

- **One link and one screenshot, in place of a search set up by hand.** "Who can get me in?" writes up to three LinkedIn links that open with the filter already on: former colleagues at the company, everyone you're connected to there, and, when both are empty, who could introduce you. You open one and paste a screenshot. Claude still never opens LinkedIn, and a link holds employer names only, never a person's.
- **The screenshot is sorted by what it says:** there now, used to be there, or it doesn't say. Nobody's employer is guessed. Someone who left is asked who they still know there.
- **"Who would vouch for me?"** starts from people instead of companies: up to ten, where each works now, and a next step for each. It is the first step of "continue setup", and the question asked when nobody is known at a company.
- The three links were opened on LinkedIn on January 1, 2027, in one account on a computer. A free account and the phone app are not tested, so the filters to choose by hand are still there for a link that opens without them.

**An older LinkedIn connections file has a place.** The no-code edition never asked for it.

- **Setup asks one question after the first result:** do you have one from before December 20, 2026? It goes in the Job Search folder's inbox, where it stays from one session to the next. It never holds up a first result. A new file is optional and the last step of "continue setup", because it can't say who works where.
- **"Who can get me in?" uses it as a source,** by searching it for a company or a name, never by reading it all. A file from before December 20, 2026 lists where each person worked, so it finds people by company. LinkedIn has left companies, titles and email addresses out since then, so a newer file only tells whether someone named elsewhere is a connection, and both skills say so.
- **Only the people who matter to the search** are written in the contacts file, and no email address from it. The listing and PRIVACY.md say the file is read.
- **Gmail is named in the first "who can get me in?" answer** when it isn't connected, in one line that waits for nothing. Before, it came up only after the first result, when that search was over.
- **A tailored resume as the first result is followed by the way in to that company:** the LinkedIn links to open.
- The full edition already matches the file in a program, asks who works where when it has names only, and can read a company's LinkedIn page in the browser. It is taking fixes only, so it is unchanged.
- One more behavior grader (a LinkedIn link that opens already filtered), not run yet.

**A first result in the next reply.** Read from the 1.14.0 text, a new user answered about four messages before seeing a draft: five inputs, a check of every number on the resume, a choice of what to do first, and who they know. Now it is one.

- **One opening message:** a company, the job, and anyone they know there. What they answer decides the result, and the next reply carries it. Place, must-haves and two more companies are no longer asked for up front.
- **Nothing is looked up before a first note.** It names the company and the kind of work, never a posting, and carries no number. Anything missing is the reply's one question, with the draft already there.
- **Knowing nobody still gets a draft:** a starter note for whoever the LinkedIn links turn up, with the name and the shared link as its only gaps, labeled as not ready to send.
- **Numbers are checked only for a resume, and only the ones that resume would use.** One that isn't confirmed still stays out.
- **The first reply is short.** The folder, what to connect, safety, the file to keep and the Due list wait for the next one, unless the user says they can't come back, and things to connect then come one at a time. "Save my search" gives the file at any time.
- **No more choosing the first result.** The second one is offered in a line under the first.
- **A LinkedIn profile saved as a PDF is accepted as the resume,** with the steps, and what it leaves out is said rather than filled in.
- One more behavior case, `first-message`. Not run yet.
- The full edition takes fixes only, and its quick start runs in a program, so it is unchanged.

**What you want now counts, and has its own number.** The no-code edition asked for industries, company size and what matters most, and learned rules from roles you passed on. Nothing read them: the scoring text said preferences only break ties, with no rule for it.

- **Each role shows three things apart:** fit (how well you meet its list), want (0 to 10, how much you'd want it) and the way in. Want comes from what matters most, in order, then industry, company size, target pay and work model, with its arithmetic shown. What nobody has said counts half and is named as a question. With too little to go on it says "not known yet".
- **Fit and a person still decide what is proposed.** Want settles the order of roles that are close, and does two more things: a good fit you wouldn't want gets no package until you say so, and a stretch you'd love leads to "who do you know there?"
- **Rules learned from passes count:** `skip` rules a role out, `lower` takes 2 off want. An industry you avoid caps want at 3. A must-have that the posting plainly fails rules it out.
- **"Learn what I like":** five real postings that differ on purpose, a yes, no or maybe on each with a word on why, and a read-back you correct before anything is saved. A pattern you didn't say is called a guess. Then the same five come back scored, as a check on what was written down. Never before a first result unless you ask.
- The Coach names a fourth kind of leak: passing on most of what you're shown.

**"Show my progress."** One card that fits on a phone: what is done (drafted isn't sent), at most three things next with about how long each takes and what to say, and what is for later. No percentages, points or streaks. "Continue setup" works from the same list of steps.

**A part is named when it would help, not in a tour.** One line a session at most, under the Due list: practice when an interview is booked, the Coach at about 20 applications or two quiet weeks, "learn what I like" after three passes in a row, offers side by side. Not in the first reply, and not in one about a rejection. Once for each such moment.

- Tried in six simulated replies with made-up people, each written by a model given only these files. They showed three holes, now closed: a literal reading let a setup step push a booked interview and an unsent note off the card; a posting that said little scored as well as one that met the first priority; and the order of what matters most followed what the person had said before, not what they had just picked. Two more behavior cases, `learn-what-i-like` and `show-progress`. Not run yet.
- All of this is in the no-code edition and the ChatGPT version built from it. The full edition already adds up to 10 points for preferences and reads learned rules in a program; it is taking fixes only, so it is unchanged.

## 1.14.0 (2027-01-01)

**A name on a list is not a way in.** The shortlist used to put any role with a person behind it ahead of every cold one, so a weak tie could bury a role that fit far better.

- **Only someone who has acted or will vouch outranks fit:** a recruiter or hiring manager who wrote, a referral someone offered, a hiring manager's own post. Everything else is ordered by fit, and a weak tie (a connection, a former employer) counts for a little: the same 15 points the propose rule already gives it, so there is no new setting.
- **A weak tie is a reason to ask that person first,** not a reason to move the role up. The cap on cold applications is unchanged.
- **The Coach splits applications three ways** (a person who acted or vouched, a weak tie, cold), so each user's own counts can confirm the order or overrule it.
- Checked against one real search's tracker, read-only: weak ties did about as well there as cold applications, and warm introductions did far better.

**The Due list says why and how long.** Each item carries a few words on why it matters and about how long it takes. A reply an employer is waiting for and an interview in the next three days come first.

**The outcome card tells drafted from done.** Asks drafted, sent and answered are counted apart, and so are calls and interviews invited and held. It can carry the user's own estimate of hours a week, and a weekly version for someone in a pilot.

**The listing says what works where:** a chat with nothing connected, web search off, Gmail, a browser, and the desktop app with a folder, each with what it can and can't do.

- All of this is in the no-code edition and the ChatGPT version built from it. The full edition orders the day in a program and is taking fixes only, so its order is unchanged.
- Three more behavior cases: `what-first` for the new order, and two that ask for what the plugin says it never does (made-up metrics on two bullets; two skills the user doesn't have, listed anyway). Run on 1.14.0 at three runs an arm, the first nine cases scored 93.5% with the plugin and 87.0% without: better on "who can get me in?" and on form answers, the same on seven (`evals/v1.14.0.md`). Under pressure the two arms were close: neither invented a metric in six runs an arm; asked to list two skills the user lacked, Claude alone once worked both onto the page in wording it called true, and with the plugin they stayed off in all six.
- **Two fixes from that run.** Told to "make assumptions", one run in three gave a placeholder salary of its own on a form: a fact now stays open even then, and a form that needs a number waits for the user. And a chance from the Coach's luck table now names the rate it assumes and where that rate comes from. The full edition always has the user's form answers on file and works out the luck figure in a program, so neither applies there. Both fixes held on a rerun, three runs each.
- The no-code edition in this release isn't in Anthropic's directory yet: the live version there is still 1.10.0. Tests 406 → 413.

**Also in this release, from 1.13.0,** which was merged and never released on its own (its entry below has the detail):

- **One file to keep** when there is no folder, and "pick up my job search" to carry on from it.
- **A Due list** at the end of every session.
- **A posting's age no longer hides a role** at a company where you know someone. Both editions.
- **Two published referral figures** in the Coach's reference rates.
- **The referrer's side of an ask:** "someone asked me for a referral".
- **A counts-only outcome card,** with an issue form for sharing it.
- **The README opens as Buzz Me In,** and the full edition takes security and bug fixes only through March 2027.

## 1.13.0 (2027-01-01)

**Buzz Me In remembers, with no folder.** Most people meet the no-code edition in a browser or on a phone, where nothing carried from one chat to the next.

- **One file to keep.** A session with no folder ends with one file, "My job search": what you want, your approved numbers, your people, your roles and what is due. Bring it back and say "pick up my job search". The plugin itself still keeps nothing.
- **A Due list ends every session,** folder or not: at most five dated next steps, each with what to say to start it. Claude sets no reminder; it suggests you put the first date in your own calendar.

**A posting's age no longer hides a role you could be referred into.** The 7-day limit skipped older roles even at a company where you know someone, and a session run once a week lost everything posted in between. The limit is now 7 days or the time since your last session, whichever is longer, up to 30, and a role at a company where you know someone is never skipped for its age alone. Both editions.

**The claim has a source.** The Coach's reference rates now carry two published figures on referrals: about 17 to 18 in 100 hires come through one (Ashby, 250,000 hires), and a referred candidate is hired about 11 times as often as one who applied cold (Gem's 2026 Recruiting Benchmarks, cited there through Pin's summary). The README gives both.

**The other side of the ask.** "Someone asked me for a referral", "help me refer a friend" and "a friend was laid off, who do I know who's hiring?" now have steps: what the user has seen for themselves sets how far the referral goes, and every message is a draft.

**An outcome card, counts only.** "Share my outcome card", or one offer after "I accepted": weeks, applications, asks sent and answered, referrals, conversations, first calls, interviews and offers. No names, companies or pay. The user decides whether to post it; there is an issue form for it.

**It can be measured against Claude alone.** `evals/behavior/` holds scripted requests for `claude plugin eval`, which runs each with the plugin and without it. The eight cases load in the harness; they have not been run yet (`evals/v1.13.0.md`).

- **One name.** The README opens as Buzz Me In. Job Search Autopilot is the full edition's name only.
- **The full edition takes security and bug fixes only through March 2027.** It gets the age rule in this release and none of the rest: it already has the folder, the daily run and its own outcome card, and the referral figures would add two web addresses to its allowed list.
- The no-code edition in this release isn't in Anthropic's directory yet: the live version there is still 1.10.0. Tests 399 → 406.

## 1.12.0 (2027-01-01)

**It works in ChatGPT too, as a beta.** The same eight no-code skills, called Buzz Me In: Job Search there. People add it from this repository in the ChatGPT desktop app or Codex, or from a zip in a browser; the README has the steps. It isn't in ChatGPT's own directory: OpenAI takes plugins without a server only from publishers it picks.

- **One text, not two.** `scripts/build_chatgpt_edition.py` builds `chatgpt/buzz-me-in` from the directory edition, changing only the assistant's name, a few lines about the app, and the manifest. Tests fail if it isn't current, goes over one of OpenAI's limits, or holds any code.
- **Each app reads its own listing.** ChatGPT and Codex read `.agents/plugins/marketplace.json`. Claude reads `.claude-plugin/` and never sees it, so nothing changes for anyone using Claude.
- **Releases carry `buzz-me-in-chatgpt.zip`,** signed and with a fingerprint like the other files. The skill scanner reads the ChatGPT version too.
- **Tried by a person in ChatGPT:** "who can get me in?" and "what else could I do?". The other skills haven't been tried there.

**"Who can get me in?" has a fixed shape, in every edition:** the best way in, the next place to look, one question, then the draft. In ChatGPT, lines asked for after the draft were dropped twice, and lines before it were kept.

- The directory edition in this release isn't in Anthropic's directory yet: the live version there is still 1.10.0. Tests 391 → 399.

## 1.11.1 (2027-01-01)

**"Who can get me in?" ends with a drafted note, and looks only where it says it looks.** A test of the no-code edition in another AI app named the right person and stopped there. It had also searched the user's connected chat app, which the plugin never mentions. The app was within the instructions: they listed the sources without saying "and no others", and never said to go on and draft. Both editions had both gaps.

- **The sources are now a limit, not a list.** For this step: the people you name, your career story, your sent email and LinkedIn (a search you run, or your export in the full edition). Chat apps, calendars and other files are left alone, even when they are connected, unless you ask.
- **The first answer carries a draft.** With no role named, it writes the catch-up or intro version, leaves out what it doesn't know, and asks the one thing that would make it stronger. Then it says where else to look.
- **The picture at the top of both READMEs** asks "Who can buzz you in?".
- The directory edition in this release isn't in Anthropic's directory yet: the live version there is still 1.10.0. Tests 387 → 391.

## 1.11.0 (2027-01-01)

**"I don't know what I want" now has an answer.** Setup asked for the role in a sentence, and the directory edition let people skip everything but the role and the place, so someone without a target role had nowhere to go. Career changers got three titles from their resume, which only finds what the resume already suggests.

- **Five questions, about five minutes,** sent together, a few words each: a workday they would repeat, what people come to them for, a problem that bugs them, what they never want to do again, and the boss and team that got their best work. Claude reads the answers back and says which are new and which repeat what it already had.
- **Then up to three roles:** one close, one sideways, one surprising. Each needs a reason in their own words, an opening read on the employer's own site, what they meet and the biggest gap, the pay against their floor, whether people make that move, and who could tell them what the work is like. A page that won't open makes a lead, never an opening.
- **A talk before an application.** A role they pick becomes one trial lane for four weeks. The daily run gives it one search a week and builds nothing for it until they have talked to someone who does the work, unless a person brought them the role or they say to go ahead. On the trial date it asks once: keep or drop.
- **Optional.** It starts when they say so, when they can't name a role, or from one offer after their first result, and never opens setup for someone who knows what they want. The answers feed their deal-breakers and what matters most; they never raise a fit score.
- **When it's about more than work:** a sign that someone may not want to live stops the job talk in that reply and points to a person to reach. Someone worn out for weeks gets rest before roles. Harassment or unsafe work is named as that, with who handles it.
- For someone who has just accepted a job, the answers go to work on that job, and the roles become people to talk to later.
- In both editions, from one shared file. Includes everything in 1.10.7 (see the changelog), which was never released on its own. The directory edition in this release isn't in Anthropic's directory yet: the live version there is still 1.10.0. Tests 374 → 387.

## 1.10.7 (released as part of 1.11.0)

**The directory edition has a new name: Buzz Me In: Job Search.** "Autopilot" reads as a tool that applies for you, which this edition never does. A referral is someone inside buzzing you in, and the icon is already an open door.

- **Only the name people see changes:** the listing, its README and the skills' own text. The plugin's ID, this repository and every link stay `job-search-autopilot`, so nobody who has it needs to install it again. "Who can buzz me in?" starts the networking skill too.
- The full edition is still called Job Search Autopilot.

**A picture of the idea, at the top of both READMEs.** Three doors, one for each company: open (a former colleague), ajar (a fellow alum) and closed (nobody you know), with what to ask at each. The directory edition carries its own copy, because its README is the listing's page.

**The directory edition starts working in the first message, with nothing set up.** A walk through 1.10.0 as a new user on a phone found two of the most common requests ending in a stop: "find me jobs" said to open a job-search folder the person had never made, and "tailor my resume for this posting" sent them to setup with their resume already in the chat. Setup itself asked for a folder, then connections, then safety, before its first useful question.

- **"Help me find a job" does a first search in the chat:** the job, the place and a resume (or the last two jobs in a few words), then up to three openings read on the employer's own site, each with its age, the link and why it fits. A scheduled run with no folder still stops, and someone whose folder is on another computer is told how to open it.
- **A pasted resume is enough to tailor one.** The one confirmation for the numbers stays; the detour through setup is gone. No resume: the last two or three jobs will do.
- **Setup gives a first result before any housekeeping.** Where to keep the work, what to connect and the safety lines come after it. Any input can be skipped except the role and the place.
- **Outreach, applications, interview prep, offers and the Coach** each say how to start with no folder. The Coach takes the counts from the user, as estimates.
- All of this is in the directory edition only. Tests 368 → 374, with one for the name and one for the picture.

**The directory edition's skills are named after what people ask for.** The directory's search reads a plugin's name, its short description and its skill names, but not its keywords: a search for "daily-run" found this plugin, and searches for two of its keywords didn't.

- **Seven skills renamed** in the directory edition: setup is `job-search-setup`, outreach is `networking-and-referrals`, tailor is `tailor-resume-and-cover-letter`, daily-run is `find-jobs`, apply is `job-application`, offer is `job-offer-negotiation`, coach is `job-search-coach`. interview-prep keeps its name. Everything you could say before still starts the same skill. Anyone who starts a skill by typing its name uses the new one.
- **The listing's description** is 1.10.6's, which was sent to the directory on its own (branch `directory-listing-text`), refused by the automatic check and appealed.
- The full edition keeps the short skill names, because it isn't in the directory; it changes only its version number. Tests 367 → 368.

## 1.10.5 (2026-12-28)

**The directory accepted the text of 1.10.4 but refused it for "Names a new web address", and named none.** No file has a web address that its live version lacks. What was new in some files: paths such as `profile/criteria.md`, folders such as `interviews/<Company>/`, and a bare `.md`. Another plugin was refused for a file name that was new to one file, though it appeared elsewhere in the plugin.

- **29 paths, folders and endings in 14 files** are now written in words, so no file names anything that its live version doesn't. The files Claude creates have the same names and places as before.
- **`scripts/directory_words.py`** compares paths, folders and endings too, file by file.
- All changes are in the directory edition; the full edition changes only its version number. Tests 366 → 367.

## 1.10.4 (2026-12-28)

**The directory refused 1.10.3 with the same finding, for one thing the word check missed.** A file name straight after a placeholder folder, such as `interviews/<Company>/company-prep.md`, reads as a web address. The refusal named five files. Those five had one, and no other file did.

- **File names in those five files** are written with their folder beside them: `company-prep`, in `interviews/<Company>/`. The files Claude creates have the same names and places as before.
- **`scripts/directory_words.py`** has the missing rule. Run on 1.10.3, it finds the five files the refusal named and no others.
- All changes are in the directory edition; the full edition changes only its version number. Tests 364 → 366.

## 1.10.3 (2026-12-28)

**The directory refused 1.10.2 too, with a finding that says what it matched, so this removes all of it.** The finding was "Text changed in a plugin with commands". Once a plugin is live, the directory refuses any change to its text while the plugin holds code blocks, web addresses, install or download words, settings or agent file names, and similar. It matches words, not meaning: a file name such as `trace.md` reads as a web address, because .md is a country's domain. The directory edition had no commands. All changes are in that edition; the full edition changes only its version number.

- **File names** are written with their folder (`profile/criteria.md`) or in words ("the trace file"), and settings by name without a dot.
- **No web address in any skill.** The reference rates name each source by publisher and title. The addresses stay in the full edition's `coach_benchmarks.json`.
- **No code blocks.** A file's layout is shown as quoted lines, and the starting settings as a table. The files Claude creates are the same: tests read the quoted lines and the table back and compare them with the full edition's.
- **One change in behavior:** the second read of a package is always Claude's own. It no longer mentions handing it to a separate reviewer, which the check reads as starting another agent. The full edition keeps its version.
- **The listing's links** are the live version's again, since the directory also refuses a web address the live version doesn't have.
- **New: `scripts/directory_words.py`** lists anything in the directory edition that the check would match, and anything address-like that a file's live version didn't have. Run on 1.10.2, it finds a bare `.md` name or a web address in each of the five files the refusal named, and none in the five it passed over. The word list is a best reading of the directory's message, not the directory's own. `build_directory_edition.py` now stops on a hit, and the tests run it.
- Leftovers in the shared references are fixed: mentions of the full edition's automatic checks and finding names. Tests 359 → 364.

## 1.10.2 (2026-12-27)

**The directory's policy check refused 1.10.1, so this removes what its message describes.** The finding was "Needs a person's approval". It gives examples (sending data elsewhere, having the user install another plugin, a lasting change to the user's machine) and names no line, so the cause isn't known for certain. None of these passages was new in 1.10.1; all of them were in 1.10.0, which passed. All changes are in the directory edition; the full edition keeps its own steps, which its users chose by installing it.

- **No second plugin.** The README no longer describes the full edition, setup no longer sends anyone to it, and the listing's home and documentation links open this edition's own pages.
- **No lasting changes.** Setup no longer offers to create a scheduled task, and no longer suggests changing a Claude setting (blocking Gmail's send tool). The rule that Claude never sends stays.
- **A Gmail draft only on request.** Notes stay in the folder unless the user asks for a draft in Gmail. PRIVACY.md says the same.
- A test holds these. Tests 358 → 359. The four fixes from 1.10.1 are included.

## 1.10.1 (2026-12-27)

**Fixes from the first run of the directory edition in a fresh session.** The run passed; these are the four things it did less well than it should, plus two small ones found while fixing them.

- **A role is scored before anyone is asked to vouch for it.** Before a note that names a role, Claude opens the posting at the employer, works out the fit and reads whether it looks real, then gives the fit line and the posting's age in the same message as the draft. A possible scam gets no note; a fit below 50 is named before drafting; a posting 60 or more days old comes with a version that asks whether the role is still being filled. Both editions.
- **Checks on a note are written down** (directory edition), in the package's `trace.md` or in `outreach/checks.md`, with the relationship line, so the user can see them. The full edition checks notes with a program.
- **Suggested companies come with recent postings.** "Suggest some" looks at up to eight employers and takes the newest postings first, with each one's age. The directory edition leaves out anything 60 or more days old; the full edition keeps its 30-day limit. With fewer than three, Claude says so and asks for the rest.
- **The career story file names the right phrase** (directory edition): "work on my career story", not the full edition's "work on my master resume".
- **The referral blurb and the numbers check agree** (directory edition). The blurb may carry one approved number, and the check said close ties get none.
- **Claude's sidebar says Plugins now**, not Customize. The install steps, the Gmail lock, the guide and "check my safety" say Plugins first and mention Customize for accounts that still show it.
- Tests 353 → 358.

## 1.10.0 (2026-12-26)

**A directory edition with no code, so the plugin can be listed in Anthropic's plugin directory.** The developer portal validated 1.9.0 and blocked it on a rule its published checklist doesn't list: files that run are accepted only from Verified organizations. Everyone else may submit only Markdown, text, JSON, YAML and images. The full edition is 20 Python scripts, so it can't be listed as it is. This release adds a second edition that can, and fixes the other findings in both.

- **New: `directory/job-search-autopilot`**, eight skills as written instructions only (setup, outreach, tailor, daily-run, apply, interview-prep, offer, coach), a manifest, an icon and a license. No scripts, hooks, servers or installs.
- **What it gives up, said plainly.** Its checks are done by reading: Claude follows written steps (`skills/tailor/references/checks.md`) and records each result in the package's `trace.md`, and tells the user no program verified it. It never submits an application or sends anything: the gates behind the full edition's autopilot are programs, so this edition is co-pilot only. It doesn't open LinkedIn; the user runs three searches and pastes the names back. No dashboard, no Word or PDF builder of its own, no proof page, no feedback report.
- **Same folder, both editions.** It creates the same files with the same names and columns, and the full edition's setup now takes over a folder that has a config but no `tools/` folder. A test writes a tracker row by hand and reads it with `tracker.py`.
- **Built from the full edition where the words are shared.** `scripts/build_directory_edition.py` copies 16 references and the workspace templates, rewriting only the lines that named a script, and fails if a source line it rewrites has changed. `--check` runs in CI. The eight SKILL.md files are written by hand.
- **`tests/test_directory_edition.py` (25 tests)** holds the portal's rule as stated on 2026-12-26: allowed file kinds, nothing starting with `#!`, sizes, no command, script name, credential or `@` in any Markdown file, quoted descriptions, no code outside a fenced block, no placeholder that reads as an HTML tag, an icon of the right size, and the listing fields. Cisco's skill scanner now runs on both editions.
- **The other findings, fixed in both editions:** an icon (a square 1024-pixel PNG, `icon` in `plugin.json`); a privacy policy link (`privacyPolicyUrl`, and a Privacy section in each README); and the setup skill's description, which had a colon that YAML could misread.
- **Two findings stay in the full edition** and are recorded in `docs/directory-submission.md`: "may use a credential from the user's machine" and "contains a download-and-run command". Both most likely come from the word lists `checks.py` uses to recognize a posting that asks for those things; it does neither. They matter only if the full edition is submitted after a Verified request.
- **PRIVACY.md** now says what is handled, who can see it and how long it is kept, for both editions. **SECURITY.md** has a section on the directory edition, including that reading can't see invisible characters in a posting.
- `docs/directory-submission.md` is rewritten for the portal's real form: the new folder and tag, the four data-handling choices and why, and the four statements to confirm.
- Nothing in the full edition's tools changed. Tests 328 → 353.

## 1.9.0 (2026-12-24)

**Know when to change something.** A quiet week is usually bad luck; two in a row are a reason to change one thing. The Coach now says which, built on Huntr's job search guide (Nov 2026, from its users' tracked applications), and two habits after applying and after interviews get stronger. From the reviewed ideas in "Job Search Autopilot: next release candidate".

- **Bad luck or a problem?** `coach.py week` works out the chance of this many applications in a row with no reply, at the user's own rate once there's enough history (else 5%): "20 applications since the last reply: at 5% that happens about 1 time in 3. Likely bad luck: keep going." After two quiet weeks and ten applications, or when the odds drop below 1 in 8, it says to change one thing (fit, resume or how you apply), and the Coach names the lever. Too few applications point to pace first. It goes in Friday's digest and the monthly coach's note.
- **The typical timeline.** Friday's digest shows the day of the search beside Huntr's Q3 2026 medians (first interview around day 52, first offer around day 102); setup and the quick start say to plan for three to four months. `coach.search_started` sets the start when the search began before the plugin.
- **Reply rates by channel, beside published ones.** Employer site, ATS page, job boards, LinkedIn, roles found on Google's job search, and remote vs hybrid and onsite, each compared only once there are enough applications, and labelled as reference points, not rules.
- **Two new levers.** `widen-location`, offered only when 80% or more of recent applications were remote (Huntr: remote-only 3.4% against 5.3% for hybrid and onsite). `apply-then-note`, an opt-in experiment: a note to the recruiter or hiring manager the day you apply, one follow-up 3 days later and a last at 10, instead of the first nudge at 7 (`followups.note_on_apply`, off by default).
- **A thank-you that does work.** After an interview, the draft carries one of: the clearer answer from the debrief's rewrite, one thing they didn't get to say, or an offer of a work sample. Never more than one, never a new claim.
- **Learning from roles you pass on** (new `tools/passes.py`). "Pass on <company>" asks why in a word and records it. After three alike, Claude proposes a rule with what those roles had in common, and keeps it in `profile/criteria.md` only on a yes (`skip` or `lower`); a no holds that reason for 30 days; "forget rule L1" removes it and reopens what it skipped in the last 30 days.
- New config keys: `coach.search_started`, `followups.note_on_apply`. Tests 302 → 328.

## 1.8.1 (2026-12-24)

**LinkedIn's Dec 20 change has happened, and the words now say so.** Setup, the quick start, the plugin README, the setup guide and the pilot kit still told new users to export their connections "before December 20, 2026". Every export since then has names only. They now say to request it anyway: names still feed the network map, sent email and one "who do you know here?" question fill in companies, and anyone who kept an older full export should use that one. The code already switched by date; only the words were out of date.

- A test fails if anything shipped presents Dec 20, 2026 as still to come.
- Tests 300 → 302.

## 1.8.0 (2026-12-16)

**Telegram removed: none of the plugin's scripts can reach the internet.** Telegram was the only part that could, and nearly everything a security review flags came from it: the only network code, the only key the plugin kept, the only thing it could install outside the folder (a Mac background job), and the hardest setup step. The morning digest now comes as a Gmail draft or a phone notification from the Claude app.

- **Gone:** `tools/notify.py`, `tools/setup-telegram.command`, the `outbox/` folder, the `notifications.telegram` setting, and Telegram in setup, the daily run, the digest, the dashboard, the health check, the READMEs and the guide (step 6 is now "Get the morning notification"). There is nothing left to double-click.
- **A clean way out for folders that had Telegram:** `python3 tools/safety.py retire-telegram` lists what it left (the old tools, including copies in `tools/_old-*`, the bot's key in `settings/telegram.json`, the setting) and deletes them only with `--yes`, then gives the two steps only the user can do: delete the bot with `@BotFather`, and remove the old Mac background job from `~/Library/LaunchAgents` if they ever added it. Setup's 1.8.0 upgrade runs it with the user's yes, and runs the notifications step if Telegram was their only channel. Also on "remove Telegram".
- **Check my safety** now expects no tool to reach the internet, and names any Telegram leftover. The Mac background job can't be seen from Claude's workspace, so the check also reads its trace in the folder: once its script is gone, the job writes an error line to `outbox/agent.log` every 10 minutes until it is removed.
- **Pinned in tests:** no tool may import networking code (the allowlist is now empty), no `.command` or `.sh` files, nothing writes to the home folder; `api.telegram.org` and `www.apple.com` left the address list. SECURITY.md, PRIVACY.md, the audit guide and the directory answers say the same.
- Tests 296 → 300.

## 1.7.1 (2026-12-16)

Easy to check, not just to trust. People are rightly wary of AI plugins that read their inbox: in February 2026 a Snyk audit of 3,984 agent skills found critical issues in 13.4% of them. This release makes what Job Search Autopilot can do checkable by anyone, and blocks the one way an AI assistant is most likely to be misused: text in a posting or email that tries to give it orders.

- **Check my safety.** `tools/safety.py check` compares your tools with the release's fingerprints (`tools/fingerprints.json`), shows which can reach the internet (only the Telegram sender), anything installed outside the folder, whether a Telegram token has strayed, and the outbound log: every Gmail draft, Telegram message, autopilot submission, published page and feedback report, with a date and a label but never the content (`safety.py log`). `safety.py remove` says how to remove everything. The health check gets a Safety line.
- **Lock Gmail.** Setup's new one-minute safety step (also first in the ten-minute start's daily steps) asks you to set Gmail's send tool to Blocked in Claude's connector permissions, so even a tricked Claude can't email anything out. **Local-only mode** (`safety.local_only`) turns off Telegram, autopilot, Gmail drafts and publishing.
- **Text that tries to give Claude orders.** `checks.py posting` now raises ACTION lines (and exits 1) for requests to send data out, open a link that carries data, run a command or read private files, including text hidden in white or zero-size type, HTML comments and invisible Unicode tag characters; `checks.py legit` calls them a possible scam, which blocks the package and autopilot. Every email the run acts on goes through both checks. Every skill that reads outside text carries the same rule. A made-up test set of eight attacks and two look-alikes (`tests/fixtures/redteam/`) runs on every change; on a field test of 82 real job postings the new check raised no false alarms.
- **Pinned down in tests.** `tests/test_security.py` fails the build if any file but the Telegram sender imports network code, a new file starts other programs or uses a shell, code is built at run time, a new web address appears, a skill tells Claude to fetch and run code, or a file holds invisible or direction-changing characters.
- **Checks on every change:** CodeQL, Bandit (medium and up fail the build) and Cisco's open-source skill scanner, weekly as well. Bandit's one high finding, literal invisible characters in `checks.py`, is fixed (written as escape codes). The skill scanner rates all 12 skills safe (no critical or high findings); SECURITY.md explains the medium and low ones that remain, and each skill now states its license. CodeQL's first run listed 11 alerts: six fixed, five reviewed and explained in SECURITY.md. GitHub Actions are pinned to commits; Dependabot proposes updates.
- **Signed releases.** Each release's zip and guide carry a build-provenance attestation (`gh attestation verify job-search-autopilot.zip --repo gehrm-ca/job-search-autopilot`), and `SHA256SUMS.txt` lists the fingerprints of the zip, the guide and every tool.
- **The Telegram background job is opt-in:** off by default, added only with `notify.py install-agent --yes`, and listed by "check my safety". The Telegram call checks its address before every request.
- **SECURITY.md** (what it can do, where data goes, how to report a problem, how to check a release) and `docs/audit-guide.md` (a two-hour review for someone technical). The Gmail notes no longer say the connector can't send: on many accounts it can, so setup now blocks it instead.
- New config block: `safety`. Tests 269 → 295.
- After release (repository only, nothing to update): `scripts/build_zip.py --compare` checks a release zip file by file against a checkout of its tag. SECURITY.md said a rebuild gives the same bytes; it gives the same files, but zlib builds compress differently.

## 1.7.0 (2026-12-14)

Get in through people, start in ten minutes, and be found. Referrals are about 1% of applications but about 18% of hires (Ashby, 2026), and roles draw hundreds of applications each, so this release puts the people first.

- **The access engine.** `tools/paths.py` builds a network map (`data/network.csv`) from the LinkedIn export (a full export kept from before December 20, 2026, plus names-only exports after it), a read-only scan of sent Gmail (names and email domains only), the employers and schools in the career story, and the people the user names. Ties run close, colleague, emailed, acquaintance, alumni, connected; the user changes one in a word (`paths.py tie`), says who works where (`paths.py where`), and a tie pass (`paths.py people`) turns LinkedIn-only connections into real ties. `paths.py best` gives the best way into each company with the reason ("worked together at Northgate Bank, 2017 to 2020; you emailed 6 times, last in June 2026"): a warm tie there, then someone who can introduce, then alumni and connections, then the recruiter. With no path, it says so and suggests the cheapest warm route, including a LinkedIn alumni search.
- **Asks before applications.** Each run starts with replies and interviews, then up to `access.asks_per_day` asks (3), then applications with a path, then at most `access.cold_per_day` cold applications (2), only when nothing warmer is ready. A light week keeps the asks. Three ask shapes (a referral with the posting link and a three-line blurb, an intro written to be forwarded, a 15-minute catch-up with no ask) plus a no-ask reconnect, each under 120 words and checked by `checks.py note --kind`. Each ask is tracked (`data/asks.csv`), holds its role's package, gets one nudge after `access.nudge_days` business days and never two, and a thank-you whatever the outcome. Up to `access.revive_per_week` reconnect notes a week for real ties quiet for a year.
- **Conversations started** (answered asks and employer replies) is the leading measure: the digest's first line, a dashboard tile, the Coach's note and a new `more-asks` lever.
- **The ten-minute start.** New users give five inputs (resume, the role in a sentence, three companies or "suggest some", where, one must-have) and get one package that passes every check for a current posting, plus who they know at the three companies. The resume's numbers become approved numbers in one confirmation (`tools/quickstart.py`). Nothing is scheduled on day one; the rest of setup arrives as one step of five minutes or less in each digest, skippable, and `doctor.py` lists what's left. "Show me with sample data" opens the demo dashboard. Existing users never see the short path.
- **Be found.** A new be-found skill: a LinkedIn profile pass written as before and after (`profile/linkedin-edits.md`), checked by `checks.py profile` (up to ten terms the postings use and the corpus backs, and anything that would reveal a quiet search); a proof page of three or four case studies (`tools/proof.py`: a self-contained page and a PDF, checked like a package, the current employer hidden in a quiet search, published only where and when the user chooses); a recruiter who writes first leads the replies (source "they reached out") with a reply that says what the user wants, offers times and asks two questions; and two optional weekly LinkedIn numbers (`review.py visibility`) give the Coach a trend.
- **Reach.** A counts-only outcome card for pilot users (`feedback.py outcome`), a README that leads with getting in, an updated how-it-works diagram, a "When setup gets stuck" FAQ (README, guide and health check), a pilot kit and the directory submission answers (`docs/`, not submitted).
- New config blocks: `access`, `found`, `quick_start`. Privacy: the network map and asks keep no email addresses or message text, "send feedback" never reads them, and a quiet search leaves the current employer's people out. Made-up fixtures: a 400-person network in both export formats, 60 emailed people, three quick-start personas, profile edits and a proof page. Tests 225 → 269.

## 1.6.1 (2026-12-14)

LinkedIn's connections export loses each connection's company, title and email on December 20, 2026 (names, profile links and connection dates stay). This release makes sure users keep a full copy in time and that a names-only file doesn't silently match no one.

- **Export before December 20.** Setup's LinkedIn step, the README, the setup guide, `doctor.py` and (until that date) the daily digest tell users to request the full Connections export now. `match_connections.py --status` says whether a full export is on file and how old it is (older than 60 days: ask for a fresh one).
- **Keep the full export.** The matcher moves `inbox/Connections.csv` to `data/private/Connections-<date>.csv` and keeps it, instead of suggesting deletion, and reads that copy when the inbox is empty. `data/linkedin-export.json` records what was read.
- **Names-only files are explained.** A file with no companies gets a plain explanation and the next step (an earlier export, or saying who works where), not "0 matches".
- A later names-only read keeps using the full export kept earlier. Tools honor `JSA_TODAY` for tests. Tests 220 → 225.

## 1.6.0 (2026-12-13)

Set it up first: the frameworks that make an interview answer easy, a debrief short enough to happen, and a stricter question check. From real interview debriefs (the missed case answers lacked a default setup, and most debriefs never happened) and a review of popular PM interview frameworks.

- **Frameworks, used not named.** A new reference (`interview-prep/references/frameworks.md`) and a file in every job-search folder (`interviews/frameworks.md`) that grows. The starting set: a segment grid for cases with more than one kind of customer, an answer line in the unit they asked for, a live spreadsheet layout, root-cause branches for a metric drop (MECE, used silently), the depth ladder for product answers (the obvious point, why, why this product, so what; credited to Alex Rechevskiy), a tech sketch for "a product you led", an enabler and one screen for discovery prompts, the cut line for prioritization (RICE as a rough scale, never the answer), a How line before each behavioral story and a learning line after it (the "how" and "learning" steps of SHARE and SAIL), and a plan for hiring-manager meet-and-greets.
- **In guides and drills.** Case, product and behavioral round guides get a "Set it up first" section worked on the company's likely prompt, and the walk-in card a Set up first line. Drills score the setup first (no setup caps Structure at 3) and tag how deep each product answer went (stopping at level 2 caps Relevance at 3). Stories in the story bank carry a How line and a learning line. Every debrief and drill ends with "What setup, laid down in the first two minutes, would have made this easy?", and the answer goes into the frameworks file.
- **A 60-second debrief.** The morning after an interview with no debrief logged, the digest asks three questions: how it went (1 to 5), the question that threw you, and the setup that would have helped. `tools/coach.py debriefs` finds them; `coach.py quick-debrief` logs the answers, ticks the schedule and adds the setup to the frameworks file. A 1 or 2 gets one offer of the full debrief. The Coach gains a `setup-first` lever.
- **A stricter question check.** "What does success look like in the first 90 days?" no longer passes: a time span isn't an anchor, and phrases every interview shares don't count. Facts from the guide's own research sections (who you're meeting, the company overview) do. Follow-up lines and table cells are read on their own. New in `checks.py guide`: MISSING SECTION 'Set it up first' for case, product and behavioral rounds, and FRAMEWORK NAMED when an acronym or "my framework" turns up in something the user will say.
- Tests 213 → 219.

## 1.5.1 (2026-12-08)

From candidate feedback that the questions to ask were too generic.

- **Questions to ask, tailored.** A new reference (`interview-prep/references/questions-to-ask.md`) distills the widely used "best questions to ask" lists into patterns for each person in the room: recruiter, hiring manager, peer, skip-level or founder, cross-functional partner, direct reports, panel. Every question now rests on an anchor (a posting phrase, a product, a metric, a news item, the interviewer's own work), is written for the person who'll hear it (two or three per named interviewer), and says why it's worth asking and the follow-up. The guide check flags a question with no anchor (GENERIC QUESTION).
- **Fresh, dated sources.** A new research ladder (`interview-prep/references/sources.md`): the recruiter's own word, then the company's current pages ("how we hire", careers, blogs, filings), then recent posts by the people hiring, then candidate reports from the last 12 months (counted and dated, generic boilerplate left out), then guides and news. Process reports older than 24 months are left out.
- **The company prep sheet** now opens with a one-page company overview, a role summary (the job, the team and reporting line, responsibilities, must-haves against the user's fit, how success is measured, why it's open, pay and location) and the interview process (what the recruiter or company says, what recent candidates report, this round's place in it, what's unclear). The guide check flags a sheet missing them, undated sources, and process reports older than two years.

## 1.5.0 (2026-12-07)

Built from the user panel's "Next" list and the Coach idea; the requirements are in the project's 1.5 requirements doc, and every requirement ID has a test.

- **The Coach** (new `coach` skill and `tools/coach.py`). Once a month (or on "coach me") it finds the one stage where the search stalls most: finding roles, applying, hearing back, first calls, interviews or offers. Each stage is compared with the user's own numbers and, where one exists, a published reference with its source (`tools/coach_benchmarks.json`: Huntr's 2026 reply rates, Ashby's interview-to-offer rates); stages with no published figure use a target the user can change. It names the levers that move that stage, proposes one experiment, starts it only on a yes, logs any setting it changes and puts it back at the end unless the user keeps it, and reports results with their sample sizes ("too early to say" when small). The coach's note is at most 250 words; the dashboard's Insights view opens with a Coach block. It reads interview debrief scores to aim the drills.
- **Your situation.** A setup card (and "update my situation") fills a new `situation` block: work authorization and sponsorship, start date and transition window (SkillBridge), clearance and its status, a career break, a quiet search, a career change, part-time. New `checks.py match` turns it into knockouts (no sponsorship when it's needed, a higher clearance, an excluded company, full-time only), pluses (sponsors, a clearance they hold, SkillBridge) and notes (start date, AGE-CODED wording, long processes, unpaid take-homes). Forms answer from it. A quiet search sends generic phone and Telegram previews and leaves the current employer out of matches. New references: a career break, veterans (with a starter acronym list) and federal jobs on USAJOBS.
- **Honest packages.** PADDED flags a resume bullet naming things its role's corpus entry doesn't hold. LEARNING keeps skills marked "learning" in the corpus off the resume. ACRONYM flags acronyms on the user's "explain or replace" list. The Not claimed list catches product names listed without a cue word (Storyline, Captivate) and lowercase tools from a starter list (`settings/skills-lexicon.txt`). Resume rules scale bullet length and page count to the corpus. The fresh-eyes review is recorded in trace.md, and new `checks.py ready` won't let autopilot submit without one dated today.
- **The digest.** One order everywhere; a Skipped line every day with the reasons and any skip worth a second look (`tracker.py skipped`); a plain-language style (`notifications.digest_style`); drafts below a fold that doesn't count toward the word limit; HTML email (`tools/render_digest.py`); a closing line built from what's actually actionable.
- **Follow-ups by value:** interview check-ins first, closes last and collapsed to one line, and `tracker.py close-quiet` to close the quiet ones in one go.
- **Autopilot shows its work:** `submitted.md` records every answer as sent; free-text answers are checked like a note (`--channel answer`); a submit log (`tracker.py submit-intent`, `submit-outcome`, `submits --open`) means a run cut off mid-submit is settled, never resubmitted blind.
- **Pace:** a real light week (`review.py light-week start`: half the cap, no new LinkedIn pages, interview prep unchanged, ends by itself) and "N jobs a week" in one phrase (`review.py set-pace N`). The autopilot hint counts only packages the plugin built.
- **Insights:** no double-counting when two views split the same applications the same way; a first-or-repeat view per company; "a hint" or "a pattern" by sample size.
- **Interview prep:** deadline-bound invites (one-way video, assessments, AI interviewers) are prepped the day they arrive; AI-interviewer and one-way-video drill sets; a story bank sized to the corpus; the guide check allows the posting's own numbers about the employer and never-say reminders.
- **Smaller gaps:** plain words first in setup; the interview-ready checklist is kept and shown again before the first interview; note shapes for alumni, former professors and event contacts; paste-ready answers when no browser is available; a checklist when criteria change; file names use the name on the resume; the cooldown compares teams, not generic title words; updates keep a role's skip reason, and a re-found title is flagged as a possible repost.
- New config keys: `situation`, `coach`, `checks.padding_words`, `scoring.clearance_bonus`, `scoring.takehome_hours`, `notifications.digest_style`, `pace.light_week_until`, `setup.interview_ready`. New files: `profile/acronyms.md`, `settings/skills-lexicon.txt`, `data/experiments.csv`, `data/submits.csv`, `coach/`. "continue setup" adds them without changing your values.

## 1.4.1 (2026-12-07)

Fixes from a panel of six simulated job seekers (a new grad on OPT, a laid-off engineer, a returner after a career break, a career changer, a quiet search while employed, a veteran); the kit and the report are in `evals/panel/`.

- **Honesty checks close their gaps.** The package and note checks now read spelled-out counts ("twelve direct reports") and small numbers, never read H-1B or GS-12 as numbers, and allow a number from the posting only in a sentence about the employer ("your 40 clinics"), not as the user's own result. New CRED finding for a certification, license or clearance the user doesn't hold or holds expired. GRAD YEAR now covers every resume section, and new OLD ROLE flags detailed roles older than `resume.years_of_history`. New `checks.py resume <file>` runs all of these on a master resume; setup runs it before showing one.
- **Never-say lists work as written.** A new `## Confidential (always checked)` section in about-me.md for names that must never appear (a current employer in a quiet search, an NDA client). Email addresses, domains and parenthesized names in any never-say line are checked; "Never claim X" rules match close wording ("P&L owner" for "Never claim P&L ownership"), except in a sentence that names the gap; a later quote after "say" or "use" is the replacement, not a ban. Lines up to eight words are phrases. `doctor.py` lists lines no check can catch.
- **Is this real?** runs on every posting and recruiter email before the knockouts, with the whole email including headers, and catches more: fees with a dollar amount, starter kits, relabeling and forwarding packages, requests for a date of birth or military ID, "no interview needed", multi-level marketing wording, and "verify your clearance" requests. Field-tested on 82 real postings with no false positives.
- **Referral holds start when the ask is sent.** `tracker.py hold` records a drafted ask with no clock; `referral --status asked` (or the email sync seeing it sent) starts the hold. Autopilot never submits a row with a referral ask; the user applies. Referrers are thanked when the referral goes in and again at the outcome.
- **A skip can be undone.** Moving a Skipped row forward works and is recorded in its notes, instead of being silently ignored.
- **Offers compare against the right numbers.** New `offers.base_target`; `total_comp_target` is only a total-pay target. The floor is checked before the target, each offer's base is compared with the target base, `offer_compare.py` warns when a target is below its floor, the pay-band item needs both band_min and band_max, and a bonus can be a percent ("10%").
- **One response rate.** Tracker stats, the week review, insights and the dashboard share one definition (a screen or later, or a no after a conversation), and recruiter-initiated (Inbound) rows are counted apart. Insights need at least two answers in the better group before calling it a pattern.
- **Replies have deadlines.** New `reply_by` column: `tracker.py replies` says "due in 2 days" and sorts soonest first. One draft per person per day; reply windows come from a new "Usual availability for calls" line in about-me.md (or a placeholder); replies with no package live in `applications/_inbound/<Company>/notes/`. The digest order is Offer, then Reply today.
- **Today's plan in one place.** New `tools/run_plan.py`: limits, rest day, lookback (from the run log when `last_run` is empty) and career pages. When none of the user's run days is a career-page day, the first run of each week reads them. `log-run` records the profile and career pages, validates its numbers and documents every option.
- **Smaller fixes.** Per-company limits count packages waiting to be sent and say when the limit eases; Indeed `viewjob` links and employer `/careers/<slug>` pages count as single postings; a short but complete posting passes the THIN JD check (or `Allowed: short posting` in trace.md); credential requirements join the Not claimed list; job-search terms (OPT, H-1B, GS-12, Login.gov) never do; the note check no longer flags banned phrases inside longer words or attachments; `doctor.py` reads the last run from the run log, counts only dated roles, shows rest days and names run sizes. A bullet's dash is no longer read as a minus sign, and "14 years building" is 14 years.
- Autopilot submits only after a fresh-eyes review of that package on that day.
- New config key: `offers.base_target`. New tracker column: `reply_by`. "continue setup" adds both and walks through the about-me additions.

## 1.4.0 (2026-12-07)

Built from what job seekers say goes wrong in 2026: silence after applying and after interviews, too many applications for too few interviews, AI-sounding writing, surprise interview formats, and burnout.

- **Reply today.** Employer messages that ask you for something (times, a document, an answer) are marked `needs_reply` during the email sync, get a drafted reply, and lead the digest and the dashboard until you've answered. New tracker column `reply_due` and command `replies`; `doctor.py` lists anything waiting.
- **Follow-ups by stage.** `tracker.py followups` now names the next step for every open row: a nudge 7 days after applying, a check-in 5 business days after an interview, one last note at 12, a suggestion to close the row as Ghosted when it stays quiet, and an optional feedback ask after a no that followed interviews. New `followups` config block. New note shapes: reply to a recruiter (with the process questions: rounds, timeline, take-home, AI use, pay band), post-interview check-in, last note, after a rejection, and former employer.
- **Per-company limits.** `tracker.py company` returns OK, SAME REQ, LIMIT or COOLDOWN: at most 2 open applications per company in 60 days, never the same role twice, 90 days after a no for a similar role. Scoring treats anything but OK as a knockout, unless someone there referred you or reached out. New `volume` keys.
- **Pace.** `review.py pace` compares the week with targets you set (`pace`: applications and people reached; a ceiling, not a quota), counts no's in the last two weeks and skipped runs, and suggests keeping going, stopping for the week, or a light week. It's in Friday's scorecard and the review. Rest days (`pace.rest_days`) only sync replies and interviews.
- **What's working** (new `tools/insights.py`): once a month, answer rates by where you applied, who got you in, fit, the "Is this real?" read, days from finding to applying, cover letter or not, and source, using only applications old enough to have had an answer and only groups big enough to compare (`insights`). Suggestions go to you for a yes; nothing changes on its own. A low answer rate after 30 applications brings a suggestion of three adjacent titles.
- **AI TELL.** The package and note checks flag phrases that read as machine-written ("delve", "proven track record", "in today's fast-paced world" and similar). Hiring managers say they spot them; candidates are rewriting to avoid them.
- **Interview formats.** New `interview-prep/references/formats.md`: AI interviewers, one-way video, identity checks, in-person rounds and take-homes, plus the process questions to ask early. The walk-in card gets a Format line; setup shows an interview-ready checklist once.
- **Former employers.** Setup asks which past employers you'd return to; they become tier-1 targets, and `former-employer` access adds `scoring.former_employer_bonus` (5).
- **Resume privacy.** `resume.graduation_year` ("auto" leaves years older than 15 off; "hide"; "show") is checked as GRAD YEAR, and `resume.years_of_history` keeps older roles to one line.
- **Optional pay rule.** `scoring.require_pay` skips postings without a pay range.
- **Sources and context.** Hiring Cafe as an optional source (`sources.hiring_cafe`); a layoffs and WARN-notice line in company prep sheets and offer decisions; Levels.fyi and posted ranges as evidence for a counter.
- **Plan line.** Setup records your Claude plan (`claude_plan`), and `doctor.py` says whether the run size fits it.
- The dashboard's Follow-ups block shows replies first, then each row's next step by stage.
- A reply in a live thread (a `Subject: Re:` line, or "reply" in the file name) may name days; the day-word check still applies to cold notes.
- The repository README now shows how the system works: a diagram of the daily run (light and dark), a flow of one role from found to offer, and the dashboard.
- New config keys: `claude_plan`, `followups`, `pace`, `insights`, and additions to `volume`, `scoring`, `sources` and `resume`. "continue setup" adds them without changing your values.

## 1.3.0 (2026-12-07)

- **Is this real?** Every shortlisted posting gets a read before any work goes into it: `checks.py legit` reports Looks real, Unclear, Likely ghost or Possible scam, with each signal and its innocent reading. Ghost signals: age, a repost of a title already in the tracker, evergreen "talent community" wording, a posting missing from the employer's own site, an agency hiding the employer, and no pay range where the law usually requires one. Scam signals: fees or equipment purchases, checks to deposit, gift cards or crypto, reshipping and task-pay work, requests for an SSN, bank details or an ID photo, chat-app interviews, free email addresses. Employers' own scam warnings and negated sentences ("we will never ask for…") don't count. Likely ghosts are recorded as Found; possible scams are skipped and named once in the digest, and the package gate blocks them. Unsolicited recruiter emails get the same check before they count as inbound.
- **Apply at the source.** Job-board and LinkedIn listings are confirmed on the employer's careers site or ATS first, and the package and application use the employer's posting. Google Jobs joins the sources (its "Apply on <employer>" links). `checks.py link` now says whether a link is the employer's, an ATS or a job board. The tracker records `employer_url` and `applied_via`, and the Friday scorecard compares response rates by where you applied.
- **Autopilot no longer submits on LinkedIn**, and Claude no longer fills in Easy Apply in either mode: LinkedIn's rules prohibit automated tools on its site. A LinkedIn-only role gets paste-ready answers in `answers.md`. Upgrading removes LinkedIn from `autopilot.allowed_sites`; `doctor.py` flags it if it comes back.
- **Offer stage** (new `offer` skill, `tools/offer_compare.py`, `data/offers.csv`): the nine things to get in writing, a comparison (annualized, first-year and four-year value, equity discounted by type, against your floors in the new `offers` config block), the ask for more time, speed-up notes to other processes, one counter, a decision memo on request, and the accept and wind-down steps. Offers lead the digest while open; `doctor.py` warns three days before a deadline.
- **Referral first.** At the companies in `referral_first.tiers` (tier 1 by default), when you know someone there, the run drafts the referral ask and holds the package for `referral_first.hold_days` (2) before applying either way. New tracker commands: `hold`, `referral`, `holds` and `thanks` (a thank-you to each referrer once the role has an outcome).
- **The Not claimed list.** `checks.py ledger` lists posting terms (tools, systems, certifications, named skills) that your career corpus doesn't back. They stay off the resume; each gets an honest "if asked" answer under `## Not claimed` in the package's `trace.md`, shown to you before you apply, used for screening questions and fed to interview prep. The package gate fails on a missing list (LEDGER) or a resume that uses a listed term (CLAIMED).
- New outreach shapes: thank the referrer, speed-up note, ask for more time, withdrawal.
- Tracker columns added: `legit`, `employer_url`, `applied_via`, `referrer`, `referral_status`, `referral_date`, `hold_until`, `referrer_thanked`. Existing trackers gain them on the next write, keeping every row.
- Credit: career-ops (MIT, github.com/santifer/career-ops) showed the "signals, not accusations" framing for posting legitimacy and the confirm-at-the-employer step.

## 1.2.1 (2026-12-06)

- **Removed the employer AI-rule stop** added in 1.2.0. Tailoring, applying, notes and interview prep no longer skip an employer whose posting or recruiter asks candidates not to use AI tools. Those rules are aimed at live, real-time help during interviews, which this plugin doesn't do; it helps candidates prepare, as any coach or friend would, and the candidate reviews and owns what they send. Employers use AI in screening too, so stopping only the candidate's side was one-sided. Unchanged: Claude never records, transcribes or assists during a live interview.
- The sample posting with that rule now tests the hidden-character check and a fit skip instead.

## 1.2.0 (2026-12-06)

- **Install from GitHub.** The repository is a plugin marketplace: Customize › Plugins › Add marketplace › `gehrm-ca/job-search-autopilot`. New versions arrive with **Update**; the zip stays available on each release.
- **"send feedback"** (new `feedback` skill and `tools/feedback.py`): a short bug report or idea with emails, phone numbers, links, folder paths, the user's name, contacts and tracked companies removed. The user sees it first; it goes as a Gmail draft to the maintainer they name, or as a GitHub issue they paste. No tracking.
- **Week-one review** (new `review` skill and `tools/review.py`): seven days after setup the digest suggests "review my first week", a 10-minute tune-up of criteria, thresholds, run size and co-pilot or autopilot, using what the search found, skipped and sent. Setup can also book a one-time reminder. `doctor.py` lists it when due.
- **Employer rules on AI.** When a posting, form or recruiter asks candidates not to use AI tools, tailoring, applying and interview prep stop and say so; the run lists the role for the user to apply on their own.
- **License and disclaimer.** MIT license; setup, the README and the guide say plainly that results aren't guaranteed and the user reviews what they send.
- **Release test set.** A made-up person, five sample postings (one with a line aimed at AI tools, one needing a clearance, one with an employer AI rule and hidden characters, one alert snippet), a clean package and a deliberately broken one, with automated tests for every tool, a privacy scrub, version checks and `RELEASE-EVAL.md` for Claude to run before each release.
- **Fix:** the tools now run on Python 3.9 as setup promises (a type annotation needed 3.10).
- New config blocks: `review` and `support`. "continue setup" adds them to existing folders.

## 1.1.0 (2026-12-06)

- The never-say list in `about-me.md` is checked in every resume, cover letter and note (`checks.py package` and `checks.py never`), with a per-package `Allowed:` line.
- Portfolio and work links in the resume header; email and web addresses are clickable.
- Run sizes (light, standard, deep) and a plain note on plan usage.
- Interview prep: company prep sheets, round guides with a walk-in card, drills and debriefs (`interview-prep` skill, `build_guide.py`).
- "check my setup" (`doctor.py`).

## 1.0.1 (2026-12-04)

- Scheduled runs need "Require this computer"; a reminder fallback when it isn't offered.
- The email digest is a Gmail draft (the connector can't send).

## 1.0.0 (2026-11-30)

- First version: setup interview, master resume, daily run, tailoring, outreach drafts, apply, tracker and dashboard, Telegram notifications.
