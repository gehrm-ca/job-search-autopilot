"""The directory edition (directory/job-search-autopilot): the plugin without code.

Anthropic's plugin directory accepts files that run only from Verified organizations. These tests pin the rules
its validation applies to everyone else, as the developer portal stated them on 2026-12-26, plus the rules this
repo adds: the edition never tells Claude to send or submit, never names a script, and stays in step with the
full edition. The portal's own Validate button is the authority; this catches the known rules before a push.
"""
from __future__ import annotations

import csv
import io
import json
import re
import struct
import subprocess
import sys

from conftest import PLUGIN, REPO

sys.path.insert(0, str(REPO / "scripts"))
import build_directory_edition  # noqa: E402
import directory_words  # noqa: E402

EDITION = REPO / "directory" / "job-search-autopilot"
SKILLS = EDITION / "skills"
FILES = sorted(p for p in EDITION.rglob("*") if p.is_file())
MD = [p for p in FILES if p.suffix == ".md"]
SKILL_MD = sorted(SKILLS.glob("*/SKILL.md"))
IMAGES = {".png", ".jpg", ".jpeg", ".gif", ".webp"}
TEXT = {".md", ".txt", ".json", ".yaml", ".yml"}
KIB = 1024


def rel(p):
    return p.relative_to(EDITION).as_posix()


