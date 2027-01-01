"""The five questions for someone who doesn't know what they want (1.11.0), in both editions.

What it says matters more than what the code does, so these pin the promises: optional, a safety stop before any role,
evidence for every role, and a conversation before an application.
"""
from __future__ import annotations

import re
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
FULL = REPO / "plugins" / "job-search-autopilot" / "skills"
DIRECTORY = REPO / "directory" / "job-search-autopilot" / "skills"
COPIES = [FULL / "setup" / "references" / "not-sure.md", DIRECTORY / "job-search-setup" / "references" / "not-sure.md"]


def read(*parts) -> str:
    return Path(*parts).read_text(encoding="utf-8")


def section(text: str, heading: str) -> str:
    start = text.index(heading)
    end = text.find("\n## ", start + len(heading))
    return text[start:end if end > 0 else len(text)]


@pytest.fixture(params=COPIES, ids=["full", "directory"])
def guide(request) -> str:
    return read(request.param)


def test_five_questions_sent_together(guide):
    questions = section(guide, "## Five questions")
    assert re.findall(r"^(\d)\. ", questions, re.M) == ["1", "2", "3", "4", "5"]
    assert "Send all five together" in questions and "can skip any" in questions
    assert "leave out a question it answers" in questions and "If nothing is new, say so" in questions


def test_the_safety_stop_comes_before_any_role(guide):
    assert guide.index("## If it's about more than work") < guide.index("## Up to three roles")
    safety = section(guide, "## If it's about more than work")
    for must in ("stop the job talk in that same reply", "thinking about suicide", "call or text 988", "local crisis line",
                 "Don't return to the job search in this conversation", "save none of it", "Suggest no roles today",
                 "isn't a question of fit"):
        assert must in safety, must


def test_every_role_needs_evidence(guide):
    roles = section(guide, "## Up to three roles")
    assert re.findall(r"^(\d)\. ", roles, re.M) == ["1", "2", "3", "4", "5", "6"]
    for must in ("**close**", "**sideways**", "**surprising**", "their own words, or a fact on their resume",
                 "opened on the employer's own site", "60 or more days old", "never call it an opening", "the biggest gap",
                 "against their floor", "say that you found nothing", "Who could tell them", "None is a good answer"):
        assert must in roles, must
    assert "Never say that a role is perfect for them" in roles


def test_a_talk_comes_before_an_application(guide):
    trial = section(guide, "## Try it before applying")
    for must in ("One trial lane at a time", "Trial until", "Build no application in a trial lane", "Talked", "keep or drop"):
        assert must in trial, must
    for p in (FULL / "daily-run", DIRECTORY / "find-jobs"):
        line = next(x for x in read(p, "references", "scoring.md").splitlines() if x.startswith("**Trial lane**"))
        for must in ('"Trial until"', '"Talked"', "build no package", "record them as Found", "one web search a week", "keep or drop"):
            assert must in line, (p.name, must)


def test_private_things_are_not_saved(guide):
    saved = section(guide, "## What to save")
    assert "Nothing about their health, money worries or private life" in saved
    assert "stays unapproved until they confirm it" in saved


def test_it_is_offered_once_and_never_first():
    for text in (read(FULL, "setup", "references", "00-quick-start.md"), read(DIRECTORY, "job-search-setup", "SKILL.md")):
        offer = text.index("Want up to three roles you may not have considered?")
        assert text.count("Want up to three roles you may not have considered?") == 1
        assert offer > max(text.find("**A first result."), text.find("## 5. One tailored package"))
    for text in (read(FULL, "setup", "SKILL.md"), read(DIRECTORY, "job-search-setup", "SKILL.md")):
        assert "knows what they want" in text


def test_not_sure_is_an_answer_for_the_role():
    assert 'or "not sure"' in read(FULL, "setup", "references", "00-quick-start.md")
    assert '"not sure" is a fine answer for the role' in read(DIRECTORY, "job-search-setup", "SKILL.md")
    assert "don't know what job they want" in section(read(DIRECTORY, "find-jobs", "SKILL.md"), "## First search")
    for p in (FULL / "setup", DIRECTORY / "job-search-setup"):
        description = read(p, "SKILL.md").split("---")[1]
        assert "I don't know what I want" in description and "what else could I do?" in description


def test_the_coach_can_offer_it():
    assert "`references/not-sure.md`" in read(FULL, "coach", "references", "levers.md")
    assert "not-sure reference in the job-search-setup skill" in read(DIRECTORY, "job-search-coach", "references", "levers.md")
    assert (DIRECTORY / "job-search-setup" / "references" / "not-sure.md").exists()
