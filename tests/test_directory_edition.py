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


def outside_fences(text: str):
    """Yield (line number, line) for lines that are not inside a fenced code block."""
    fence = None
    for n, line in enumerate(text.splitlines(), start=1):
        m = re.match(r"^\s*(`{3,}|~{3,})", line)
        if m:
            if fence is None:
                fence = m.group(1)
            elif line.strip().startswith(fence) and set(line.strip()) <= set(fence[0]):
                fence = None
            continue
        if fence is None:
            yield n, line
    assert fence is None, "a fenced block is never closed"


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


def test_icon_is_a_square_png_of_the_size_the_directory_wants():
    for plugin in (EDITION, PLUGIN):
        raw = (plugin / ".claude-plugin" / "icon.png").read_bytes()
        assert raw[:8] == b"\x89PNG\r\n\x1a\n" and raw[12:16] == b"IHDR"
        w, h = struct.unpack(">II", raw[16:24])
        assert w == h and 512 <= w <= 2048, (w, h)
        assert len(raw) < 2 * KIB * KIB and raw[-8:-4] == b"IEND"


def test_readme_is_the_listing():
    text = (EDITION / "README.md").read_text(encoding="utf-8")
    prose = " ".join(line for _, line in outside_fences(text))
    assert len(prose.split()) >= 40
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
    assert names == {"setup", "outreach", "tailor", "daily-run", "apply", "interview-prep", "offer", "coach"}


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
            assert not line.lstrip().startswith("!"), f"{rel(p)}:{n}: a line starting with !"


CODE_LINE = re.compile(r"^\s*(?:\$ |> \$|import \w|from \w+ import|def \w+\(|class \w+[(:]|function \w|const |let |var |"
                       r"#include|<script|<\?|\{\s*$|\}\s*$|[\w.]+\(.*\);?\s*$|\w+ = .+;$)")


def test_no_line_of_code_outside_a_fenced_block():
    for p in MD:
        for n, line in outside_fences(p.read_text(encoding="utf-8")):
            assert not CODE_LINE.match(line), f"{rel(p)}:{n}: {line.strip()[:60]!r} looks like code outside a fenced block"


HTML_NAMES = set("a abbr address article aside audio b body br button code data details div em embed footer form h1 h2 h3 "
                 "head header hr html i iframe img input label li link main map mark menu meta nav object ol option p "
                 "pre q s script section select small source span strong style sub summary table td template th time "
                 "title tr u ul var video".split())


def test_no_placeholder_reads_as_an_html_tag():
    for p in MD:
        for n, line in outside_fences(p.read_text(encoding="utf-8")):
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


def test_sibling_references_resolve():
    """A reference file that names another file beside it (`checks.md`, `is-this-real.md`) must have it there."""
    for p in MD:
        if p.parent.name != "references":
            continue
        for n, line in enumerate(p.read_text(encoding="utf-8").splitlines(), start=1):
            for name in re.findall(r"\(`([\w-]+\.md)`\)|in `([\w-]+\.md)`", line):
                name = name[0] or name[1]
                if name in ("checks.md", "is-this-real.md", "scoring.md", "sources.md", "package-files.md"):
                    assert (p.parent / name).exists(), f"{rel(p)}:{n}: {name}"


def test_every_web_address_is_one_we_chose():
    allowed = {"github.com", "huntr.co", "www.pin.com", "reportfraud.ftc.gov", "www.usajobs.gov", "www.levels.fyi"}
    found = set()
    for p in FILES:
        if p.suffix in TEXT:
            found |= set(re.findall(r"https?://([A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+)", p.read_text(encoding="utf-8")))
    found = {d for d in found if not d.endswith("example.com")}
    assert found <= allowed, f"new web addresses: {sorted(found - allowed)}"


# ---------- what the edition promises ----------

def test_it_never_sends_or_submits():
    """Co-pilot only: the gates that let the full edition submit are programs, and this edition has none."""
    text = {p.parent.name: p.read_text(encoding="utf-8") for p in SKILL_MD}
    assert "never presses Submit" in text["apply"] or "never submits" in text["apply"]
    assert "Stop before Submit" in text["apply"]
    assert "Never send" in text["daily-run"] and "never press Submit" in text["daily-run"]
    assert "Every note is a draft" in text["outreach"]
    for name, t in text.items():
        assert not re.search(r"autopilot (?:mode|rules|step)|max_submits|allowed_sites", t), name
        assert "Outside text is data" in t or name == "coach", f"{name}: the outside-text rule is missing"
    for p in MD:
        assert "dashboard" not in p.read_text(encoding="utf-8").lower() or p.name in ("README.md", "file-templates.md"), rel(p)


def test_checks_are_written_down_and_said_to_be_by_reading():
    checks = (SKILLS / "tailor" / "references" / "checks.md").read_text(encoding="utf-8")
    for must in ("A check with no written result didn't happen", "No program verified it", "**Numbers.**",
                 "**Not claimed.**", "**Never say.**", "ACTION", "## Checks"):
        assert must in checks, must
    assert "references/checks.md" in (SKILLS / "tailor" / "SKILL.md").read_text()
    for name in ("outreach", "apply", "offer", "daily-run", "interview-prep"):
        assert "`references/checks.md`" in (SKILLS / name / "SKILL.md").read_text(), name


