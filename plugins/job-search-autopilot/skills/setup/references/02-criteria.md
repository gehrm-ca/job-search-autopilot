# Phase 2: what they're looking for (about 15 minutes)

Goal: `profile/criteria.md` that a stranger could score a posting against, `profile/target-companies.csv`, and search terms the daily run uses.

## 1. Propose lanes from the resume

A lane is one role family the search runs in parallel (most people have one or two; three is the maximum worth running). From the resume, propose up to three, each with 3 to 6 titles and a seniority floor, for example:

- A: Product management. Titles: Senior Product Manager, Group Product Manager, Principal PM. Floor: Senior.
- B: Program management. Titles: Senior Program Manager, Technical Program Manager. Floor: Senior.

Ask with one multi-select card ("Which of these should the search cover?"), then let them edit titles and floors in plain text. Ask which titles are too junior or simply wrong ("never propose"). If they can't name a role, or none of the lanes appeals, follow `not-sure.md` and come back with what they pick.

## 2. One card for the shape of the job

AskUserQuestion, up to four questions:
1. **Work model** ("Work model", multi-select): "Remote" / "Hybrid" / "On-site".
2. **Company size** ("Company size", multi-select): "Startup (under 200)" / "Growth (200 to 2,000)" / "Large company" / "Public sector or nonprofit".
3. **Employment type** ("Job type", multi-select): "Full-time" / "Contract or interim" / "Contract-to-hire" / "Part-time".
4. **Urgency** ("Timeline"): "Exploring, no rush" / "Within about 3 months (Recommended)" / "As soon as possible".

