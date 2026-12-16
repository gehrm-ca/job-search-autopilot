"""Nothing personal ships: the maintainer's private terms, real-looking contact details, secrets."""
import re
import subprocess
import sys

from conftest import PLUGIN, REPO

JOB_BOARDS = {"linkedin.com", "indeed.com", "glassdoor.com", "ziprecruiter.com", "dice.com", "wellfound.com", "usajobs.gov"}
TEXT = {".md", ".py", ".json", ".csv", ".txt", ".html", ".command", ".yml", ".yaml"}


def files(root):
    return [p for p in root.rglob("*") if p.is_file() and p.suffix in TEXT and ".git" not in p.parts]


def test_scrub_clean():
    r = subprocess.run([sys.executable, str(REPO / "scripts" / "scrub.py")], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout


def test_scrub_catches_a_planted_term(tmp_path, monkeypatch):
    sys.path.insert(0, str(REPO / "scripts"))
    import scrub
    monkeypatch.setattr(scrub, "load_hashes", lambda: {scrub.h("zebra crossing"), scrub.h("5550100199")})
    f = tmp_path / "x.md"
    f.write_text("Met at the Zebra-Crossing offsite.\nCall +1 (555) 010-0199.\n")
    hits = [t for _, t in scrub.norm_terms(f.read_text()) if scrub.h(t) in scrub.load_hashes()]
    assert "zebra crossing" in hits and "5550100199" in hits, hits


def test_no_hint_of_whose_data_a_field_test_used():
    """The repo is public: field tests on real data say "82 real job postings", never whose."""
    rx = re.compile(r"maintainer'?s?\s+(?:own|real|saved|\d)|\bhis own (?:system|search|resume|drafts)|\bhis packages\b", re.I)
    bad = [f"{p.relative_to(REPO)}: {m.group(0)}" for p in files(REPO)
           for m in rx.finditer(p.read_text(encoding="utf-8", errors="ignore"))]
    assert not bad, bad


def test_only_example_emails_and_phones():
    bad = []
    for p in files(PLUGIN) + files(REPO / "tests" / "fixtures"):
        text = p.read_text(encoding="utf-8", errors="ignore")
        for m in re.finditer(r"[\w.+-]+@([\w-]+(?:\.[\w-]+)+)", text):
            dom = m.group(1).lower()
            job_alert_sender = re.search(r"alert|noreply|no-reply", m.group(0), re.I) and dom in JOB_BOARDS
            if not ((dom == "example.com" or dom.endswith(".example.com")) or dom.endswith(".example") or dom in ("email.com", "users.noreply.github.com") or job_alert_sender):
                bad.append(f"{p.relative_to(REPO)}: {m.group(0)}")
        for m in re.finditer(r"\b\d{3}[-. ]\d{3}[-. ]\d{4}\b", text):
            if not re.match(r"555[-. ]0[01]\d", m.group(0)) and not m.group(0).startswith("555"):
                bad.append(f"{p.relative_to(REPO)}: {m.group(0)}")
    assert not bad, bad


def test_no_secrets_or_local_paths():
    bad = []
    for p in files(REPO):
        if p.name in ("test_privacy.py",):
            continue
        text = p.read_text(encoding="utf-8", errors="ignore")
        if re.search(r"\b\d{8,10}:[A-Za-z0-9_-]{30,}\b", text):
            bad.append(f"{p.relative_to(REPO)}: looks like a Telegram bot token")
        if re.search(r"(ghp|gho|github_pat)_[A-Za-z0-9_]{20,}|sk-[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}", text):
            bad.append(f"{p.relative_to(REPO)}: looks like an API key")
        if re.search(r"/Users/(?!you\b|jordan\b|<)[A-Za-z0-9_.-]+/|/home/claude\b|/sessions/", text):
            bad.append(f"{p.relative_to(REPO)}: a local path")
    assert not bad, bad


def test_template_ships_no_personal_files():
    t = PLUGIN / "skills" / "setup" / "template"
    assert not (t / "settings" / "telegram.json").exists()
    assert not [p for p in (t / "applications").iterdir() if p.is_dir()]
    tracker = (t / "data" / "tracker.csv").read_text().strip().splitlines()
    assert len(tracker) == 1, "the template tracker must have only its header"