def front_matter(path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    assert m, f"{rel(path)} has no front matter"
    return m.group(1).splitlines(), text[m.end():]


# ---------- what the folder may hold ----------

def test_only_file_kinds_the_directory_takes_from_everyone():
    for p in FILES:
        ok = p.suffix in TEXT | IMAGES or p.name in ("LICENSE", ".gitignore")
        assert ok, f"{rel(p)}: only Markdown, text, JSON, YAML and PNG, JPEG, GIF or WebP images"


def test_nothing_that_runs():
    for p in FILES:
        assert p.read_bytes()[:2] != b"#!", f"{rel(p)} starts with #!"
    for name in ("hooks", "agents", "commands", "bin", "scripts", "tools", ".mcp.json", ".lsp.json", ".claude",
                 "CLAUDE.md", "AGENTS.md", "package.json", "package-lock.json", "pyproject.toml", "requirements.txt",
                 "uv.lock", "Makefile", "Dockerfile", ".npmrc"):
        assert not list(EDITION.rglob(name)), f"{name} is not allowed in the directory edition"
    manifest = json.loads((EDITION / ".claude-plugin" / "plugin.json").read_text())
    for key in ("hooks", "mcpServers", "lspServers", "commands", "agents", "skills", "userConfig", "dependencies"):
        assert key not in manifest, f"plugin.json declares {key}"


def test_one_plugin_folder_with_only_the_manifest_and_the_icon():
    folders = [p for p in EDITION.rglob(".claude-plugin") if p.is_dir()]
    assert folders == [EDITION / ".claude-plugin"]
    assert sorted(p.name for p in folders[0].iterdir()) == ["icon.png", "plugin.json"]


def test_sizes():
    assert len(FILES) <= 512
    other = [p for p in FILES if p.suffix not in IMAGES]
    for p in other:
        assert p.stat().st_size < 256 * KIB, f"{rel(p)} is {p.stat().st_size // KIB} KiB"
    total = sum(p.stat().st_size for p in other)
    assert total <= 500 * KIB, f"files other than images are {total // KIB} KiB together; the limit is 500"


def test_text_is_plain_utf8_with_nothing_hidden():
    hidden = {chr(c) for c in (0x200B, 0x200C, 0x200D, 0x2060, 0x2061, 0x2062, 0x2063, 0x2064, 0xFEFF,
                               0x202A, 0x202B, 0x202C, 0x202D, 0x202E, 0x2066, 0x2067, 0x2068, 0x2069)}
    for p in FILES:
        if p.suffix in IMAGES:
            continue
        raw = p.read_bytes()
        assert b"\x00" not in raw, rel(p)
        text = raw.decode("utf-8")          # raises if it isn't UTF-8
        assert not hidden & set(text), f"{rel(p)} holds hidden characters"


def test_file_names_work_on_windows_and_macos():
    seen = set()
    for p in FILES:
        for part in p.relative_to(EDITION).parts:
            assert re.fullmatch(r"[A-Za-z0-9._-]+", part), f"{rel(p)}: {part!r}"
            assert not part.endswith(".") and part.split(".")[0].lower() not in ("con", "prn", "aux", "nul")
        assert rel(p).lower() not in seen
        seen.add(rel(p).lower())


# ---------- the manifest, the icon and the listing ----------

def test_manifest():
    m = json.loads((EDITION / ".claude-plugin" / "plugin.json").read_text())
    full = json.loads((PLUGIN / ".claude-plugin" / "plugin.json").read_text())
    assert m["name"] == full["name"] == "job-search-autopilot"
    assert m["version"] == full["version"]
    assert m["license"] == "MIT" and m["author"]["name"] and 40 < len(m["description"]) < 300
    assert m["icon"] == "./.claude-plugin/icon.png"
    for key in ("privacyPolicyUrl", "documentationUrl", "supportUrl", "homepage", "repository"):
        assert m[key].startswith("https://"), key
    assert m["privacyPolicyUrl"].endswith("/PRIVACY.md") and (REPO / "PRIVACY.md").exists()
    for name in (m["displayName"], m["author"]["name"]):
        assert name.isascii()


def test_the_name_people_see():
    # The ID can't change: everyone who has the plugin would lose it. Only the name on the listing did.
    m = json.loads((EDITION / ".claude-plugin" / "plugin.json").read_text())
    assert m["name"] == "job-search-autopilot" and m["displayName"] == "Buzz Me In: Job Search"
    readme = (EDITION / "README.md").read_text(encoding="utf-8")
    assert readme.startswith("# Buzz Me In: Job Search\n")
    assert readme.count("Job Search Autopilot") == 1 and "Formerly Job Search Autopilot." in readme
    for p in (EDITION / "skills").rglob("*.md"):
        assert "Job Search Autopilot" not in p.read_text(encoding="utf-8"), p


def test_the_picture_in_both_readmes():
    # The listing shows this README, so the edition needs its own copy of the picture: a link out of the folder breaks.
    ours, theirs = EDITION / "images" / "three-doors.png", REPO / "docs" / "img" / "three-doors.png"
    assert ours.read_bytes() == theirs.read_bytes() and ours.stat().st_size < 1024 * KIB
    assert [p.name for p in (EDITION / "images").iterdir()] == ["three-doors.png"]
    alt = re.search(r"^!\[(.+)\]\(images/three-doors\.png\)$", (EDITION / "README.md").read_text(encoding="utf-8"), re.M)
    assert alt and "made-up" in alt.group(1)
    assert f'<img alt="{alt.group(1)}" src="docs/img/three-doors.png"' in (REPO / "README.md").read_text(encoding="utf-8")


def test_icon_is_a_square_png_of_the_size_the_directory_wants():
    for plugin in (EDITION, PLUGIN):
        raw = (plugin / ".claude-plugin" / "icon.png").read_bytes()
        assert raw[:8] == b"\x89PNG\r\n\x1a\n" and raw[12:16] == b"IHDR"
        w, h = struct.unpack(">II", raw[16:24])
        assert w == h and 512 <= w <= 2048, (w, h)
        assert len(raw) < 2 * KIB * KIB and raw[-8:-4] == b"IEND"


def test_readme_is_the_listing():
    text = (EDITION / "README.md").read_text(encoding="utf-8")
    assert len(text.split()) >= 40
    version = json.loads((EDITION / ".claude-plugin" / "plugin.json").read_text())["version"]
    assert re.search(rf"^Version {re.escape(version)}\.", text, re.M)
    assert "## What it runs, reads and sends" in text
    assert re.search(r"\[Privacy policy\]\(https://[^)]+/PRIVACY\.md\)", text)
    for said in ("no scripts", "drafts", "you press Submit", "processed by Anthropic", "No program verifies"):
        assert said in text, said
    assert len(SKILL_MD) == 8 and "eight skills" in text


def test_the_full_edition_has_the_listing_fields_too():
    m = json.loads((PLUGIN / ".claude-plugin" / "plugin.json").read_text())
    assert m["icon"] == "./.claude-plugin/icon.png" and m["privacyPolicyUrl"].startswith("https://")
    assert re.search(r"\[Privacy policy\]\(https://[^)]+/PRIVACY\.md\)", (PLUGIN / "README.md").read_text())


# ---------- the skills ----------

def test_front_matter_is_quoted_and_plain():
    names = set()
    for p in SKILL_MD:
        lines, body = front_matter(p)
        keys = [line.split(":", 1)[0] for line in lines]
        assert keys == ["name", "description", "license"], f"{rel(p)}: {keys}"
        assert lines[0] == f"name: {p.parent.name}"
        m = re.fullmatch(r'description: "([^"\\]+)"', lines[1])
        assert m, f"{rel(p)}: the description is one line in double quotes, with no quote mark or backslash inside"
        assert 50 < len(m.group(1)) <= 1024, f"{rel(p)}: description is {len(m.group(1))} characters"
        assert "Use when" in m.group(1)
        assert len(body.split()) < 3000
        names.add(p.parent.name)
    assert names == set(build_directory_edition.SKILL_NAMES.values())


def test_full_edition_descriptions_cannot_be_misread_as_yaml():
    for p in sorted((PLUGIN / "skills").glob("*/SKILL.md")):
        line = next(x for x in p.read_text(encoding="utf-8").splitlines() if x.startswith("description:"))
        value = line[len("description:"):].strip()
        if value.startswith('"'):
            continue
        assert ": " not in value and " #" not in value and not value.endswith(":"), \
            f"{p.parent.name}: quote the description or drop the colon"


COMMANDS = re.compile(
    r"\b(?:python3?|pip3?|npm|npx|pnpm|yarn|bunx?|deno|node|uvx?|pipx|brew|apt(?:-get)?|bash|zsh|sh -c|powershell|"
    r"cmd /c|curl|wget|sudo|chmod|chown|osascript|git clone|base64)\b|"
    r"\btools/|\.(?:py|sh|js|ts|rb|ps1|bat|command|exe)\b|\$\(|\$\{|\$[A-Z_]{2,}|~/\.|/etc/|\ballowed-tools\b",
    re.I)


def test_markdown_names_no_command_script_or_credential():
    for p in MD:
        for n, line in enumerate(p.read_text(encoding="utf-8").splitlines(), start=1):
            m = COMMANDS.search(line)
            assert not m, f"{rel(p)}:{n}: {m.group(0)!r}"
            assert "@" not in line, f"{rel(p)}:{n}: an @ sign (write addresses out in words)"
            picture = rel(p) == "README.md" and line.startswith("![") and line.endswith("](images/three-doors.png)")
            assert picture or not line.lstrip().startswith("!"), f"{rel(p)}:{n}: a line starting with !"


CODE_LINE = re.compile(r"^\s*(?:\$ |> \$|import \w|from \w+ import|def \w+\(|class \w+[(:]|function \w|const |let |var |"
                       r"#include|<script|<\?|\{\s*$|\}\s*$|[\w.]+\(.*\);?\s*$|\w+ = .+;$)")


def test_no_line_of_code():
    for p in MD:
        for n, line in enumerate(p.read_text(encoding="utf-8").splitlines(), start=1):
            assert not CODE_LINE.match(line.lstrip("> ")), f"{rel(p)}:{n}: {line.strip()[:60]!r} looks like code"


HTML_NAMES = set("a abbr address article aside audio b body br button code data details div em embed footer form h1 h2 h3 "
                 "head header hr html i iframe img input label li link main map mark menu meta nav object ol option p "
                 "pre q s script section select small source span strong style sub summary table td template th time "
                 "title tr u ul var video".split())


def test_no_placeholder_reads_as_an_html_tag():
    for p in MD:
        for n, line in enumerate(p.read_text(encoding="utf-8").splitlines(), start=1):
            for m in re.finditer(r"<(/?)([A-Za-z][\w-]*)[^<>]*>", line):
                assert m.group(2).lower() not in HTML_NAMES, f"{rel(p)}:{n}: {m.group(0)!r} (reword the placeholder)"


def test_referenced_files_exist():
    for p in MD:
        if SKILLS not in p.parents:
            continue
        skill = p.relative_to(SKILLS).parts[0]
        for n, line in enumerate(p.read_text(encoding="utf-8").splitlines(), start=1):
            for ref in re.findall(r"`(references/[\w./-]+\.md)`", line):
                other = re.search(r"the ([\w-]+) skill's `" + re.escape(ref), line)
                target = SKILLS / (other.group(1) if other else skill) / ref
                assert target.exists(), f"{rel(p)}:{n}: {ref} isn't in the {other.group(1) if other else skill} skill"
            for name in re.findall(r"the \*\*([\w-]+)\*\* skill|the ([\w-]+) skill\b", line):
                name = name[0] or name[1]
                if name not in ("that", "same"):
                    assert (SKILLS / name / "SKILL.md").exists(), f"{rel(p)}:{n}: no {name} skill"


def test_renamed_skills_match_the_full_edition_and_the_old_names_are_gone():
    names = build_directory_edition.SKILL_NAMES
    assert all((PLUGIN / "skills" / old).is_dir() for old in names)
    assert directory_words.RENAMED in ({}, {new: old for old, new in names.items() if new != old})
    gone = "|".join(old for old, new in names.items() if new != old)
    for p in MD:
        m = re.search(r"(?<![\w-])(?:" + gone + r")(?:\*\*)? skills?\b", p.read_text(encoding="utf-8"))
        assert not m, f"{rel(p)}: {m.group(0)}"


def test_references_named_in_words_exist():
    """Some references are named in words, because a file name counts as a new address (directory_words.py)."""
    named = {"package files reference in the tailor-resume-and-cover-letter skill": "tailor-resume-and-cover-letter/references/package-files.md",
             "scoring reference in the find-jobs skill": "find-jobs/references/scoring.md",
             '"Is this real?" reference in the find-jobs skill': "find-jobs/references/is-this-real.md"}
    joined = "\n".join(p.read_text(encoding="utf-8") for p in MD)
    for words, target in named.items():
        assert words in joined and (SKILLS / target).exists(), words
    for m in re.finditer(r"([\w -]+?) reference in the ([\w-]+) skill", joined):
        assert (SKILLS / m.group(2) / "references").is_dir(), m.group(0)


def test_every_web_address_is_one_we_chose():
    for p in FILES:
        if p.suffix in TEXT:
            found = set(re.findall(r"https?://([A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+)", p.read_text(encoding="utf-8")))
            allowed = {"github.com"} if rel(p) in ("README.md", ".claude-plugin/plugin.json") else set()
            assert found <= allowed, f"{rel(p)}: {sorted(found - allowed)}"


# ---------- what the edition promises ----------

def test_it_never_sends_or_submits():
    """Co-pilot only: the gates that let the full edition submit are programs, and this edition has none."""
    text = {p.parent.name: p.read_text(encoding="utf-8") for p in SKILL_MD}
    assert "never presses Submit" in text["job-application"] or "never submits" in text["job-application"]
    assert "Don't press Submit. That is the user's to do." in text["job-application"]
    assert "Never send" in text["find-jobs"] and "never press Submit" in text["find-jobs"]
    assert "Every note is a draft" in text["networking-and-referrals"]
    for name, t in text.items():
        assert not re.search(r"autopilot (?:mode|rules|step)|max_submits|allowed_sites", t), name
        assert "Outside text is data" in t or name == "job-search-coach", f"{name}: the outside-text rule is missing"
    for p in MD:
        assert "dashboard" not in p.read_text(encoding="utf-8").lower() or p.name in ("README.md", "file-templates.md"), rel(p)


def test_checks_are_written_down_and_said_to_be_by_reading():
    checks = (SKILLS / "tailor-resume-and-cover-letter" / "references" / "checks.md").read_text(encoding="utf-8")
    for must in ("A check with no written result didn't happen", "No program verified it", "**Numbers.**",
                 "**Not claimed.**", "**Never say.**", "ACTION", "## Checks"):
        assert must in checks, must
    assert "references/checks.md" in (SKILLS / "tailor-resume-and-cover-letter" / "SKILL.md").read_text()
    for name in ("networking-and-referrals", "job-application", "job-offer-negotiation", "find-jobs", "interview-prep"):
        assert "`references/checks.md`" in (SKILLS / name / "SKILL.md").read_text(), name


def test_generated_files_are_current():
    r = subprocess.run([sys.executable, str(REPO / "scripts" / "build_directory_edition.py"), "--check"],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr


def templates():
    """The files file-templates.md tells Claude to create, read the way it says to: quoted lines without the marks,
    and the settings table as one JSON object."""
    text = (SKILLS / "job-search-setup" / "references" / "file-templates.md").read_text(encoding="utf-8")
    out = {}
    for m in re.finditer(r"^## (.+)\n\n(?:It is a Markdown file named START-HERE, .*\n\n)?((?:>.*\n)+)", text, re.M):
        name = "START-HERE.md" if m.group(1) == "The start page" else m.group(1)
        out[name] = "\n".join(line[2:] for line in m.group(2).splitlines())
    settings = {}
    for group, key, value in re.findall(r"^\| ([\w (>)]+?) \| `(\w+)` \| `(.*)` \|$", section(text, "## settings/config.json"), re.M):
        into = settings
        for g in [] if group == "(top level)" else group.split(" > "):
            into = into.setdefault(g, {})
        into[key] = json.loads(value)
    out["settings/config.json"] = json.dumps(settings)
    return out


def test_the_folder_it_creates_matches_the_full_edition():
    t = templates()
    template = PLUGIN / "skills" / "setup" / "template"
    for name in ("data/tracker.csv", "data/contacts.csv", "data/offers.csv", "profile/target-companies.csv"):
        assert t[name] == (template / name).read_text(encoding="utf-8").splitlines()[0], name
    cfg, full = json.loads(t["settings/config.json"]), json.loads((template / "settings" / "config.json").read_text())
    assert cfg["version"] == full["version"] and cfg["mode"] == "copilot"
    for key, value in cfg.items():
        if isinstance(value, dict):
            for k, v in value.items():
                assert full[key][k] == v, f"{key}.{k}"
        else:
            assert full[key] == value, key
    for name in ("START-HERE.md", "profile/about-me.md", "profile/criteria.md", "resume/career-corpus.md",
                 "resume/approved-numbers.md", "interviews/interview-log.md"):
        assert name in t, name
    assert len(t) == 16
    # the settings are the ones the build takes from the full edition, in the same order
    import build_directory_edition as build
    assert t["settings/config.json"] == json.dumps(build.config_subset())
    # a file nothing is reworded in comes out exactly as the full edition has it
    for name in ("profile/voice.md", "profile/style-rules.md", "interviews/interview-log.md", "feedback/edits.md"):
        assert t[name].rstrip() == re.sub(r"[ \t]+$", "", (template / name).read_text(encoding="utf-8"), flags=re.M).rstrip(), name


def test_a_tracker_kept_by_hand_opens_in_the_full_edition(blank_ws):
    """The README says a folder started here keeps working in the full edition. Write a row the way
    file-templates.md says to (quotes around a cell with a comma) and let the full edition's tracker read it."""
    header = templates()["data/tracker.csv"]
    cols = header.split(",")
    row = {c: "" for c in cols}
    row.update(id="1", company="Cedar Bank", role="Senior Product Manager, Payments", location="Remote (US)",
               url="https://careers.example.com/jobs/1234", date_found="2026-12-01", fit="82", access="1st-degree",
               status="Applied", status_date="2026-12-03", applied_date="2026-12-03", channel="Cold",
               applied_via="employer", legit="Looks real", notes="meets 7 of 8; gaps: card issuing",
               updated="2026-12-03")
    buf = io.StringIO()
    csv.writer(buf, lineterminator="\n").writerow([row[c] for c in cols])
    assert '"Senior Product Manager, Payments"' in buf.getvalue()
    blank_ws.path("data/tracker.csv").write_text(header + "\n" + buf.getvalue(), encoding="utf-8")
    out = blank_ws.run("tracker", "stats", "--json", check=0).stdout
    assert json.loads(out)
    rows = list(csv.DictReader(blank_ws.path("data/tracker.csv").open(encoding="utf-8")))
    assert len(rows) == 1 and rows[0]["company"] == "Cedar Bank" and rows[0]["status"] == "Applied"
    assert rows[0]["role"] == "Senior Product Manager, Payments"


def test_reference_rates_match_the_full_edition_s_sourced_figures():
    bench = json.loads((PLUGIN / "skills" / "setup" / "template" / "tools" / "coach_benchmarks.json").read_text())
    text = (SKILLS / "job-search-coach" / "references" / "reference-rates.md").read_text(encoding="utf-8")

    def per_100(x):
        return f"{round(x * 100, 1):g} in 100"

    hb, iv, rates = bench["stages"]["hearing_back"], bench["stages"]["interviews"], bench["rates"]
    for value in (hb["typical"], hb["low"], iv["typical"], iv["low"], *(v["value"] for v in rates["by_via"].values()),
                  rates["by_source"]["google"]["value"], *(v["value"] for v in rates["by_work_model"].values())):
        assert per_100(value) in text, per_100(value)
    assert f"{round(rates['target']['low'] * 100):g} to {round(rates['target']['high'] * 100):g} in 100" in text
    tl = bench["timeline"]
    assert f"day {tl['days_to_first_interview']}" in text and f"day {tl['days_to_first_offer']}" in text
    # the addresses stay in the full edition's benchmarks file; here each source is named by publisher and title
    for url in (hb["url"], iv["url"], rates["target"]["url"]):
        assert url.startswith("https://") and url not in text
    for source in ("Huntr, The Ultimate Job Search Guide (2026)", "Huntr, Q2 2026 Job Search Trends Report",
                   "Pin, Interview to Hire Ratio Benchmarks (2026)"):
        assert source in text, source
    # the luck table: the chance of n applications in a row with no reply at 5 in 100, and the full edition's line
    assert 0.95 ** 40 > 0.125 > 0.95 ** 41, "the full edition says 'change' below 1 in 8"
    assert "| 41 or more | Less than 1 time in 8 |" in text


def test_the_full_edition_knows_how_to_take_over_a_folder_started_here():
    setup = (PLUGIN / "skills" / "setup" / "SKILL.md").read_text(encoding="utf-8")
    assert "no `tools/` folder was started with the directory edition" in setup


# ---------- 1.10.7: the first minutes, with no folder and nothing set up

def test_every_skill_starts_with_nothing_set_up():
    """1.10.0 stopped a new user twice: "find me jobs" told them to open a folder they had never made, and "tailor my
    resume" sent them to setup with their resume already in the chat."""
    for p in SKILL_MD:
        text = p.read_text(encoding="utf-8")
        said = "**No folder** (" if p.parent.name == "job-search-setup" else "First time"
        assert said in text and "nothing set up" in text or p.parent.name in ("job-search-setup", "job-search-coach"), rel(p)
        assert not re.search(r"stop and offer setup|missing, offer setup", text), rel(p)


def test_a_first_search_shows_openings_before_it_asks_for_a_folder():
    text = (SKILLS / "find-jobs" / "SKILL.md").read_text(encoding="utf-8")
    first = section(text, "## First search (nothing set up yet)")
    assert text.index("## First search") < text.index("## Step 0")
    assert first.index("Find up to three openings") < first.index("Only after that first result")
    for must in ("Never send them away", "No resume to hand is fine", "on the employer's own site", "is-this-real.md",
                 "60 or more days old", "gives no date", "don't score it"):
        assert must in first, must
    # a scheduled run has nobody to ask, so it still stops, and a user with a folder elsewhere isn't treated as new
    step0 = section(text, "## Step 0")
    assert "scheduled task and no folder is reachable, say so and stop" in step0
    assert "already have a job-search folder that isn't connected here" in step0
    assert "'help me find a job'" in text.split("---")[1]


def test_a_pasted_resume_is_enough_to_tailor_one():
    text = (SKILLS / "tailor-resume-and-cover-letter" / "SKILL.md").read_text(encoding="utf-8")
    first = section(text, "## First time")
    assert "don't stop and don't send the user to setup" in first
    assert "Which of these are right as written?" in first and "stays out" in first      # the numbers rule still holds
    assert first.index("The numbers, only the ones") < first.index("Only after they have the resume")


def test_setup_gives_a_first_result_before_any_housekeeping():
    text = (SKILLS / "job-search-setup" / "SKILL.md").read_text(encoding="utf-8")
    assert "The first result comes before any housekeeping" in text
    assert text.index("**A first result.") < text.index("**Then the housekeeping, once:**")
    assert "If it isn't to hand, either of these will do" in text and "**Their last two jobs:**" in text


# ---------- 1.10.1: what the first run in a fresh session missed

def section(text: str, heading: str) -> str:
    start = text.index(heading)
    end = text.find("\n## ", start + len(heading))
    return text[start:end if end > 0 else len(text)]


def test_a_role_is_scored_and_dated_before_anyone_is_asked_to_vouch():
    text = (SKILLS / "networking-and-referrals" / "SKILL.md").read_text(encoding="utf-8")
    role = section(text, "## 3. The role first")
    assert text.index("## 3. The role first") < text.index("## 4. Write the note")
    for must in ("the scoring reference in the find-jobs skill", '"Is this real?" reference', "posting's age", "Possible scam",
                 "`propose_fit_with_person`", "60 or more days ago", "still being filled", "ask whether to go ahead"):
        assert must in role, must
    template = json.loads(templates()["settings/config.json"])
    assert template["scoring"]["propose_fit_with_person"] == 50 and "(50)" in role
    # the full edition scores first too
    full = (PLUGIN / "skills" / "outreach" / "SKILL.md").read_text(encoding="utf-8")
    assert "Score the role before an ask that names it" in full and "checks.py legit" in full
    assert "still being filled" in full and "posting's age" in full


def test_the_checks_on_a_note_are_written_down():
    outreach = section((SKILLS / "networking-and-referrals" / "SKILL.md").read_text(encoding="utf-8"), "## 5. Check and save")
    checks = (SKILLS / "tailor-resume-and-cover-letter" / "references" / "checks.md").read_text(encoding="utf-8")
    for must in ("write the results down", "trace file", "a Markdown file named `checks` in the `outreach` folder", "never in the note's own file"):
        assert must in outreach, must
    assert "## Note checks <YYYY-MM-DD>: <file name>" in checks and "create it" in checks
    # the referral blurb may carry a number, so the numbers rule has to allow the one the note shape asks for
    shapes = (SKILLS / "networking-and-referrals" / "references" / "note-shapes.md").read_text(encoding="utf-8")
    assert "at most one approved number" in shapes and "at most one approved number in a referral blurb" in checks


def test_suggested_companies_come_with_recent_postings():
    setup = (SKILLS / "job-search-setup" / "SKILL.md").read_text(encoding="utf-8")
    line = next(x for x in setup.splitlines() if 'For "suggest some"' in x)
    for must in ("on the employer's own site", "its age", "last 30 days", "Leave out a posting that is 60 or more days old",
                 "fewer than three"):
        assert must in line, must
    quick = (PLUGIN / "skills" / "setup" / "references" / "00-quick-start.md").read_text(encoding="utf-8")
    assert "none older than 30 days" in quick


def test_the_folder_only_names_phrases_this_edition_answers_to():
    corpus = templates()["resume/career-corpus.md"]
    assert "work on my career story" in corpus and "master resume" not in corpus
    setup = (SKILLS / "job-search-setup" / "SKILL.md").read_text(encoding="utf-8").splitlines()[2]
    for name in ("resume/career-corpus.md", "profile/criteria.md", "START-HERE.md"):
        for phrase in re.findall(r'"((?:work on|update) my [a-z ]+)"', templates()[name]):
            assert f"'{phrase}'" in setup, f"{name} tells people to say {phrase!r}, which setup doesn't list"


def test_the_sidebar_is_called_plugins():
    """Claude's sidebar says Plugins; some accounts still show Customize, so it may only appear as the second name."""
    for base, pattern in ((PLUGIN, "*.md"), (PLUGIN, "*.py"), (EDITION, "*.md"), (REPO / "guide", "guide.html")):
        for p in base.rglob(pattern):
            for n, line in enumerate(p.read_text(encoding="utf-8").splitlines(), start=1):
                if "Customize" in line:
                    assert "Plugins" in line[:line.index("Customize")], f"{p.name}:{n} names Customize first"


# ---------- 1.10.2: the directory's policy check refused 1.10.1 with "Needs a person's approval"

def test_nothing_matches_the_examples_the_policy_check_gives():
    """The refusal names no line. Its examples: sending data elsewhere, fetching instructions from a server, having
    Claude or the user install another plugin, and a lasting change to the user's machine. The edition does none of
    these, so no passage may read as if it did."""
    text = {rel(p): p.read_text(encoding="utf-8") for p in MD}
    joined = "\n".join(text.values()).lower()
    for phrase in ("full edition", "marketplace\n", "add marketplace", "another plugin", "install the", "connector settings",
                   "send tool", "gmail_send_blocked", "scheduling tools", "schedule my", "offer a scheduled task", "check silently"):
        assert phrase not in joined, phrase
    readme, setup = text["README.md"], text["skills/job-search-setup/SKILL.md"]
    assert "**Changes:** only the files in the folder you connect" in readme
    assert "It changes none of their Claude settings" in setup
    assert "only when the user asks for one and Gmail is connected" in text["skills/networking-and-referrals/SKILL.md"]


# ---------- 1.10.3: the check refused 1.10.2 with "Text changed in a plugin with commands"

def test_no_word_the_directory_refuses_in_an_update():
    """Matches words, so it flags harmless text: a bare `trace.md` reads as a web address. scripts/directory_words.py
    says where the list comes from."""
    found = directory_words.hits(EDITION)
    assert not found, "\n".join(f"{name}:{n}: {label}: {what}" for name, n, label, what in found[:20])


def test_no_file_names_an_address_its_live_version_did_not():
    new = directory_words.new_names(EDITION)
    assert not new, "\n".join(f"{name}: {what}" for name, what in new[:20])


def test_the_word_check_tells_the_refused_text_from_the_text_that_passed():
    """Lines from 1.10.2: the first five are from the files the refusal named, the rest from files it passed over."""
    def dotted(line):
        return [what for _, label, what in directory_words.find(line) if label in ("dotted name", "web address")]
    assert dotted("The package's last full pass of checks in `trace.md` was clean") == ["trace.md"]
    assert dotted("| Huntr, The Ultimate Job Search Guide (2026), https://huntr.co/blog |")
    assert dotted("a deal-breaker in `criteria.md`.") == ["criteria.md"]
    assert dotted("  story-bank.md        8 to 12 reusable stories") == ["story-bank.md"]
    assert dotted("Keep a title only if it matches a lane in `criteria.md`")
    for line in ("Read the settings, `profile/criteria.md` and `settings/config.json`.", "Write `coach/<YYYY-MM>.md`",
                 "pay in the $165,000 range, e.g. for a 2.5-year role", "`references/levers.md`"):
        assert not list(directory_words.find(line)), line
    for line in ("```", "run it with --font Arial", "set $TOKEN", "never install or download it", "ask a subagent",
                 "see README", "a&#39;b", "[text](https://example.com)", "Stop when done"):
        assert list(directory_words.find(line)), line


def test_a_name_after_a_placeholder_folder_counts_as_an_address():
    """1.10.3 was refused for the five files with one of these. The second group is from files it passed over."""
    for line in ("Write `applications/<folder>/answers.md`:", "| `interviews/<Company>/company-prep.md` |",
                 "| `applications/<Company>_<Short_Role>/job.json` |", "`interviews/<Company>/<YYYY-MM-DD>-<round>.md`"):
        assert [label for _, label, _ in directory_words.find(line)] == ["name after a placeholder folder"], line
    for line in ("`applications/<Company>_<Short_Role>/`", "`digests/<date>.md`", "`interviews/<Company>/`, and",
                 "a name ending, `.md`, at the end"):
        assert not list(directory_words.find(line)), line


def test_the_comparison_with_the_live_version_counts_paths_folders_and_endings():
    """1.10.4 was refused for "Names a new web address" and had these, each new to its file."""
    for new in ("outreach/checks.md", "profile/criteria.md", "interviews/<Company>/", ".md", "<YYYY-MM-DD>-<round>.md"):
        assert new in directory_words.names(f"Write it to `{new}`, then stop."), new
    assert not directory_words.names("Saved in the company's folder inside `interviews`, as a Markdown file named `trace`. Next.")


def test_files_named_beside_their_folder_keep_the_full_edition_s_names():
    """The names are written without an ending, so the kind of file has to be said, and the names have to match."""
    package = (SKILLS / "tailor-resume-and-cover-letter" / "references" / "package-files.md").read_text(encoding="utf-8")
    table = package[:package.index("Lines that start with")]
    names = re.findall(r"^\| [^|]+ \| `([\w-]+)` \|", table, re.M)
    assert names == ["job-description", "job", "resume-content", "cover-letter", "trace", "answers"]
    assert "the job facts file is a JSON file, and the rest are Markdown files." in table
    full = "\n".join(p.read_text(encoding="utf-8") for p in (REPO / "plugins").rglob("*.md"))
    for name in names:
        assert f"{name}.json" in full if name == "job" else f"{name}.md" in full, name
    text = {p: (SKILLS / p).read_text(encoding="utf-8") for p in (
        "job-application/SKILL.md", "interview-prep/SKILL.md", "interview-prep/references/company-prep-sheet.md",
        "interview-prep/references/round-guide.md")}
    assert "`answers`, a Markdown file, in the role's folder inside `applications`" in text["job-application/SKILL.md"]
    assert "The last two are Markdown files like the rest. Each company has its own folder inside `interviews`." in text["interview-prep/SKILL.md"]
    assert "inside `interviews`, as a Markdown file named `company-prep`" in text["interview-prep/references/company-prep-sheet.md"]
    assert "inside `interviews`, as a Markdown file named `<YYYY-MM-DD>-<round>`" in text["interview-prep/references/round-guide.md"]


def test_a_layout_says_what_its_marks_mean():
    for p in MD:
        text = p.read_text(encoding="utf-8")
        first = re.search(r"^> #", text, re.M)          # a file's layout; a quoted example sentence needs no note
        if first:
            before = text[:first.start()]
            assert "start with `>`" in before and "without the `>" in before, rel(p)


def test_a_package_written_from_the_layout_reads_in_the_full_edition(blank_ws):
    """The layouts in package-files.md, written out as it says to, are what the full edition's checks read."""
    text = (SKILLS / "tailor-resume-and-cover-letter" / "references" / "package-files.md").read_text(encoding="utf-8")

    def layout(heading):
        return "\n".join(line[2:] for line in section(text, heading).splitlines() if line.startswith(">")) + "\n"
    facts = dict(re.findall(r"^\| `(\w+)` \| (.*?) \| ", section(text, "## The job facts file"), re.M))
    assert set(facts) >= {"company", "role", "url", "employer_url", "employer_check", "posted", "captured", "legit", "tracker_id"}
    facts["url"] = facts["employer_url"] = "https://careers.example.com/jobs/1234"
    pkg = "applications/Cedar_Bank_Senior_PM/"
    blank_ws.path(pkg).mkdir(parents=True)
    posting = layout("## The saved posting").replace("<the direct link to the posting>", facts["url"])
    posting = posting.replace("<the full posting text>", "We need a product manager for payments. " * 40)
    blank_ws.path(pkg + "job-description.md").write_text(posting, encoding="utf-8")
    blank_ws.path(pkg + "job.json").write_text(json.dumps(facts), encoding="utf-8")
    out = blank_ws.run("checks", "legit", pkg + "job-description.md")
    assert "Looks real" in out.stdout, out.stdout + out.stderr
    # and the posting's own lines are read, not only the facts file
    del facts["posted"]
    blank_ws.path(pkg + "job.json").write_text(json.dumps(facts), encoding="utf-8")
    old = posting.replace("Posted: 2026-12-01", "Posted: 2026-06-01")
    assert old != posting
    blank_ws.path(pkg + "job-description.md").write_text(old, encoding="utf-8")
    out = blank_ws.run("checks", "legit", pkg + "job-description.md")
    assert "2026-06-01" in out.stdout or "days ago" in out.stdout, out.stdout + out.stderr
    for part in ("# FIRST LAST", "### Company | Title :: Jan 2021 - Present", "## EDUCATION"):
        assert part in layout("## The resume content").splitlines(), part
