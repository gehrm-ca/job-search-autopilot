"""The plugin and marketplace manifests, the skills' front matter, and the version everywhere."""
import json
import re
import subprocess
import sys

from conftest import PLUGIN, REPO

SKILLS = sorted(p for p in (PLUGIN / "skills").iterdir() if p.is_dir())


def front_matter(path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    assert m, f"{path} has no YAML front matter"
    fm = {}
    for line in m.group(1).splitlines():
        k, _, v = line.partition(":")
        fm[k.strip()] = v.strip()
    return fm, text[m.end():]


def test_plugin_json():
    pj = json.loads((PLUGIN / ".claude-plugin" / "plugin.json").read_text())
    assert pj["name"] == "job-search-autopilot"
    assert re.fullmatch(r"\d+\.\d+\.\d+", pj["version"])
    assert pj["license"] == "MIT"


def test_marketplace_points_at_plugin():
    mk = json.loads((REPO / ".claude-plugin" / "marketplace.json").read_text())
    assert mk["name"] and mk["owner"]["name"]
    entry = next(p for p in mk["plugins"] if p["name"] == "job-search-autopilot")
    assert (REPO / entry["source"]).resolve() == PLUGIN.resolve()


def test_versions_agree():
    r = subprocess.run([sys.executable, str(REPO / "scripts" / "check_versions.py")], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout


def test_every_skill_has_front_matter():
    names = set()
    for d in SKILLS:
        fm, body = front_matter(d / "SKILL.md")
        assert fm.get("name") == d.name, f"{d.name}: name is {fm.get('name')!r}"
        assert 50 < len(fm.get("description", "")) <= 1024, f"{d.name}: description length {len(fm.get('description', ''))}"
        assert len(body.split()) < 3000, f"{d.name}: SKILL.md body is {len(body.split())} words"
        names.add(d.name)
    assert {"setup", "daily-run", "tailor", "apply", "outreach", "interview-prep", "dashboard", "review", "feedback",
            "offer"} <= names


def test_referenced_files_exist():
    missing = []
    for d in SKILLS:
        for md in d.rglob("*.md"):
            for line in md.read_text(encoding="utf-8").splitlines():
              for ref in re.findall(r"`(references/[\w./-]+\.md)`", line):
                other_skill = re.search(r"\b(that|the [\w-]+) skill\b|skill's", line)
                if not (d / ref).exists() and not (other_skill and list(PLUGIN.glob(f"skills/*/{ref}"))):
                    missing.append(f"{md.relative_to(PLUGIN)} -> {ref}")
    assert not missing, missing


def test_tools_named_in_skills_exist():
    tools = {p.stem for p in (PLUGIN / "skills" / "setup" / "template" / "tools").glob("*.py")}
    named = set()
    for md in PLUGIN.rglob("*.md"):
        named |= set(re.findall(r"tools/(\w+)\.py", md.read_text(encoding="utf-8")))
    assert named - tools == set(), f"skills mention missing tools: {named - tools}"


def test_no_placeholders_or_tilde_connectors():
    for md in PLUGIN.rglob("*.md"):
        text = md.read_text(encoding="utf-8")
        assert not re.search(r"~~\w", text), f"{md} has a ~~ placeholder"
        assert "TODO" not in text, f"{md} has a TODO"


def test_template_config_is_valid_and_has_new_blocks():
    cfg = json.loads((PLUGIN / "skills" / "setup" / "template" / "settings" / "config.json").read_text())
    assert cfg["review"]["week_one_done"] is False
    assert cfg["support"]["issues_url"].startswith("https://github.com/")
    assert all(v is False for v in cfg["setup"].values()), "setup flags must all start false"
    for name, prof in cfg["profiles"].items():
        assert prof["packages_per_run"] > 0, name


def test_autopilot_never_submits_on_linkedin():
    cfg = json.loads((PLUGIN / "skills" / "setup" / "template" / "settings" / "config.json").read_text())
    assert not [s for s in cfg["autopilot"]["allowed_sites"] if "linkedin" in s.lower()]
    assert cfg["referral_first"]["enabled"] is True and cfg["referral_first"]["hold_days"] >= 1
    assert cfg["offers"]["equity_discount"]["public_rsu"] == 1.0


def test_tracker_template_matches_the_tool():
    import sys
    sys.path.insert(0, str(PLUGIN / "skills" / "setup" / "template" / "tools"))
    import tracker
    header = (PLUGIN / "skills" / "setup" / "template" / "data" / "tracker.csv").read_text().splitlines()[0].split(",")
    assert header == tracker.FIELDS