Then in plain text, one topic at a time:
- **Location:** home base; for hybrid or on-site, which cities and how many days a week; relocation; time zones they can work.
- **Pay:** base floor, target, and a total-compensation floor for when the base is lower; an hourly floor if contract is in scope. Explain that the floor is private: it filters roles and is never typed into a form.
- **Industries:** where they want to be, where they're open, where they won't go. Suggest two or three adjacent industries their background fits, and say why.
- **Deal-breakers and must-haves:** anything that kills a role (travel above some level, on-call, a specific company, a hard requirement they can't meet such as a certification or clearance).
- **What matters most:** a card ("Top priorities", multi-select, they pick up to three of four shown, plus free text): "Pay" / "Scope and growth" / "Mission and product" / "Manager and team". Mention flexibility, stability and brand are also options via the free-text box. Record the ranked top three; they become tie-breakers, never filters.

## 2b. Your situation (one card)

Say it in one line first: "A few questions about your situation, so every match and form answer fits it. Skip any that don't apply." Then AskUserQuestion, up to four questions, plain words only:
1. **Work authorization** ("Work permit"): "I can work here without sponsorship" / "I'll need sponsorship now" / "I'll need it later (for example after OPT)".
2. **Start** ("Start date"): "Within 2 weeks" / "In about a month" / "Later: I'll give a date" (also asks about a transition program such as SkillBridge, with its window).
3. **Clearance** ("Clearance"): "None" / "Public Trust" / "Secret" / "Top Secret or higher" (then ask whether it's active and when it was last confirmed).
4. **Anything else that shapes the search** ("Also true", multi-select): "I'm employed and searching quietly" / "I'm changing careers" / "I'm coming back after a break" / "I want part-time".

Write the answers to the config's `situation` block (read-modify-write): `work_authorization`, `availability`, `clearance`, `quiet_search`, `career_change`, `career_break`, `hours`. Never guess a field; leave it empty. Then, only for what they picked:
- **Quiet search:** set `quiet_search.enabled` and `current_employer`: its postings are skipped and its people are left out of connection matches automatically (the resume still names it, as it should). Put their work email and anything else that must never appear in the about-me's `## Confidential (always checked)` section. Phone notification previews become a generic line. Remind them once, in three short lines: don't run the search on a work device or work network; set LinkedIn's Open to Work to recruiters only, or off; give references only after an offer.
- **Career change:** propose three adjacent titles their corpus supports, with the evidence for each ("You've designed and run training for 120 teachers a year: Instructional Designer"). Add the ones they pick as their own lane. Associate and Junior titles stay in for them (no default exclude words). To look wider than the corpus suggests, offer `not-sure.md`.
- **Career break:** ask for the dates and the one line they're comfortable showing ("Family caregiving, 2019 to 2024"). Nothing more: the reason is theirs. The corpus interview skips the break unless they open it.
- **Veteran or transitioning service member:** copy the starter list from the tailor skill's `references/veterans.md` into `profile/acronyms.md` ("Explain or replace"), and let them move any their field knows to "Use as is".
- **Part-time:** set `hours.type` and the weekly maximum.

"Update my situation" at any time reruns this card.

## 3. Target companies

Propose 25 to 40 companies across tiers, using what they said plus a few web searches for companies in their industries, size and location that hire their titles. For each: company, tier (1 = dream and actively hiring their title, 2 = strong fit, 3 = worth watching), careers URL, the ATS if visible (Greenhouse, Lever, Ashby, Workday and so on; a Greenhouse or Lever board URL is the best source), and one line on why. Verify careers URLs with a fetch before listing them; never compose a URL you have not opened.

Show the list as a table and ask them to strike, add and re-tier. Write `profile/target-companies.csv` (columns: company, tier, careers_url, ats, why, notes). Add their current employer to `profile/match-exclude.txt` if they are employed.

Former employers: ask which past employers they'd go back to (applications to former employers draw interviews about twice as often, and former managers and teammates are a fast way in). Add each as tier 1 with "former employer" in `notes`; access for their roles is `former-employer`, which adds `scoring.former_employer_bonus` to the score. Any they'd never go back to go in `profile/match-exclude.txt`.

## 4. Search terms

From the lanes, write a "Search terms" section at the end of `criteria.md`:
- **Title keywords** per lane, as a LinkedIn-style boolean string: `("senior product manager" OR "group product manager" OR "principal product manager")`.
- **Exclude words**: their never-propose titles. Add `NOT (intern OR associate OR junior)` only for experienced searchers: early-career users, career changers and service members in a transition window keep them (SkillBridge roles are often titled Intern or Associate).
- **Locations** as job boards spell them, plus "Remote" with the country.

## 5. Volume defaults from urgency

Set `volume.cold_apps_per_week` in the config: exploring 5, about 3 months 10, as soon as possible 15. Explain the reason in one line: cold applications draw replies far less often than applications where someone inside knows their name, so the search caps cold ones and never caps ones with a person.

Per-company limits, in one line: "The search won't apply to more than 2 roles at one company in 60 days, never to the same role twice, and waits 90 days after a no for a similar role, unless someone there invites you." Change `volume.max_open_per_company`, `volume.company_window_days` or `volume.reapply_after_rejection_days` only if they ask.

Pay transparency: ask whether roles with no posted pay range should be skipped ("Posted pay"): "Keep them, estimate the pay (Recommended)" / "Skip roles without a posted range". Set `scoring.require_pay`.

Weekly pace: a target to stop at, not a quota. Ask ("Weekly pace"): "8 applications and 5 people a week (Recommended)" / "5 and 3 (lighter)" / "12 and 8 (full-time search)". Set `pace.weekly_target_applications` and `pace.weekly_target_people`. Mention in one line that they can name rest days with no new search ("no search on weekends").

Digest style: ask ("Digest"): "Plain words (Recommended for a first search)" / "Standard (I know the terms)". Set `notifications.digest_style` to `plain` or `standard`.

Referral first: say in one line that for tier 1 companies, when they know someone there, the run drafts a referral ask and holds the application for two days so the referral can land first, then applies either way. Ask ("Referral first"): "Tier 1 only (Recommended)" / "Tier 1 and 2" / "Off". Set `referral_first` (`enabled`, `tiers`) in the config.

## 6. Write

Fill `profile/criteria.md` completely (every section; "no preference" is a valid entry). Copy the pay answers into the config's `offers` block as numbers (0 when they gave none): base salary floor → `base_floor`, target base → `base_target`, total compensation floor → `total_comp_floor`, and `total_comp_target` only when they named a total-pay target (a target base never goes there). The offer stage compares offers against them. Set `setup.criteria` to true and rebuild the dashboard.
