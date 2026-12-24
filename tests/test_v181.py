"""1.8.1: LinkedIn's Dec 20, 2026 change has happened. Nothing shipped may still present it as coming."""
import re

from conftest import PLUGIN

REPO = PLUGIN.parents[1]
UPCOMING = re.compile(r"(?<!from )(?<!taken )before (December|Dec\.?) 20, 2026|until (December|Dec\.?) 20, 2026|this step is urgent|"
                      r"companies stop being included|Do it before", re.I)


def shipped():
    yield from (p for p in PLUGIN.rglob("*") if p.suffix in (".md", ".html", ".json", ".py") and p.is_file())
    yield from (REPO / "README.md", REPO / "guide" / "guide.html", *sorted((REPO / "docs").glob("*.md")))


def test_nothing_shipped_treats_dec_20_as_upcoming():
    for p in shipped():
        text = p.read_text(encoding="utf-8")
        if p.name == "match_connections.py":
            # its reminder runs only while today() < CUTOFF, so it can say "before"
            assert 'if on < CUTOFF:' in text
            continue
        hits = [m.group(0) for m in UPCOMING.finditer(text)]
        assert not hits, f"{p.relative_to(REPO)}: {hits}"


def test_new_users_hear_the_names_only_path():
    setup = (PLUGIN / "skills" / "setup" / "references" / "05-linkedin.md").read_text()
    assert "names only" in setup and "who's where" in setup and "from before that date" in setup
    assert "names only since Dec 20, 2026" in (PLUGIN / "skills" / "setup" / "template" / "tools" / "quickstart.py").read_text()
