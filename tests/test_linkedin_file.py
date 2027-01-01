"""The LinkedIn connections file in the no-code edition: where it goes, what each kind can do, and that it never delays a first result."""
from __future__ import annotations

from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
EDITIONS = {"directory": REPO / "directory/job-search-autopilot/skills", "chatgpt": REPO / "chatgpt/buzz-me-in/skills"}


@pytest.fixture(params=sorted(EDITIONS))
def skills(request) -> dict:
    root = EDITIONS[request.param]
    return {n: (root / n / "SKILL.md").read_text(encoding="utf-8") for n in ("job-search-setup", "networking-and-referrals")}


def section(text: str, heading: str) -> str:
    return text.split(f"\n## {heading}\n", 1)[1].split("\n## ", 1)[0]


def test_setup_says_how_to_get_it_and_where_it_lives(skills):
    part = section(skills["job-search-setup"], "Their LinkedIn connections file")
    for must in ("before December 20, 2026", "Data privacy", "Tick Connections only", "in the `inbox` of the Job Search folder",
                 "never goes in the one file they keep", "doesn't open LinkedIn", "a list of other people"):
        assert must in part, must


def test_it_never_holds_up_the_first_result(skills):
    setup = skills["job-search-setup"]
    assert "Never hold up a first result for it" in section(setup, "Their LinkedIn connections file")
    start = section(setup, "The ten-minute start")
    assert start.index("A first result.") < start.index("their LinkedIn connections file")
    assert "LinkedIn connections" not in start[: start.index("A first result.")]


def test_the_two_kinds_of_file_are_told_apart(skills):
    """Since December 20, 2026 the file has no companies, so it must never be offered as a way to find people by company."""
    line = skills["networking-and-referrals"].split("4. **Their LinkedIn connections file,**", 1)[1].split("\n5. **LinkedIn", 1)[0]
    for must in ("It has a company column", "names, profile links and dates only", "can't say who works where",
                 "Never guess an employer from a name", "never read it from top to bottom", "never an email address from it",
                 "check where the person works now"):
        assert must in line, must


def test_the_numbered_sources_match_what_points_to_them(skills):
    text = skills["networking-and-referrals"]
    assert "these five sources and no others" in text and "the LinkedIn search in source 5 below" in text
    assert "\n5. **LinkedIn, by the user's own hand.**" in text and "\n6. **" not in section(text, "1. Who can get me in")
    assert "section 1, source 5" in skills["job-search-setup"]


def test_gmail_is_named_early_and_never_waited_for(skills):
    line = next(x for x in skills["networking-and-referrals"].splitlines() if x.startswith("2. **Next place to look:**"))
    assert "When Gmail isn't connected" in line and "never wait for it" in line


def test_a_first_resume_still_leads_to_a_person(skills):
    line = next(x for x in skills["job-search-setup"].splitlines() if x.startswith("- **One tailored resume:**"))
    assert "the way in to that same company" in line and "paste back the names" in line


def test_the_listing_and_the_privacy_page_say_it_is_read():
    readme = (REPO / "directory/job-search-autopilot/README.md").read_text(encoding="utf-8")
    assert "your LinkedIn connections file if you add one" in readme
    assert "own LinkedIn connections file" in (REPO / "PRIVACY.md").read_text(encoding="utf-8")
