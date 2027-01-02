"""Who someone knows, in the no-code edition, now that LinkedIn's file has no companies: ready-made links first, the people who'd vouch
for them, and the file last. None of it delays a first result."""
from __future__ import annotations

from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
EDITIONS = {"directory": REPO / "directory/job-search-autopilot/skills", "chatgpt": REPO / "chatgpt/buzz-me-in/skills"}


@pytest.fixture(params=sorted(EDITIONS))
def skills(request) -> dict:
    root = EDITIONS[request.param]
    out = {n: (root / n / "SKILL.md").read_text(encoding="utf-8") for n in ("job-search-setup", "networking-and-referrals")}
    out["progress"] = (root / "job-search-setup/references/progress.md").read_text(encoding="utf-8")     # the steps of "continue setup"
    return out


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
    start = section(setup, "The quick start")
    assert start.index("A first result.") < start.index("an older LinkedIn connections file")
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
    assert "these five sources and no others" in text and "the LinkedIn links in source 5 below" in text
    assert "\n5. **LinkedIn: you write the link, the user opens it and pastes a screenshot.**" in text and "\n6. **" not in section(text, "1. Who can get me in")
    assert "section 1, source 5" in skills["job-search-setup"]


def test_a_new_file_is_never_pushed(skills):
    """A file asked for today has no companies, so setup asks about an older one and leaves a new one to the very end."""
    setup = skills["job-search-setup"]
    part = section(setup, "Their LinkedIn connections file")
    assert "don't suggest asking for a new one" in part and part.index("They have one.") < part.index("They want a new one anyway")
    steps = [x for x in section(skills["progress"], "The steps, in order").splitlines() if x[:1].isdigit()]
    assert "vouch for them" in steps[0] and "LinkedIn connections file" not in steps[0]
    assert "A new LinkedIn connections file" in steps[-1] and "optional and last" in steps[-1]


def linkedin(skills) -> str:
    return skills["networking-and-referrals"].split("\n5. **LinkedIn: you write the link", 1)[1].split("\nThen the tie", 1)[0]


def test_the_links_come_ready_made(skills):
    """Checked on LinkedIn 2027-01-01: the quoted form finds people who have both names on their profile, and the plain form is the one that
    brings back the dates someone worked there."""
    part = linkedin(skills)
    rows = [x for x in part.splitlines() if x.strip().startswith("|")][2:]
    assert [r.split("|")[1].strip().split(" (")[0] for r in rows] == [
        "Former colleagues there", "Everyone they're connected to there", "Who could introduce them"]
    assert "joined by OR" in rows[0] and "no quotes" in rows[1]
    assert ['["F"]' in rows[0], '["F"]' in rows[1], '["S"]' in rows[2]] == [True] * 3
    assert "doesn't open LinkedIn" in part and "screenshot" in part
    assert "never a person's name" in part, "nobody's name goes in a web address"
    assert "If a link opens with no filter on" in part, "there is a way on when the link doesn't work"


def test_a_screenshot_is_sorted_and_never_guessed(skills):
    part = linkedin(skills)
    for must in ("**There now:**", "**Used to be there:**", "**It doesn't say:**", "never by a guess", "once the user confirms they worked together",
                 "Write down only the people who matter"):
        assert must in part, must


def test_it_also_starts_from_the_people(skills):
    text = skills["networking-and-referrals"]
    para = text.split("**Start from the people**", 1)[1].split("**Never stop at the name.**", 1)[0]
    for must in ("up to ten people who'd vouch for you", "where each one works now", "At a company the user wants", "offer it as a target company",
                 "Never fill in where someone works from memory"):
        assert must in para, must
    assert "'who would vouch for me?'" in text.split("\n---\n", 1)[0], "the words that start it are in the description"
    question = next(x for x in text.splitlines() if x.startswith("3. **One question:**"))
    assert "Start from the people" in question


def test_gmail_is_named_early_and_never_waited_for(skills):
    line = next(x for x in skills["networking-and-referrals"].splitlines() if x.startswith("2. **Next place to look:**"))
    assert "When Gmail isn't connected" in line and "never wait for it" in line


def test_a_first_resume_still_leads_to_a_person(skills):
    line = next(x for x in skills["job-search-setup"].splitlines() if x.startswith("**The second result,"))
    assert "the way in to that company after a resume" in line and "paste a screenshot" in line


def test_the_listing_and_the_privacy_page_say_it_is_read():
    readme = (REPO / "directory/job-search-autopilot/README.md").read_text(encoding="utf-8")
    assert "your LinkedIn connections file if you add one" in readme and "a screenshot of your own LinkedIn search" in readme
    privacy = (REPO / "PRIVACY.md").read_text(encoding="utf-8")
    assert "own LinkedIn connections file" in privacy and "A screenshot of the results" in privacy and "never a person's name" in privacy
