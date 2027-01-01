"""1.11.1: "Who can get me in?" keeps to its sources and ends with a drafted note, in both editions."""
from __future__ import annotations

from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
SKILLS = {"full": REPO / "plugins/job-search-autopilot/skills/outreach/SKILL.md",
          "directory": REPO / "directory/job-search-autopilot/skills/networking-and-referrals/SKILL.md"}


@pytest.fixture(params=sorted(SKILLS))
def skill(request) -> str:
    return SKILLS[request.param].read_text(encoding="utf-8")


def test_the_sources_are_a_limit(skill):
    """An app with a connected chat app searched it, because the sources were only a list."""
    line = next(x for x in skill.splitlines() if "chat apps, calendars" in x)
    assert "and no others" in line and "even when they are connected" in line and "unless the user asks" in line


def test_the_answer_ends_with_a_draft(skill):
    para = next(x for x in skill.splitlines() if x.startswith("**Never stop at the name.**"))
    for must in ("in the same reply", "draft the ask for the warmest person", "With no role named", "leave out what you don't know",
                 "ask the one thing", "best source not checked yet"):
        assert must.lower() in para.lower(), must
    assert skill.index("**Never stop at the name.**") < skill.index("Write the note")
