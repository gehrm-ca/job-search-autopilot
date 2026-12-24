"""1.6.1: LinkedIn's connections export drops company, title and email on December 20, 2026. The full export is
kept, a names-only one is explained instead of matching no one, and users are told to export in time."""
import json

from conftest import FIX, PLUGIN

NAMES_ONLY = ("Notes:\n\"Names only.\"\n\nFirst Name,Last Name,URL,Connected On\n"
              "Priya,Shah,https://www.linkedin.com/in/priya-example,12 Mar 2018\n"
              "Sam,Okafor,https://www.linkedin.com/in/sam-example,02 Feb 2020\n")


def meta(ws):
    return json.loads(ws.path("data/linkedin-export.json").read_text())


def test_full_export_is_matched_and_kept(ws, monkeypatch):
    monkeypatch.setenv("JSA_TODAY", "2026-12-14")
    ws.path("inbox/Connections.csv").write_text((FIX / "inbox" / "Connections.csv").read_text())
    out = ws.run("match_connections", check=0).stdout
    assert "work at" in out and "Don't delete it" in out
    assert not ws.path("inbox/Connections.csv").exists()
    kept = list(ws.path("data/private").glob("Connections-*.csv"))
    assert len(kept) == 1 and "names-only" not in kept[0].name
    m = meta(ws)
    assert m["full"] is True and m["rows"] == 4 and m["file"].startswith("data/private/")
    assert ws.run("match_connections", "--status").returncode == 0      # fresh and full before the cutoff
    ws.run("match_connections", check=0)                                 # reads the kept copy when the inbox is empty


def test_names_only_export_is_explained_not_matched(ws, monkeypatch):
    monkeypatch.setenv("JSA_TODAY", "2026-12-21")
    ws.path("inbox/Connections.csv").write_text(NAMES_ONLY)
    p = ws.run("match_connections", check=3)
    assert "no companies or titles" in p.stdout and "Dec 20, 2026" in p.stdout and "0 work at" not in p.stdout
    assert meta(ws)["full"] is False
    assert list(ws.path("data/private").glob("Connections-*-names-only.csv"))
    st = ws.run("match_connections", "--status", check=0).stdout       # after the cutoff: information, no nag
    assert "leave out companies" in st


def test_a_later_names_only_file_keeps_the_full_one(ws, monkeypatch):
    monkeypatch.setenv("JSA_TODAY", "2026-12-14")
    ws.path("inbox/Connections.csv").write_text((FIX / "inbox" / "Connections.csv").read_text())
    ws.run("match_connections", check=0)
    monkeypatch.setenv("JSA_TODAY", "2026-12-22")
    ws.path("inbox/Connections.csv").write_text(NAMES_ONLY)
    out = ws.run("match_connections", check=3).stdout
    assert "still kept and used for matching" in out
    assert meta(ws)["last_full"]["full"] is True
    assert "full Connections export from" in ws.run("match_connections", "--status", check=0).stdout
    assert "work at" in ws.run("match_connections", check=0).stdout      # the kept full copy, not the names-only one


def test_status_asks_for_an_export_before_the_cutoff(ws, monkeypatch):
    import sys
    sys.path.insert(0, str(ws.path("tools")))
    import match_connections as mc
    assert mc.status({}, "2026-12-14")[0] == 1
    assert mc.status({"full": False, "file_date": "2026-12-14"}, "2026-12-14")[0] == 1
    assert mc.status({"full": True, "file_date": "2026-09-01"}, "2026-12-14")[0] == 1      # old: ask for a fresh one
    assert mc.status({"full": True, "file_date": "2026-12-01"}, "2026-12-14")[0] == 0
    assert mc.status({"full": True, "file_date": "2026-09-01"}, "2026-12-21")[0] == 0      # kept, nothing to do
    monkeypatch.setenv("JSA_TODAY", "2026-12-14")
    out = ws.run("doctor").stdout
    assert "request your full Connections export before Dec 20, 2026" in out, out


def test_docs_explain_the_export_change():
    setup = (PLUGIN / "skills" / "setup" / "references" / "05-linkedin.md").read_text()
    inbox = (PLUGIN / "skills" / "setup" / "references" / "inbox.md").read_text()
    assert "December 20, 2026" in setup and "data/private/" in setup
    assert "Suggest deleting" not in inbox and "suggest deleting" not in setup.lower()
    assert "match_connections.py --status" in (PLUGIN / "skills" / "daily-run" / "SKILL.md").read_text()
    assert "names only since December 20, 2026" in (PLUGIN / "README.md").read_text()   # 1.8.1: the date has passed
