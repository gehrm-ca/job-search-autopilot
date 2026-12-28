# Frameworks: set it up first

An answer is easy when the setup is down in the first two minutes: the grid before the math, the user's approach before the story, the business lever before the next idea. These are setups, not scripts. The user lays them down and doesn't announce them: "I'll use RICE here" sounds rehearsed, and interviewers score the thinking, not the acronym.

How they're used:
- **Guides** name the one or two setups the round needs, in a "Set it up first" section worked on this company's likely prompt, and put one line on the walk-in card (`references/round-guide.md`).
- **Drills** score the setup before the answer (`references/drills-and-debrief.md`).
- **Debriefs** end with the debrief question below. The answer goes into the user's own `interviews/frameworks.md`, which starts with this set and grows.

## Which setup for which round

| Round | Lay down first |
|---|---|
| Case or analytics | Segment grid, answer line, live sheet (when there's a spreadsheet), root-cause branches (when a metric moved) |
| Product sense or design | Depth ladder on each insight; enabler and one screen |
| "Tell me about a product you led" | Tech sketch; depth ladder |
| Prioritization ("what would you build first?") | The cut line |
| Behavioral | How line, the story as proof, the learning line |
| Hiring-manager meet-and-greet | The meet-and-greet plan |
| Recruiter screen | None: the pitch and the logistics |

## Segment grid
For a case with more than one kind of customer or purchase (members and non-members, new and returning, product A alone or A plus B).
1. Name the two dimensions out loud and draw the grid: "Let me split this by who the customer is and what they buy."
2. For each cell write its share of customers, revenue per unit, variable cost per unit, and contribution per unit.
3. Weighted contribution = the sum of share × contribution across the cells.
4. Profit = volume × weighted contribution − fixed costs.
5. When they change one input ("raise the price", "add a fee"), say which cells move before recomputing.

Worked example (invented numbers): a coffee shop with a subscription. 2,000 visits a day; fixed costs $3,000 a day.

| Cell | Share of visits | Contribution per visit |
|---|---|---|
| Subscriber, drink only | 30% | −$0.40 |
| Subscriber, drink and food | 20% | $2.60 |
| Walk-in, drink only | 35% | $2.10 |
| Walk-in, drink and food | 15% | $5.10 |

Weighted contribution: 0.30 × −0.40 + 0.20 × 2.60 + 0.35 × 2.10 + 0.15 × 5.10 = $1.90 a visit. Daily profit: 2,000 × $1.90 − $3,000 = $800. The subscription drink loses money on its own; the question worth saying out loud is whether it brings in enough food sales and visits to pay for itself.

## Answer line
Every number answer ends on one sentence in the question's own unit: "So profit is about $290,000 a year." Revenue, costs and profit always appear as three lines; never stop at costs. Before answering, re-read the question and circle its unit.

## Live sheet
When the case allows a spreadsheet, top to bottom: inputs (one labeled column, units in the labels), revenue (by segment, then total), costs (variable by segment, then fixed), profit (one bold answer cell). Formulas next to the inputs, never typed-in results. Change one input to show what moves. Say each number out loud while typing it.

## Root-cause branches
For "this metric dropped" or "sign-ups are down 15%". Split the problem so no branch is missed and none overlaps (MECE, used silently):
1. Clarify: which metric exactly, since when, compared with what, and whether the definition or tracking changed.
2. Internal or external: a release, a price change, an outage, a marketing change; or a competitor, the season, the news.
3. Segment: platform, region, new or returning, channel, customer type. Find where the drop lives.
4. Funnel step: which step lost people.
5. Two or three hypotheses, ranked, each with the data that would confirm or kill it, and what to do if it holds.

## Depth ladder
For product sense, product deep-dives and any "why did that matter?" question. Take each insight four levels down; most answers stop at level 2.
1. **The obvious point:** "It should be faster."
2. **Why:** the user's actual situation, not a feeling: "They're on a phone with weak signal, in a hurry."
3. **Why this product:** why it matters here and not anywhere: "The core use is time-sensitive."
4. **So what:** the business result it moves: "So speed isn't polish; it's a retention lever."

The honesty rule: level 4 uses only what's on file. If the user's record stops at a conversion number with no business figure behind it, stop there and say what you'd measure next. Never reach level 4 by inventing the link.

## Tech sketch
For "tell me about a product you led", and any round that may probe the technical side. Have a five-box picture ready to describe in about a minute: what customers use (app, web) → services and APIs → data and decisions (rules, models, experiments) → outside partners and integrations (payments, vendors) → monitoring. Then three lines: one build-or-buy or platform choice and why; one scaling or reliability problem and what was done; what the user decided and what engineering decided. Say plainly where the user's depth stops, before they find it.

## Enabler and one screen
For product discovery and design prompts, even low-tech ones. Before the answer ends:
1. **What it needs to work:** one or two enablers (data such as purchase history, a notification, an account link, a partner integration) and which is riskiest.
2. **One screen of the key moment:** three boxes (what they see, what they do, what happens next), drawn or described without waiting to be asked.

## The cut line
For "what would you build first?" and roadmap trade-offs. Name the goal, list the options, then say what you'd cut and why: the reasoning behind the cut is what's judged. RICE (reach, impact, confidence, effort) is fine as a rough scale for ranking, said in plain words; scores made up on the spot carry little weight, so don't present them as the answer.

## How line, story, learning line
For behavioral questions. Before the story, say the repeatable approach in one sentence; then tell the story as the proof; end, when asked about a failure or a hard call, with one sentence on what you'd do differently.
- **How line:** "When two teams want the same release slot, I get both leads to agree on the one number that decides it, then let the number pick."
- **Story:** the situation in a line, what the user did (their part, not the team's), the result with one approved number.
- **Learning line:** "Next time I'd bring the risk team in during the first week, not the sixth."

Each story in `interviews/story-bank.md` carries its How line and learning line. Both come from what the user actually did and said; one Claude infers from the story is marked "(confirm)" until the user agrees.

## Meet-and-greet plan
For a 30 to 45 minute call where a manager decides whether the user fits their team.
1. Open with why their area, in two sentences, from facts in the prep sheet.
2. Get their problem early: "What would you most want this person to have fixed in the first six months?" Map stories to the answer.
3. Two stories, not five, each tied to their problem, the point first.
4. Sketch their system back to them and ask to be corrected: curiosity without claiming depth.
5. Close on a specific reason for their team, and ask about next steps.

## The debrief question
After every interview and every drill: **"What setup, laid down in the first two minutes, would have made this easy?"** Write the answer as three to five steps in the user's `interviews/frameworks.md` under "Yours", with the date and the round, or sharpen an existing entry. The next guide for a round like it uses that entry.

## Where these come from
- Segment grid, answer line, live sheet, tech sketch, enabler and one screen, meet-and-greet plan: built from real case, product and hiring-manager debriefs, then made general.
- Depth ladder: Alex Rechevskiy's "go deep on any product sense answer", reworded.
- How line and learning line: the "how" and "learning" steps of story formats Rechevskiy describes (SHARE and SAIL), added to the usual situation, action, result.
- Root-cause branches: MECE (mutually exclusive, collectively exhaustive), the consulting habit of splitting a problem without gaps or overlaps.
- The cut line: RICE (Intercom's reach, impact, confidence, effort), kept as a rough scale. Planning tools like RICE and GAME are not answer formats, and naming a framework out loud adds nothing.
