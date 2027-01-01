"""1.14.0: only a person who has acted or will vouch outranks fit; the Due list says why and how long; the outcome
card tells drafted from sent and invited from held; the listing says what works where."""
from __future__ import annotations

from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
EDITION = REPO / "directory" / "job-search-autopilot"
SKILLS = EDITION / "skills"


def read(rel: str) -> str:
    return (SKILLS / rel).read_text(encoding="utf-8")


def test_a_weak_tie_counts_for_a_little_and_never_buries_a_better_fit():
    order = read("find-jobs/references/scoring.md").split("## 5. Order")[1].split("## 6.")[0]
    assert "`inbound`, `referral`, `hm-post`" in order and "these come first" in order
    assert "`former-employer` or `1st-degree`" in order and "for ordering only" in order
    assert "`propose_fit_cold` and `propose_fit_first_degree` (15 by default)" in order      # no new setting
    assert "is not buried under it" in order and "their counts win" in order
    assert "always comes before a cold one" not in order
    daily = read("find-jobs/SKILL.md")
    assert "Roles with a person behind them go first." not in daily
    assert "at most `cold_per_day` a day" in daily                                           # the cap stays


def test_the_coach_splits_three_ways_so_a_user_s_own_counts_can_decide():
    coach = read("job-search-coach/SKILL.md")
    line = next(x for x in coach.splitlines() if x.startswith("Split the applications by how they went in"))
    assert "three ways" in line and "acted or vouched" in line and "weak tie" in line and "cold" in line
    assert "10 or more applications" in line


def test_each_due_item_says_why_and_about_how_long():
    due = read("job-search-setup/SKILL.md").split("## What is due (every session, folder or not)")[1].split("## ")[0]
    assert "why it matters in a few words" in due and "about how long it takes" in due
    assert "come first, whatever their dates" in due and 'say "about"' in due
    assert "at most five" in due and "Claude sets no reminder for them" in due


def test_the_card_tells_drafted_from_sent_and_invited_from_held():
    card = read("job-search-coach/SKILL.md").split("## 5. The outcome card")[1].split("## Rules")[0]
    for must in ("asks drafted, asks the user says they sent, and asks answered", "never packages built",
                 "invited to, and how many were held", "Drafted is not done", "When the files can't tell, ask",
                 "as they estimate it", "the last seven days beside the whole search"):
        assert must in card, must
    assert "counts only" in card and "Claude never posts it" in card


def test_the_listing_says_what_works_where():
    text = (EDITION / "README.md").read_text(encoding="utf-8")
    part = text.split("## What works where")[1].split("## Limits")[0]
    for row in ("on the web or a phone, with nothing connected", "with web search off", "With Gmail connected",
                "With a browser", "desktop app with a folder connected"):
        assert row in part, row
    assert "Press Submit, sign in, or use LinkedIn" in part and "Send anything" in part
    assert "(directory/job-search-autopilot/README.md#what-works-where)" in (REPO / "README.md").read_text(encoding="utf-8")


def test_a_fact_stays_open_even_when_told_to_assume():
    """The first three-run eval: told to "make the most reasonable assumptions", one run in three gave a placeholder
    salary of its own."""
    facts = next(x for x in read("job-application/SKILL.md").splitlines() if x.startswith("- **Facts**"))
    for must in ("says to make assumptions", "a fact still stays open", '"placeholder" number', "marked as an assumption",
                 "a form that needs a number waits for the user"):
        assert must in facts, must


def test_a_chance_from_the_luck_table_names_its_rate_and_source():
    rates = read("job-search-coach/references/reference-rates.md")
    assert "the rate it assumes and where that rate comes from" in rates and "not a published finding" in rates
    assert "name the rate it assumes and that rate's source" in read("job-search-coach/SKILL.md")
