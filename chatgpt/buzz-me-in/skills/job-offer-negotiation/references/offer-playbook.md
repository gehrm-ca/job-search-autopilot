# Offer playbook

What happens from the first mention of an offer to the first day of the new job. Numbers live in `data/offers.csv` (one row per offer, with its status and source); the comparison is `offers/compare.md`, worked out by hand as section 3 describes; a decision memo, when asked for, is `offers/decision.md`.

## 0. Rules

- The assistant drafts; the user decides, says and sends. No acceptance, decline, counter or number goes to an employer from the assistant.
- The user's current or past pay stays private. If a recruiter asks for it, the user can say: "I'd rather focus on this role. I'm looking for a package at the top of the band, and I'll share specifics once I have the offer in writing." (Many US states and cities bar employers from asking; the user doesn't need to cite that.)
- Say "an offer" only about one that has been extended, and "a deadline" only when it's in writing. Never invent a competing offer, number or deadline.
- Every figure carries a status in `data/offers.csv`: `estimate` (public data), `scenario` (a counter being weighed), `verbal` (said on a call; the user's notes), `written`, `countered`, `final`, then `accepted` or `declined`.

## 1. Intake: the nine items

On the first call the user's job is to hear the whole package, write it down and ask for it in writing; not to accept, decline or negotiate. Afterwards, record the row and list what's still missing.

| # | Item | What to pin down |
|---|---|---|
| 1 | Base | The exact figure |
| 2 | Pay band or level | The range or level the offer sits in, and for which location |
| 3 | Bonus target | Target as % or $, when it pays, first-year proration, what changes the payout |
| 4 | Equity | Type (RSUs or options), amount, vesting schedule and cliff, refresh practice. Private company: the latest valuation or strike price, and whether there are secondary sales |
| 5 | Sign-on and its clawback | Amount, when it pays, how long the clawback lasts, whether it's prorated |
| 6 | Start date | Earliest and latest, given the notice the user owes their current employer |
| 7 | Title, level and manager | As written in the letter |
| 8 | Work location and office days | Which office, how many days, any relocation support |
| 9 | Decision deadline | In writing |

Also worth noting: retirement match, when health coverage starts, paid time off. For a role in another country: the pay currency (add `fx_usd` with the date the rate was checked), taxes, relocation, the visa and the contract length.

## 2. The clock

- **Ask for a written decision date** that leaves room to finish the other processes, usually a week to ten days. A line that works: "I'm in final rounds with other companies, so <date> lets me give you a real answer."
- **Speed-up notes**, the same day a written date arrives, to each process in a final round or close to one (networking-and-referrals skill, "Speed-up note"): thanks; there's an offer with a decision date of <date>; this process matters and the user would like to finish it first; can the next step move earlier; any time works. No company name unless asked, no numbers.
- **When the deadline arrives with others unresolved:** ask once for a few more business days, with the reason (a final round's date). Otherwise the user decides with what is known.
- **Exploding offers** (hours or a day or two): ask for time the same way; whether to let one lapse is the user's call.

## 3. Compare

Rewrite `offers/compare.md` after any change to `data/offers.csv`. For each offer, work out and show, with the arithmetic on its own line:

- base, and its place in the band;
- the bonus target in dollars (a percent of base becomes dollars);
- equity value: the total grant times the discount for its type (below);
- sign-on;
- the annualized value: base + bonus target + equity value divided by the vesting years + sign-on divided by 4;
- first-year cash: base + bonus target + sign-on;
- the four-year value: 4 times (base + bonus target), plus equity value, plus sign-on;
- how each compares with the user's floor and target (`offers` in `settings/config.json`; a 0 there means not set, so leave that line out);
- the days to the deadline, and which of the nine items are still missing.

A blank cell is never zero: leave any value that needs it unworked and name what is missing. Do the arithmetic twice, and say that it was done by hand.

Private-company equity is discounted because it may never turn into cash; the discounts by type are the `equity_discount` values under `offers` in `settings/config.json` (public-company stock units count in full; late-stage private 0.6; mid-stage 0.4; early-stage and options 0.2), and the user can change them.

## 4. Counter: once, by email

- **When:** after the full offer is in writing, and well before the deadline.
- **Shape, at most 150 words:** thanks and a clear statement that they want the role; the ask in exact numbers (base, sign-on, equity or a combination); one reason in the user's words (the scope they bring, what they'd leave behind, a competing written offer if there is one; no figures from their current job); the timeline. Add "If we can get there, I'm ready to sign" only when the user means it.
- **Market data first:** the posted pay range for this role (the package's saved posting), the company's other postings for the same level, and reported pay for the level on Levels (or Glassdoor for roles Levels doesn't cover), each with its link and date in `offers/compare.md`. Use them to set the ask, not as a quote: "the posted range for the role" is fine to mention; a stranger's reported salary isn't.
- **Where the room usually is:** base moves least, often only within the band; sign-on and equity move more; a title or level change moves everything. Ask for the top of the band only if the user's experience supports it.
- **Never:** a second counter, a number the user hasn't approved, an offer that doesn't exist, an ultimatum.
- After the reply, the row becomes `countered` or `final`, and the comparison is rewritten.

## 5. Decide

Only when the user asks. `offers/decision.md`, under 500 words: the comparison; layoffs at each company in the last 12 months (from the prep sheet's layoffs line, or one search plus the state's WARN notices if no sheet exists), with dates; each offer against the priorities in `profile/criteria.md`, with evidence from the prep sheets, debriefs and tracker; what's still unknown and how to find out before the deadline; and what each choice closes (accepting one usually ends the others). No ranking unless asked.

## 6. Accept

1. Confirm in writing: the final numbers, the start date, when the sign-on pays and its clawback, and every contingency (background check, references, work-authorization documents).
2. Resign from the current job only after the contingencies clear. The user should check their own bonus, vesting and benefits dates first. The assistant drafts a resignation note only if asked.
3. Read the new employer's policies on outside work before continuing any side business.
4. Health coverage: when the new plan starts, and any gap.
5. LinkedIn: update the headline and experience after resigning, not before; turn off Open to Work and job alerts.
6. Offer to pause the daily run ("pause the daily run").

## 7. Wind down

All drafts, for the user to send:

- **Withdrawal notes** to every live process, at most 60 words: thanks; they've accepted another role; glad to stay in touch (networking-and-referrals skill, "Withdrawal").
- **Thank-you notes** to the people who helped: referrers (tracker rows with a `referrer` and no `referrer_thanked` date), people who forwarded an application, and recruiters worth keeping (networking-and-referrals skill, "Thank the referrer"). At most 60 words, each naming what the person did. Then write the date in the row's `referrer_thanked` cell.
- **Decline other offers** only after the accepted one is signed and its contingencies have cleared.
- **Records:** tracker statuses to Withdrawn or Declined as each send shows up in Gmail; the accepted row in `data/offers.csv` becomes `accepted`, the others `declined`; one closing line in `offers/decision.md` if it exists.
