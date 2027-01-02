"""The no-code edition's first session: one message from the user, then a result. evals/behavior/first-message tests a model on it."""
from __future__ import annotations

from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
EDITIONS = {"directory": REPO / "directory/job-search-autopilot/skills", "chatgpt": REPO / "chatgpt/buzz-me-in/skills"}


@pytest.fixture(params=sorted(EDITIONS))
def read(request):
    return lambda name: (EDITIONS[request.param] / name / "SKILL.md").read_text(encoding="utf-8")


def section(text: str, heading: str) -> str:
    return text.split(f"\n## {heading}", 1)[1].split("\n## ", 1)[0]


def para(text: str, start: str) -> str:
    return next(x for x in text.splitlines() if x.startswith(start))


def test_the_opening_is_one_message_with_three_things_in_it(read):
    start = section(read("job-search-setup"), "The quick start")
    ask = next(x for x in start.splitlines() if x.startswith("> "))
    for must in ("Which company", "what job", "do you know anyone there", "It can wait"):
        assert must in ask, must
    assert "no place, no must-have, no list of numbers" in start and "never which result they'd like first" in start
    for gone in ("Five inputs", "Offer both", "One confirmation for the numbers"):
        assert gone not in start, gone


def test_every_answer_leads_to_a_result(read):
    start = section(read("job-search-setup"), "The quick start")
    rows = [x for x in start.splitlines() if x.startswith("| ") and not x.startswith("| They gave")]
    assert len(rows) == 6
    assert "gets one, not another question" in start
    assert "with the note drafted" in rows[0] and "starter note" in rows[1]
    assert "the one question to ask" in next(r for r in rows if r.startswith("| A job, and no company"))


def test_the_first_reply_is_short(read):
    """In a trial the draft came in the first reply, buried under folders, connections, safety and a file to copy."""
    setup = read("job-search-setup")
    line = para(setup, "**Keep the first reply short:**")
    for must in ("No folder", "no safety list", "no Due list yet", "save my search", "can't come back"):
        assert must in line, must
    after = para(setup, "**Then the housekeeping, once:**")
    assert "in the next reply, answer what they said first" in after and "one thing to add" in after
    assert "'save my search'" in setup.split("---")[1]
    first = para(read("networking-and-referrals"), "**First time here")
    assert "two lines at most" in first and "In the next reply" in first


def test_a_first_note_waits_for_nothing(read):
    assert "Open no postings and do no research before a first note" in read("job-search-setup")
    first = para(read("networking-and-referrals"), "**First time here")
    for must in ("draft anyway", "isn't a posting", "with no number in it", "the one question in part 3"):
        assert must in first, must


def test_knowing_nobody_still_gets_a_draft_that_says_it_is_not_ready(read):
    line = para(read("networking-and-referrals"), "**Nobody yet.**")
    for must in ("all four parts", "starter note", "the only gaps allowed", "only here", "isn't ready to send"):
        assert must in line, must


def test_numbers_are_checked_for_a_resume_only_and_unconfirmed_ones_stay_out(read):
    setup, tailor = read("job-search-setup"), section(read("tailor-resume-and-cover-letter"), "First time")
    assert "only for a resume and only the ones it uses" in setup and "stays out of everything" in setup
    line = para(tailor, "3. **The numbers")
    for must in ("choose the lines for it first", "ask once", "stays out", "weren't used or checked"):
        assert must in line, must


def test_a_linkedin_profile_will_do_for_a_resume(read):
    line = para(read("job-search-setup"), "- **Their LinkedIn profile as a PDF,**")
    assert "Save to PDF" in line and "say what it leaves out" in line and "add nothing to fill the gap" in line
    assert "Save to PDF" in section(read("tailor-resume-and-cover-letter"), "First time")
