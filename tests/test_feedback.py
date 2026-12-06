"""tools/feedback.py: the report carries what a maintainer needs and nothing personal."""
from conftest import FIX


def test_report_is_redacted(ws):
    ws.run("tracker", "add-json", FIX / "data" / "matches.json", check=0)
    what = ("Tailoring for Lumen Pay crashed after Jordan Lee pasted https://boards.greenhouse.io/lumenpay/jobs/4123456; "
            "email jordan.lee@example.com or call 555-010-2030. File /Users/jordan/Documents/Job Search/x.md")
    r = ws.run("feedback", "report", "--what", what, "--expected", "a package for Harbor Health", "--skill", "tailor", check=0)
    report = next(ws.path("feedback/reports").glob("*.md")).read_text()
    for secret in ("Jordan", "Lee", "Lumen Pay", "Harbor Health", "jordan.lee@example.com", "555-010-2030",
                   "greenhouse.io", "/Users/jordan", "Chicago", "160K"):
        assert secret.lower() not in report.lower(), f"{secret!r} leaked into the report:\n{report}"
    for keep in ("## What happened", "tailor", "Plugin version", "Python", "\"mode\": \"copilot\"", "Tracker (counts by stage)"):
        assert keep in report, f"{keep!r} missing:\n{report}"
    assert r.stdout.strip().endswith(".md")


def test_redact_command(ws, tmp_path):
    f = tmp_path / "t.txt"
    f.write_text("Write to sam@harbor.example or see www.example.com/x, phone (555) 010-2030.")
    out = ws.run("feedback", "redact", f, check=0).stdout
    assert "<email>" in out and "<link>" in out and "<phone>" in out
    assert "sam@" not in out


def test_report_without_setup(blank_ws):
    r = blank_ws.run("feedback", "report", "--what", "setup stopped at step 2", "--kind", "question", check=0)
    assert "(question)" in r.stdout
