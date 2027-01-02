"""The no-code edition: a want score beside fit and access, preferences learned from five real jobs, a short progress card, and a part
named only when its moment comes. evals/behavior/learn-what-i-like and show-progress test a model on them."""
from __future__ import annotations

import re
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
EDITIONS = {"directory": REPO / "directory/job-search-autopilot/skills", "chatgpt": REPO / "chatgpt/buzz-me-in/skills"}


@pytest.fixture(params=sorted(EDITIONS))
def read(request):
    return lambda rel: (EDITIONS[request.param] / rel).read_text(encoding="utf-8")


def section(text: str, heading: str) -> str:
    return text.split(f"\n## {heading}", 1)[1].split("\n## ", 1)[0]


SCORING = "find-jobs/references/scoring.md"
PREFERENCES = "job-search-setup/references/preferences.md"
PROGRESS = "job-search-setup/references/progress.md"


def test_want_is_its_own_score_with_its_arithmetic(read):
    want = section(read(SCORING), "4. Want (0 to 10)")
    for must in ("counts 3 for the first, 2 for the second and 1 for the third", "Count nothing twice", "Partly is half",
                 "counts half too", "isn't flattered by it", "**Take 2 off** for each rule marked `lower`", "never goes below 0", 'An industry under "Avoid" scores 0 on its line and caps want at 3',
                 "want not known yet", "Never guess it from the resume"):
        assert must in want, must
    intro = read(SCORING).split("## 1.")[0]
    assert "never blended into one number" in intro and "only break ties" not in intro


def test_the_worked_example_adds_up(read):
    want = section(read(SCORING), "4. Want (0 to 10)")
    shown = int(re.search(r"`want (\d+) of 10: remote yes, payments yes, company larger", want).group(1))
    met, counted = map(float, re.search(r"so ([\d.]+) of (\d+)\)", want).groups())
    assert (met, counted) == (3 + 2 + 0 + 0.5, 3 + 2 + 1 + 1) and shown == int(met / counted * 10 + 0.5)


def test_want_never_outranks_fit_or_a_person(read):
    order = section(read(SCORING), "6. Order")
    assert "add want (0 to 10, or 5 when it isn't known yet), also for ordering only" in order
    assert "never lifts a job they can't back far above one they can" in order
    assert "these come first, in that order" in order
    propose = section(read(SCORING), "5. Propose or not")
    bars = [x for x in propose.splitlines() if x.startswith("- ")]
    assert len(bars) == 3 and not any("want" in x for x in bars), "the bars themselves still rest on fit and access"
    assert "A want of 3 or less is the exception in section 4" in propose


def test_rules_learned_from_passes_count(read):
    """Until now a `lower` rule was written down and nothing read it."""
    knockouts = section(read(SCORING), "1. Knockouts")
    assert "a rule marked `skip`" in knockouts and "(name the rule)" in knockouts
    assert "A must-have" in knockouts and "says nothing about it, that isn't a knockout" in knockouts
    passing = section(read("job-application/SKILL.md"), "Passing on a role")
    assert "it takes 2 off want" in passing and "it rules the role out" in passing and "When they say they like one" in passing
    templates = read("job-search-setup/references/file-templates.md")
    assert "> ## Learned from roles you passed on" in templates and "tie-breaker" not in templates
    assert "the rules learned from passes" in section(read("job-search-setup/SKILL.md"), "One file to keep")


def test_a_job_they_would_turn_down_costs_no_package(read):
    want = section(read(SCORING), "4. Want (0 to 10)")
    assert "build nothing until they say so" in want and "nobody has acted or will vouch" in want
    assert "Who do you know there?" in want, "a stretch they'd love leads to a person"
    daily = read("find-jobs/SKILL.md")
    assert "None for a role with a want of 3 or less until the user says so" in daily
    assert "each with fit, want and the way in" in daily
    assert "With nothing on file, don't bring it up" in read("tailor-resume-and-cover-letter/SKILL.md")


def test_five_real_jobs_then_a_read_back_they_correct(read):
    text = read(PREFERENCES)
    for must in ("**Never before a first result,** unless they ask for it", "never a made-up or remembered job", "none breaks a deal-breaker",
                 "No scores and no view of your own yet", "yes, no or maybe, and a word on why", "**My guess:**", "One job proves nothing",
                 "**Doesn't fit together:**", "Order them by what they picked, not by what they'd said before", "Nothing goes in that they haven't confirmed",
                 "never work out a pay floor from what they liked", "age, health, family, beliefs or money"):
        assert must in text, must
    assert text.index("## 3. Read it back before saving") < text.index("## 4. Save what they confirmed")
    assert "something is missing or written down wrong" in section(text, "5. Show that it worked")
    assert "Their reasons are the start of what they want" in read("find-jobs/SKILL.md")


def test_the_progress_card_is_short_and_honest(read):
    card = section(read(PROGRESS), 'The card ("show my progress"')
    for must in ("at most 130 words", "a note that is drafted isn't sent", "holds at most three", "At most one of the three is a setup step", "a note that is drafted and not sent", "stands in for the Due list",
                 "No percentage, no points, no streak", 'never "behind"', "**Nothing on file yet?**"):
        assert must in card, must
    example = [x for x in card.splitlines() if x.startswith(">")]
    assert len(" ".join(example).split()) <= 130 and len([x for x in example if re.match(r"> \d\.", x)]) <= 3
    for x in example:
        if re.match(r"> \d\.", x):
            assert "about" in x.lower() and "minutes" in x and 'Say "' in x


def test_continue_setup_and_the_card_share_one_list(read):
    steps = [x for x in section(read(PROGRESS), "The steps, in order").splitlines() if re.match(r"\d\. ", x)]
    assert len(steps) == 8 and "learn what I like" in steps[1]
    part = section(read("job-search-setup/SKILL.md"), 'Continue setup, and "show my progress"')
    assert "the first unfinished of its eight steps" in part and "progress reference" in part


def test_a_part_is_named_only_when_its_moment_comes(read):
    part = section(read(PROGRESS), "One line when the moment comes")
    for must in ("drill me", "coach me", "learn what I like", "compare my offers", "**One line a session at most,**", "none in the first reply",
                 "a reply about a rejection or a hard week", "**Each once for the same moment.**", "After a no, drop it for good"):
        assert must in part, must
    due = section(read("job-search-setup/SKILL.md"), "What is due")
    assert "at most one line on a part they haven't used" in due


def test_the_new_words_start_the_right_skill(read):
    about = read("job-search-setup/SKILL.md").split("\n---\n", 1)[0]
    for words in ("'show my progress'", "'learn what I like'", "'what can Buzz Me In do?'"):
        assert words in about, words
    readme = (REPO / "directory/job-search-autopilot/README.md").read_text(encoding="utf-8")
    assert '"show my progress"' in readme and '"learn what I like"' in readme
