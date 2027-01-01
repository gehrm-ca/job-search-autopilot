"""1.13.0: one file to keep with no folder, a Due list, the posting-age rule, sourced referral figures, the other side
of an ask, and a counts-only outcome card. These pin the wording; evals/behavior/ tests what a model does with it."""
from __future__ import annotations

from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SKILLS = REPO / "directory" / "job-search-autopilot" / "skills"


def read(rel: str) -> str:
    return (SKILLS / rel).read_text(encoding="utf-8")


def test_setup_describes_the_file_and_the_plugin_keeps_nothing():
    setup = read("job-search-setup/SKILL.md")
    part = setup.split("## One file to keep (no folder)")[1].split("## What is due")[0]
    for must in ('"My job search"', "approved numbers", "what is due", "The plugin stores nothing",
                 "never ask again for what it holds", "pick up my job search"):
        assert must in part, must
    assert "email address or phone number but the user's own" in part
    assert "'pick up my job search'" in setup.split("---")[1]          # the description starts the skill


def test_every_first_session_hands_back_the_file_and_the_due_list():
    for rel in ("find-jobs/SKILL.md", "networking-and-referrals/SKILL.md", "tailor-resume-and-cover-letter/SKILL.md"):
        text = read(rel)
        assert "one file to keep and the Due list" in text and "**job-search-setup** skill" in text, rel
        assert "lives in this chat's history" not in text, rel
    assert "9. **Due**" in read("find-jobs/SKILL.md")


def test_the_due_list_sets_no_reminder():
    due = read("job-search-setup/SKILL.md").split("## What is due (every session, folder or not)")[1].split("## ")[0]
    assert "at most five" in due and "Claude sets no reminder for them" in due and "their own calendar" in due


def test_age_never_hides_a_role_with_a_person_behind_it():
    directory = read("find-jobs/references/scoring.md")
    full = (REPO / "plugins/job-search-autopilot/skills/daily-run/references/scoring.md").read_text(encoding="utf-8")
    for text in (directory, full):
        line = next(x for x in text.splitlines() if "posted longer ago than the age limit" in x)
        assert "up to 30" in line and "never skipped for its age alone" in line and "any access but `none`" in line
    assert "since `last_run`" in directory and "first session in a folder uses 30" in directory
    assert "kept whatever its age" in read("find-jobs/references/sources.md")


def test_referral_figures_name_their_source_and_who_they_cover():
    rates = read("job-search-coach/references/reference-rates.md")
    part = rates.split("## Getting in through a person")[1].split("## Applications that led to an interview")[0]
    assert "17 to 18 in 100" in part and "Ashby Talent Trends" in part and "250,000 hires" in part
    assert "11 times" in part and "2026 Recruiting Benchmarks Report" in part and "1.2 million hires" in part
    assert "employer's side" in part and "nothing about what one referral will do" in part
    assert "referral figures" in read("job-search-coach/SKILL.md")


def test_the_one_being_asked_vouches_only_for_what_they_saw():
    text = read("networking-and-referrals/SKILL.md")
    part = text.split("## 7. When the user is the one being asked")[1]
    for must in ("Ask; never assume", "Nothing the user hasn't seen", "at most 80 words", "only on a yes",
                 "a draft the user sends", "the user's to fill in"):
        assert must in part, must
    assert "'someone asked me for a referral'" in text.split("---")[1]


def test_the_outcome_card_is_counts_only_and_theirs_to_share():
    coach = read("job-search-coach/SKILL.md")
    part = coach.split("## 5. The outcome card")[1].split("## Rules")[0]
    assert "counts only" in part and "no names, companies, titles, places, pay" in part and "Claude never posts it" in part
    assert "'share my outcome card'" in coach.split("---")[1]
    assert "offer the outcome card once" in read("job-offer-negotiation/SKILL.md")
    form = (REPO / ".github" / "ISSUE_TEMPLATE" / "outcome.yml").read_text(encoding="utf-8")
    assert "Counts only" in form and "no names, companies, titles or pay" in form