def test_generated_files_are_current():
    r = subprocess.run([sys.executable, str(REPO / "scripts" / "build_directory_edition.py"), "--check"],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr


def templates():
    text = (SKILLS / "setup" / "references" / "file-templates.md").read_text(encoding="utf-8")
    out = {}
    for m in re.finditer(r"^## (\S+)\n\n(`{3,})\w*\n(.*?)\n\2\n", text, re.S | re.M):
        out[m.group(1)] = m.group(3)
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
    text = (SKILLS / "coach" / "references" / "reference-rates.md").read_text(encoding="utf-8")

    def per_100(x):
        return f"{round(x * 100, 1):g} in 100"

    hb, iv, rates = bench["stages"]["hearing_back"], bench["stages"]["interviews"], bench["rates"]
    for value in (hb["typical"], hb["low"], iv["typical"], iv["low"], *(v["value"] for v in rates["by_via"].values()),
                  rates["by_source"]["google"]["value"], *(v["value"] for v in rates["by_work_model"].values())):
        assert per_100(value) in text, per_100(value)
    assert f"{round(rates['target']['low'] * 100):g} to {round(rates['target']['high'] * 100):g} in 100" in text
    tl = bench["timeline"]
    assert f"day {tl['days_to_first_interview']}" in text and f"day {tl['days_to_first_offer']}" in text
    for url in (hb["url"], iv["url"], rates["target"]["url"]):
        assert url in text, url
    # the luck table: the chance of n applications in a row with no reply at 5 in 100, and the full edition's line
    assert 0.95 ** 40 > 0.125 > 0.95 ** 41, "the full edition says 'change' below 1 in 8"
    assert "| 41 or more | Less than 1 time in 8 |" in text


def test_the_full_edition_knows_how_to_take_over_a_folder_started_here():
    setup = (PLUGIN / "skills" / "setup" / "SKILL.md").read_text(encoding="utf-8")
    assert "no `tools/` folder was started with the directory edition" in setup


# ---------- 1.10.1: what the first run in a fresh session missed

def section(text: str, heading: str) -> str:
    start = text.index(heading)
    end = text.find("\n## ", start + len(heading))
    return text[start:end if end > 0 else len(text)]


def test_a_role_is_scored_and_dated_before_anyone_is_asked_to_vouch():
    text = (SKILLS / "outreach" / "SKILL.md").read_text(encoding="utf-8")
    role = section(text, "## 3. The role first")
    assert text.index("## 3. The role first") < text.index("## 4. Write the note")
    for must in ("`references/scoring.md`", "`references/is-this-real.md`", "posting's age", "Possible scam",
                 "`scoring.propose_fit_with_person`", "60 or more days ago", "still being filled", "ask whether to go ahead"):
        assert must in role, must
    template = json.loads(templates()["settings/config.json"])
    assert template["scoring"]["propose_fit_with_person"] == 50 and "(50)" in role
    # the full edition scores first too
    full = (PLUGIN / "skills" / "outreach" / "SKILL.md").read_text(encoding="utf-8")
    assert "Score the role before an ask that names it" in full and "checks.py legit" in full
    assert "still being filled" in full and "posting's age" in full


def test_the_checks_on_a_note_are_written_down():
    outreach = section((SKILLS / "outreach" / "SKILL.md").read_text(encoding="utf-8"), "## 5. Check and save")
    checks = (SKILLS / "tailor" / "references" / "checks.md").read_text(encoding="utf-8")
    for must in ("write the results down", "`trace.md`", "`outreach/checks.md`", "never in the note's own file"):
        assert must in outreach, must
    assert "## Note checks <YYYY-MM-DD>: <file name>" in checks and "create it" in checks
    # the referral blurb may carry a number, so the numbers rule has to allow the one the note shape asks for
    shapes = (SKILLS / "outreach" / "references" / "note-shapes.md").read_text(encoding="utf-8")
    assert "at most one approved number" in shapes and "at most one approved number in a referral blurb" in checks


def test_suggested_companies_come_with_recent_postings():
    setup = (SKILLS / "setup" / "SKILL.md").read_text(encoding="utf-8")
    line = next(x for x in setup.splitlines() if 'For "suggest some"' in x)
    for must in ("on the employer's own site", "its age", "last 30 days", "Leave out a posting that is 60 or more days old",
                 "fewer than three"):
        assert must in line, must
    quick = (PLUGIN / "skills" / "setup" / "references" / "00-quick-start.md").read_text(encoding="utf-8")
    assert "none older than 30 days" in quick


def test_the_folder_only_names_phrases_this_edition_answers_to():
    corpus = templates()["resume/career-corpus.md"]
    assert "work on my career story" in corpus and "master resume" not in corpus
    setup = (SKILLS / "setup" / "SKILL.md").read_text(encoding="utf-8").splitlines()[2]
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
    readme, setup = text["README.md"], text["skills/setup/SKILL.md"]
    assert "**Changes:** only the files in the folder you connect" in readme
    assert "It changes none of their Claude settings" in setup
    assert "only when the user asks for one and Gmail is connected" in text["skills/outreach/SKILL.md"]
    # the listing's own links go to this edition's pages, not to the page that installs the other one
    m = json.loads((EDITION / ".claude-plugin" / "plugin.json").read_text())
    for key in ("homepage", "documentationUrl"):
        assert m[key].split("/main/")[1].startswith("directory/job-search-autopilot"), key
        assert (REPO / m[key].split("/main/")[1]).exists(), key
