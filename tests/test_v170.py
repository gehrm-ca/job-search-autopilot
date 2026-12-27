"""1.7.0: the access engine, the ten-minute start, being found, and reach. Made-up people only (tests/fixtures/network)."""
import csv
import json
import re
import shutil
from pathlib import Path

import pytest

from conftest import FIX, PLUGIN

NET = FIX / "network"
TOOLS = PLUGIN / "skills" / "setup" / "template" / "tools"
SKILLS = PLUGIN / "skills"
TODAY = "2026-12-14"                       # a Monday


@pytest.fixture
def net(ws, monkeypatch):
    """The test person with a 400-person network: a full export from Dec 1, 60 emailed people, 6 named people."""
    monkeypatch.setenv("JSA_TODAY", TODAY)
    (ws.root / "data" / "private").mkdir(parents=True, exist_ok=True)
    shutil.copy(NET / "Connections-full.csv", ws.path("data/private/Connections-2026-12-01.csv"))
    shutil.copy(NET / "email-contacts.csv", ws.path("data/email-contacts.csv"))
    shutil.copy(NET / "contacts.csv", ws.path("data/contacts.csv"))
    return ws


def best(ws, company):
    return json.loads(ws.run("paths", "best", company, "--json", check=0).stdout)


def rows(ws, rel):
    with ws.path(rel).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def add_roles(ws, *companies):
    for i, c in enumerate(companies):
        ws.run("tracker", "add", "--company", c, "--role", "Senior Product Manager", "--status", "Shortlisted",
               "--score", 90 - i, "--fit", 90 - i, "--url", f"https://example.com/jobs/{i}", check=0)
    return {r["company"]: r["id"] for r in rows(ws, "data/tracker.csv")}


# ---------------------------------------------------------------- ACCESS-1, 3, 4: the map and the best path
def test_map_finds_the_expected_paths(net):
    out = net.run("paths", "build", check=0).stdout
    assert "403 people" in out and "8 at your target companies" in out
    assert best(net, "Lumen Pay")["best"]["name"] == "Dana Whitfield"
    h = best(net, "Harbor Health")["best"]
    assert (h["name"], h["kind"], h["tie"]) == ("Rhea Kapoor", "refer", "emailed")     # company from the email domain
    assert "September 2026" in h["why"]
    t = best(net, "Tidewater Logistics")
    assert t["best"]["kind"] == "catchup" and not t["warm"] and t["suggest"]
    o = best(net, "Orbit Analytics")["best"]
    assert (o["name"], o["kind"], o["tie"]) == ("Miles Okafor", "intro", "close")
    assert best(net, "Fernway Payments")["best"]["kind"] == "recruiter"
    c = best(net, "Cedar Bank")
    assert c["best"] is None and any("linkedin.com/search/results/people" in s and "Lakeshore" in s for s in c["suggest"])


def test_a_colleague_ranks_above_a_connection_only_alumnus(net):
    net.run("paths", "build", check=0)
    b = best(net, "Lumen Pay")
    assert b["best"]["tie"] == "colleague" and b["best"]["kind"] == "refer"
    assert "worked together at Northgate Bank, 2017 to 2020" in b["best"]["why"]
    assert "last in June 2026" in b["best"]["why"]
    alts = [(a["name"], a["tie"]) for a in b["alternates"]]
    assert alts[0] == ("Owen Castillo", "alumni") and alts[1] == ("Pia Lindqvist", "connected")


def test_ties_change_in_one_word(net):
    net.run("paths", "build", check=0)
    net.run("paths", "tie", "Pia Lindqvist", "close", check=0)
    assert best(net, "Lumen Pay")["best"]["name"] == "Pia Lindqvist"
    assert net.run("paths", "tie", "Pia Lindqvist", "bestie").returncode == 2
    net.run("paths", "where", "Sol Ferreira", "Cedar Bank", check=0)       # the "who's where" pass
    w = best(net, "Cedar Bank")["best"]
    assert w["name"] == "Sol Ferreira" and "you said they work at Cedar Bank" in w["why"]
    net.run("paths", "where", "Wren Sato", "Sable Cards", check=0)         # someone the user marked a stranger
    assert best(net, "Sable Cards")["best"] is None


def test_coverage_and_gaps(net):
    net.run("paths", "build", check=0)
    c = json.loads(net.run("paths", "coverage", "--tier", "1", "--json", check=0).stdout)
    assert (c["companies"], c["with_path"], c["warm"]) == (2, 2, 2)
    gaps = net.run("paths", "gaps", "--tier", "2", check=0).stdout
    assert "Cedar Bank: no one you know there yet" in gaps and "Fernway Payments" in gaps     # a recruiter is no way in


# ---------------------------------------------------------------- ACCESS-2: names-only exports
def test_a_names_only_export_is_explained_and_filled_from_email(ws, monkeypatch):
    monkeypatch.setenv("JSA_TODAY", TODAY)
    (ws.root / "data" / "private").mkdir(parents=True, exist_ok=True)
    shutil.copy(NET / "Connections-names-only.csv", ws.path("data/private/Connections-2026-12-22-names-only.csv"))
    shutil.copy(NET / "email-contacts.csv", ws.path("data/email-contacts.csv"))
    out = ws.run("paths", "build", check=0).stdout
    assert "names only" in out and "Dec 20, 2026" in out and "paths.py where" in out
    assert best(ws, "Harbor Health")["best"]["name"] == "Rhea Kapoor"
    assert best(ws, "Tidewater Logistics")["best"] is None
    # and the 1.6.1 import path says the same
    shutil.copy(NET / "Connections-names-only.csv", ws.path("inbox/Connections.csv"))
    p = ws.run("match_connections", check=3)
    assert "Dec 20, 2026" in p.stdout


def test_a_full_export_kept_before_the_cutoff_still_gives_companies(net):
    shutil.copy(NET / "Connections-names-only.csv", net.path("data/private/Connections-2026-12-22-names-only.csv"))
    out = net.run("paths", "build", check=0).stdout
    assert "Companies come from your full export of 2026-12-01" in out
    assert best(net, "Tidewater Logistics")["best"]["name"] in ("Una Bell", "Theo Marsh")
    assert "as of your LinkedIn export of 2026-12-01" in best(net, "Tidewater Logistics")["best"]["why"]


# ---------------------------------------------------------------- ACCESS-5: the run order
def test_the_run_order_is_asks_then_path_applications_then_at_most_two_cold(net):
    net.run("paths", "build", check=0)
    add_roles(net, "Lumen Pay", "Tidewater Logistics", "Harbor Health", "Fernway Payments", "Orbit Analytics", "Cedar Bank")
    asks = json.loads(net.run("paths", "asks", "--json", check=0).stdout)
    assert [(a["company"], a["kind"]) for a in asks] == [("Lumen Pay", "refer"), ("Harbor Health", "refer"),
                                                         ("Orbit Analytics", "intro")]   # warm first, never a recruiter
    plan = json.loads(net.run("run_plan", "--json", check=0).stdout)
    assert plan["asks"] == 3 and plan["cold_today"] <= 2
    assert [o.split(" ")[0] for o in plan["order"]] == ["replies", "up", "applications", "up"]
    assert "ask" in plan["order"][1] and "cold" in plan["order"][3]
    net.set_config(pace={"light_week_until": "2099-01-01"})
    light = json.loads(net.run("run_plan", "--json", check=0).stdout)
    assert light["light_week"] and light["asks"] == 3                  # a light week keeps the asks
    net.set_config(access={"cold_per_day": 5}, volume={"cold_apps_per_week": 1})
    assert json.loads(net.run("run_plan", "--json", check=0).stdout)["cold_today"] <= 1


def test_asks_per_day_counts_what_was_drafted_today(net):
    net.run("paths", "build", check=0)
    ids = add_roles(net, "Lumen Pay", "Harbor Health", "Orbit Analytics", "Tidewater Logistics")
    net.set_config(access={"asks_per_day": 2})
    net.run("paths", "asked", "Dana Whitfield", "--company", "Lumen Pay", "--kind", "refer", "--role-id", ids["Lumen Pay"], check=0)
    left = json.loads(net.run("paths", "asks", "--json", check=0).stdout)
    assert [a["name"] for a in left] == ["Rhea Kapoor"]


# ---------------------------------------------------------------- ACCESS-6: three ask shapes
@pytest.mark.parametrize("name,channel,kind", [("01-dana-whitfield-refer.txt", "message", "refer"),
                                               ("02-miles-okafor-intro.txt", "email", "intro"),
                                               ("03-una-bell-catchup.txt", "message", "catchup"),
                                               ("04-iris-navarro-reconnect.txt", "message", "reconnect")])
def test_the_ask_shapes_pass_the_note_check(ws, name, channel, kind):
    src = NET / "asks" / name
    assert len(src.read_text().split()) <= 120
    p = ws.run("checks", "note", src, "--channel", channel, "--kind", kind)
    assert p.returncode == 0 and "CLEAN" in p.stdout, p.stdout


def test_the_note_check_catches_a_bad_ask(ws, tmp_path):
    f = tmp_path / "bad.txt"
    f.write_text("Hi Una, would you refer me for the product job at Tidewater? We connected in 2021.\nJordan\n")
    catch = ws.run("checks", "note", f, "--kind", "catchup").stdout
    assert "a catch-up note asks for nothing" in catch
    refer = ws.run("checks", "note", f, "--kind", "refer").stdout
    assert "ASK FIRST" in refer and "NO LINK" in refer
    f.write_text("Hi Iris, thinking of you. Do you have 15 minutes for a call?\nJordan\n")
    assert "doesn't ask for time" in ws.run("checks", "note", f, "--kind", "reconnect").stdout
    f.write_text(" ".join(["word"] * 130))
    assert "under 120" in ws.run("checks", "note", f, "--kind", "intro").stdout
    assert ws.run("checks", "note", f, "--kind", "beg").returncode == 2


# ---------------------------------------------------------------- ACCESS-7: tracking, one nudge, thanks
def test_an_ask_holds_the_role_then_one_nudge_then_thanks(net, monkeypatch):
    net.run("paths", "build", check=0)
    ids = add_roles(net, "Lumen Pay")
    out = net.run("paths", "asked", "Dana Whitfield", "--company", "Lumen Pay", "--kind", "refer",
                  "--role-id", ids["Lumen Pay"], check=0).stdout
    assert "K001" in out and "held" in out
    t = rows(net, "data/tracker.csv")[0]
    assert (t["referrer"], t["referral_status"]) == ("Dana Whitfield", "drafted")
    net.run("paths", "ask", "K001", "--status", "sent", check=0)
    assert rows(net, "data/tracker.csv")[0]["referral_status"] == "asked"
    monkeypatch.setenv("JSA_TODAY", "2026-12-18")                       # 4 business days: not yet
    assert "No nudges due" in net.run("paths", "nudges", check=0).stdout
    monkeypatch.setenv("JSA_TODAY", "2026-12-21")                       # 5 business days
    assert "K001 Dana Whitfield" in net.run("paths", "nudges", check=0).stdout
    net.run("paths", "ask", "K001", "--nudged", check=0)
    assert "No nudges due" in net.run("paths", "nudges", check=0).stdout   # never two
    done = net.run("paths", "ask", "K001", "--status", "referred", check=0).stdout
    assert "thank-you, whatever happens next" in done
    assert rows(net, "data/tracker.csv")[0]["referral_status"] == "referred"
    a = rows(net, "data/asks.csv")[0]
    assert set(a) >= {"name", "company", "role_id", "kind", "status", "nudged", "thanked"}


def test_a_catchup_never_holds_an_application(net):
    net.run("paths", "build", check=0)
    ids = add_roles(net, "Tidewater Logistics")
    net.run("paths", "asked", "Una Bell", "--company", "Tidewater Logistics", "--kind", "catchup",
            "--role-id", ids["Tidewater Logistics"], check=0)
    assert rows(net, "data/tracker.csv")[0]["referral_status"] == ""


# ---------------------------------------------------------------- ACCESS-8: conversations started
def test_conversations_started_lead_the_digest_dashboard_and_coach(net):
    net.run("paths", "build", check=0)
    net.run("paths", "asked", "Miles Okafor", "--company", "Orbit Analytics", "--kind", "intro", check=0)
    net.run("paths", "ask", "K001", "--status", "sent", check=0)
    net.run("paths", "ask", "K001", "--status", "intro", check=0)
    c = json.loads(net.run("paths", "conversations", "--json", check=0).stdout)
    assert (c["total"], c["asks_answered"], c["asks_sent"]) == (1, 1, 1)
    note = json.loads(net.run("coach", "note-data", check=0).stdout)
    assert note["conversations"]["week"]["total"] == 1 and note["conversations"]["tier1_paths"]["with_path"] == 2
    net.run("build_dashboard", check=0)
    assert '"conversations"' in net.path("dashboard.html").read_text()
    assert "Conversations started this week" in (TOOLS / "dashboard_template.html").read_text()
    digest = (SKILLS / "daily-run" / "references" / "digest.md").read_text()
    assert "Conversations started this week" in digest and "Interviews coming up, Ask, Apply" in digest
    assert "more-asks" in (TOOLS / "coach.py").read_text()


# ---------------------------------------------------------------- ACCESS-9: reconnect
def test_reconnect_notes_for_ties_quiet_a_year(net):
    net.run("paths", "build", check=0)
    r = json.loads(net.run("paths", "revive", "--json", check=0).stdout)
    assert len(r) == 2 and r[0]["name"] == "Iris Navarro" and r[0]["tie"] == "colleague"
    assert not [x for x in r if x["company"] == "Cedarline Credit"]       # current colleagues aren't reconnects
    net.run("paths", "asked", "Iris Navarro", "--kind", "reconnect", check=0)
    r = json.loads(net.run("paths", "revive", "--json", check=0).stdout)
    assert len(r) == 1 and r[0]["name"] != "Iris Navarro"


# ---------------------------------------------------------------- ACCESS-10: privacy
def test_the_map_keeps_no_addresses_and_feedback_never_reads_it(net):
    out = net.run("paths", "build", check=0).stdout
    assert "Dropped 1 email address" in out
    net.run("paths", "asked", "Dana Whitfield", "--company", "Lumen Pay", "--kind", "refer", check=0)
    for rel in ("data/network.csv", "data/asks.csv"):
        assert "@" not in net.path(rel).read_text()
    src = (TOOLS / "feedback.py").read_text()
    for name in ("network.csv", "asks.csv", "email-contacts", "data/private", "import paths"):
        assert name not in src


def test_a_quiet_search_leaves_out_the_current_employer(net):
    net.set_config(situation={"quiet_search": {"enabled": True, "current_employer": "Cedarline Credit"}})
    net.run("paths", "build", check=0)
    assert not [r for r in rows(net, "data/network.csv") if "cedarline" in r["company"].lower()]
    net.set_config(situation={"quiet_search": {"enabled": False, "current_employer": ""}})
    net.run("paths", "build", check=0)
    assert len([r for r in rows(net, "data/network.csv") if r["company"] == "Cedarline Credit"]) == 30


# ---------------------------------------------------------------- ACCESS-11: config
def test_the_access_settings_are_in_the_template():
    cfg = json.loads((PLUGIN / "skills" / "setup" / "template" / "settings" / "config.json").read_text())
    assert cfg["access"] == {"asks_per_day": 3, "cold_per_day": 2, "revive_per_week": 2, "nudge_days": 5,
                             "sources": ["linkedin", "email", "corpus", "schools", "named"]}


def test_sources_can_be_turned_off(net):
    net.set_config(access={"sources": ["linkedin", "corpus"]})
    out = json.loads(net.run("paths", "build", "--json", check=0).stdout)
    assert out["sources"]["email"] == 0 and out["sources"]["named"] == 0 and out["people"] == 400


def test_the_skills_use_the_map():
    out = (SKILLS / "outreach" / "SKILL.md").read_text()
    assert "paths.py best" in out and "--kind" in out and "paths.py asked" in out and "references/network-map.md" in out
    assert (SKILLS / "outreach" / "references" / "network-map.md").exists()
    shapes = (SKILLS / "outreach" / "references" / "note-shapes.md").read_text()
    for shape in ("**Refer**", "**Intro**", "**15-minute catch-up**", "**Reconnect**"):
        assert shape in shapes
    run = (SKILLS / "daily-run" / "SKILL.md").read_text()
    assert "## Step 1d: asks to people you know" in run and "cold_today" in run
    assert "paths.py build" in (SKILLS / "setup" / "references" / "05-linkedin.md").read_text()


# ---------------------------------------------------------------- START: the ten-minute start
PERSONAS = FIX / "personas"


@pytest.mark.parametrize("who", ["riley-chen", "morgan-patel", "sam-rivera"])
def test_resume_numbers_become_approved_in_one_confirmation(blank_ws, who):
    inputs = json.loads((PERSONAS / "inputs.json").read_text())[who]
    resume = PERSONAS / f"{who}.md"
    listed = json.loads(blank_ws.run("quickstart", "numbers", resume, "--json", check=0).stdout)
    assert 4 <= len(listed) <= 6 and all(x["numbers"] for x in listed)
    assert not any("@" in x["phrase"] or "555" in x["phrase"] for x in listed)     # the contact line is no claim
    est = ",".join(map(str, inputs["estimates"])) or "0"
    blank_ws.run("quickstart", "approve", resume, "--all", "--estimate", est, check=0)
    canon = blank_ws.path("resume/approved-numbers.md").read_text()
    assert canon.count("| Q") == len(listed) and canon.count("| estimate |") == len(inputs["estimates"])
    p = blank_ws.run("checks", "numbers", resume)
    assert p.returncode == 0 and "CLEAN" in p.stdout, p.stdout


def test_only_the_confirmed_numbers_are_approved(blank_ws):
    resume = PERSONAS / "morgan-patel.md"
    blank_ws.run("quickstart", "approve", resume, "--ids", "1,2", check=0)
    p = blank_ws.run("checks", "numbers", resume)
    assert p.returncode == 1 and "24%" in p.stdout                     # turnover wasn't confirmed: still flagged


def test_the_rest_of_setup_arrives_one_short_step_a_day(blank_ws, monkeypatch):
    monkeypatch.setenv("JSA_TODAY", TODAY)
    assert "Setup is done" in blank_ws.run("quickstart", "next", check=0).stdout     # the full interview: nothing here
    blank_ws.set_config(quick_start={"on": True})
    steps = json.loads(blank_ws.run("quickstart", "status", "--json", check=0).stdout)
    assert steps[0]["key"] == "safety" and all(s["minutes"] <= 5 for s in steps) and len(steps) == 11
    assert steps[1]["key"] == "linkedin_export"
    blank_ws.set_config(safety={"gmail_send_blocked": True})                # 1.7.1: the safety step comes first
    nxt = blank_ws.run("quickstart", "next", check=0).stdout
    assert nxt.startswith("Setup, 3 minutes:") and '"skip"' in nxt
    blank_ws.run("quickstart", "skip", "linkedin_export", check=0)
    assert json.loads(blank_ws.run("quickstart", "next", "--json", check=0).stdout)["key"] == "network"
    monkeypatch.setenv("JSA_TODAY", "2026-12-15")                       # a skipped step waits behind the others
    assert json.loads(blank_ws.run("quickstart", "next", "--json", check=0).stdout)["key"] == "network"
    blank_ws.set_config(setup={"schedule": True})
    assert "schedule" not in [s["key"] for s in json.loads(blank_ws.run("quickstart", "status", "--json", check=0).stdout)]
    doc = blank_ws.run("doctor", check=0).stdout
    assert "short step(s) left after the quick start" in doc
    assert blank_ws.run("quickstart", "skip", "nap").returncode == 2


def test_the_clock_times_the_start(blank_ws):
    blank_ws.set_config(quick_start={"on": True, "started_at": "2026-12-14T09:00:00"})
    blank_ws.set_config(quick_start={"first_package_at": "2026-12-14T09:08:30"})
    assert "9 minutes to the first package" in blank_ws.run("quickstart", "clock", "show", check=0).stdout
    blank_ws.run("quickstart", "clock", "package", check=0)                 # the first package time is kept
    assert blank_ws.config()["quick_start"]["first_package_at"] == "2026-12-14T09:08:30"


def test_the_ten_minute_start_is_the_default_for_new_users_only():
    setup = (SKILLS / "setup" / "SKILL.md").read_text()
    assert "New users start with the ten-minute start" in setup and "never see the short path" in setup
    assert "Upgrading to 1.7.0" in setup and "`quick_start.on` stays false" in setup
    quick = (SKILLS / "setup" / "references" / "00-quick-start.md").read_text()
    for need in ("Five inputs", "suggest some", "quickstart.py numbers", "CLEAN", "paths.py best", "nothing is scheduled",
                 "show me with sample data"):
        assert need.lower() in quick.lower(), need
    cfg = json.loads((PLUGIN / "skills" / "setup" / "template" / "settings" / "config.json").read_text())
    assert cfg["quick_start"] == {"on": False, "started_at": "", "first_package_at": "", "skipped": {}}
    digest = (SKILLS / "daily-run" / "references" / "digest.md").read_text()
    assert "quickstart.py next" in digest


def test_sample_data_opens_in_under_a_minute(blank_ws):
    import time
    t = time.time()
    blank_ws.run("build_dashboard", "--demo", check=0)
    assert time.time() - t < 60 and blank_ws.path("dashboard-demo.html").exists()
    assert "Conversations started" in blank_ws.path("dashboard-demo.html").read_text()


# ---------------------------------------------------------------- FOUND: being found
PROFILE = FIX / "profile"


def test_the_profile_check_suggests_only_terms_the_corpus_backs(ws_full):
    out = ws_full.run("checks", "profile", PROFILE / "linkedin-edits.md").stdout
    adds = re.findall(r"ADD\s+'([^']+)'", out)
    corpus = ws_full.path("resume/career-corpus.md").read_text().lower()
    assert adds and len(adds) <= 10 and all(t in corpus for t in adds), adds
    assert "sql" in adds                                                   # in four postings, backed, not in the edits
    for never in ("hipaa", "salesforce", "b2b", "mastercard", "il", "chicago"):   # posting-only terms and places
        assert never not in adds
    assert "CLEAN" in out.splitlines()[0]                                  # suggestions aren't findings


def test_a_quiet_search_gets_no_public_change(ws_full):
    ws_full.set_config(situation={"quiet_search": {"enabled": True, "current_employer": "Cedarline Credit"}})
    quiet = ws_full.run("checks", "profile", PROFILE / "linkedin-edits-quiet.md")
    assert quiet.returncode == 0 and "REVEALS" not in quiet.stdout, quiet.stdout
    loud = ws_full.run("checks", "profile", PROFILE / "linkedin-edits.md").stdout
    for item in ("'Open to Work'", "'Job preferences'", "\"I'm interested\""):
        assert f"REVEALS    the {item} change" in loud
    ws_full.set_config(situation={"quiet_search": {"enabled": False}})
    assert "REVEALS" not in ws_full.run("checks", "profile", PROFILE / "linkedin-edits.md").stdout


def test_the_proof_page_passes_the_package_checks(ws):
    (ws.root / "profile" / "proof").mkdir(parents=True, exist_ok=True)
    shutil.copy(PROFILE / "proof.md", ws.path("profile/proof/proof.md"))
    out = ws.run("proof", "build", "--no-pdf", check=0).stdout
    assert "3 case studies" in out and "Nothing is published" in out
    page = ws.path("profile/proof/index.html").read_text()
    assert page.startswith("<!DOCTYPE html>") and "<script" not in page and "http" not in page.split("<main>")[0]
    assert page.count('class="case"') == 3 and "Cedarline Credit" in page and 'name="viewport"' in page
    assert ws.run("proof", "check").returncode == 0
    ws.path("profile/proof/proof.md").write_text(ws.path("profile/proof/proof.md").read_text()
                                                  .replace("About $3M", "About $9M"))
    ws.run("proof", "build", "--no-pdf", check=0)
    bad = ws.run("checks", "proof", "profile/proof/index.html")
    assert bad.returncode == 1 and "$9M" in bad.stdout


def test_a_quiet_search_hides_the_current_employer_on_the_proof_page(ws):
    (ws.root / "profile" / "proof").mkdir(parents=True, exist_ok=True)
    shutil.copy(PROFILE / "proof.md", ws.path("profile/proof/proof.md"))
    ws.set_config(situation={"quiet_search": {"enabled": True, "current_employer": "Cedarline Credit"}})
    out = ws.run("proof", "build", "--no-pdf", check=0).stdout
    assert "employer's name is replaced" in out and "Cedarline" not in out
    page = ws.path("profile/proof/index.html").read_text()
    assert "Cedarline" not in page and "a consumer card lender" in page
    assert ws.run("proof", "check").returncode == 0
    ws.path("profile/proof/index.html").write_text(page.replace("a consumer card lender", "Cedarline Credit"))
    assert "EMPLOYER" in ws.run("checks", "proof", "profile/proof/index.html").stdout


def test_the_proof_pdf_makes_no_network_calls():
    src = (TOOLS / "proof.py").read_text()
    for flag in ("--disable-background-networking", "--disable-component-update", "--no-first-run"):
        assert flag in src
    assert "urllib" not in src and "requests" not in src


def test_someone_who_reached_out_leads_the_replies(ws, monkeypatch):
    monkeypatch.setenv("JSA_TODAY", TODAY)
    ws.run("tracker", "add", "--company", "Orbit Analytics", "--role", "Senior PM", "--status", "Screening", check=0)
    ws.run("tracker", "update", "J0001", "--reply_due", "2026-12-10", check=0)
    events = ws.path("data/events/inbound.json")
    events.parent.mkdir(parents=True, exist_ok=True)
    events.write_text(json.dumps([{"company": "Fernway Payments", "role": "Senior Product Manager, Payments", "stage": "Found",
                                   "source": "they reached out", "channel": "Inbound", "needs_reply": True,
                                   "contact": "Talia Brooks", "event_date": TODAY, "note": "recruiter wrote first"}]))
    ws.run("tracker", "apply-events", str(events), check=0)
    r = json.loads(ws.run("tracker", "replies", "--json", check=0).stdout)
    assert r[0]["company"] == "Fernway Payments" and r[0]["inbound"] and not r[1]["inbound"]
    row = [x for x in rows(ws, "data/tracker.csv") if x["company"] == "Fernway Payments"][0]
    assert row["source"] == "they reached out" and row["channel"] == "Inbound"
    assert "THEY REACHED OUT" in ws.run("tracker", "replies", check=0).stdout
    shapes = (SKILLS / "outreach" / "references" / "note-shapes.md").read_text()
    assert "**They reached out**" in shapes
    digest = (SKILLS / "daily-run" / "references" / "digest.md").read_text()
    assert "reached out**" in digest and '"source": "they reached out"' in (SKILLS / "daily-run" / "references" / "app-sync.md").read_text()


def test_two_linkedin_numbers_a_week_give_the_coach_a_trend(ws, monkeypatch):
    for day, appear, msgs in (("2026-11-23", 40, 0), ("2026-11-30", 52, 1), ("2026-12-07", 70, 2), ("2026-12-14", 88, 2)):
        monkeypatch.setenv("JSA_TODAY", day)
        ws.run("review", "visibility", "--appearances", appear, "--recruiter-messages", msgs, check=0)
    ws.run("review", "visibility", "--appearances", 90, check=0)          # the same week again: replaced, not added
    v = json.loads(ws.run("review", "visibility", "--json", check=0).stdout)
    assert v["appearances"]["values"] == [40, 52, 70, 90] and v["appearances"]["trend"] == "rising"
    assert json.loads(ws.run("coach", "note-data", check=0).stdout)["visibility"]["appearances"]["trend"] == "rising"
    assert ws.run("review", "visibility", "--appearances", "lots").returncode != 0


def test_the_be_found_skill_and_settings():
    skill = (SKILLS / "be-found" / "SKILL.md").read_text()
    for need in ("profile/linkedin-edits.md", "checks.py profile", "proof.py build", "proof.py check", "references/hosting.md",
                 "Nothing is published", "they reached out", "review.py visibility", "Share profile updates"):
        assert need in skill, need
    assert "Claude artifact" in (SKILLS / "be-found" / "references" / "hosting.md").read_text()
    assert "never in a first note to a stranger" in (SKILLS / "outreach" / "SKILL.md").read_text()
    cfg = json.loads((PLUGIN / "skills" / "setup" / "template" / "settings" / "config.json").read_text())
    assert cfg["found"] == {"proof_url": "", "proof_host": ""}


# ---------------------------------------------------------------- REACH
REPO = PLUGIN.parents[1]


def test_the_outcome_card_holds_counts_only(net):
    net.run("paths", "build", check=0)
    ids = add_roles(net, "Lumen Pay", "Harbor Health")
    net.run("paths", "asked", "Dana Whitfield", "--company", "Lumen Pay", "--kind", "refer", "--role-id", ids["Lumen Pay"], check=0)
    net.run("paths", "ask", "K001", "--status", "sent", check=0)
    net.run("paths", "ask", "K001", "--status", "referred", check=0)
    net.set_config(quick_start={"on": True, "started_at": "2026-12-14T09:00:00", "first_package_at": "2026-12-14T09:09:00"})
    out = net.run("feedback", "outcome", check=0).stdout
    card = json.loads(re.search(r"```json\n(.*?)\n```", out, re.S).group(1))
    assert card["asks_sent"] == 1 and card["referrals"] == 1 and card["conversations_started"] == 1
    assert card["minutes_to_first_package"] == 9 and set(card) >= {"weeks_active", "applications", "first_calls", "offers",
                                                                     "plugin_version"}
    for private in ("Dana", "Whitfield", "Lumen", "Harbor", "Jordan", "Cedarline", "@", "Senior Product"):
        assert private not in out.split("saved:")[0], private
    assert "Nothing was sent" in out and net.path(f"feedback/outcome-{TODAY}.md").exists()
    skill = (SKILLS / "feedback" / "SKILL.md").read_text()
    assert "feedback.py outcome" in skill and "share my outcome card" in skill


def test_the_readme_leads_with_getting_in():
    top = (REPO / "README.md").read_text().split("## How it works")[0]
    assert top.index("Get in through people") < top.index("Ten minutes to your first tailored package")
    assert "Private by design" in top
    readme = (REPO / "README.md").read_text()
    assert "how-it-works-light.png" in readme and "one-role-light.png" in readme and "### Two-minute demo" in readme
    assert "show me with sample data" in readme
    assert "Ask people you know" in (REPO / "guide" / "diagrams" / "how-it-works.html").read_text()


def test_the_faq_is_in_the_readme_the_guide_and_the_health_check(blank_ws):
    plugin_readme = (PLUGIN / "README.md").read_text()
    assert "## When setup gets stuck" in plugin_readme and "## What it runs, reads and sends" in plugin_readme
    assert "None of its scripts can reach the internet" in plugin_readme   # 1.8.0: Telegram removed
    guide = (REPO / "guide" / "guide.html").read_text()
    assert "My LinkedIn export has names only" in guide and "A package isn't CLEAN" in guide
    assert "The ten-minute start" in guide
    assert "When setup gets stuck" in blank_ws.run("doctor", check=0).stdout


def test_the_pilot_kit_and_directory_answers_are_ready_but_nothing_is_submitted():
    sub = (REPO / "docs" / "directory-submission.md").read_text()
    assert "Status: published" in sub and "The full edition is not submitted" in sub
    for q in ("read or store personal data", "send data to services other than", "How long is data kept",
              "under 18"):
        assert q in sub, q
    kit = (REPO / "docs" / "pilot-kit.md").read_text()
    assert "feedback.py outcome" in kit and "support.email" in kit and "ten minutes or less" in kit
    assert "data/private/" in (REPO / "PRIVACY.md").read_text()


def test_target_names_with_slashes_and_parent_companies_still_match(net):
    rows_ = list(csv.reader(net.path("profile/target-companies.csv").open()))
    rows_ = [r if r[0] != "Tidewater Logistics" else ["Tidewater Logistics / Tidewater Freight"] + r[1:] for r in rows_]
    rows_ = [r if r[0] != "Harbor Health" else ["Harbor Health (Harbor Group)"] + r[1:] for r in rows_]
    with net.path("profile/target-companies.csv").open("w", newline="") as f:
        csv.writer(f).writerows(rows_)
    net.run("paths", "build", check=0)
    assert best(net, "Tidewater Logistics / Tidewater Freight")["best"]["name"] in ("Una Bell", "Theo Marsh")
    assert best(net, "Harbor Health (Harbor Group)")["best"]["name"] == "Rhea Kapoor"


def test_the_tie_pass_lists_people_known_only_from_linkedin(net):
    net.run("paths", "build", check=0)
    out = net.run("paths", "people", "--tier", "1", check=0).stdout
    assert "Who do you know well?" in out and "Pia Lindqvist" in out and "Dana Whitfield" not in out
    net.run("paths", "tie", "Pia Lindqvist", "close", check=0)
    assert "Pia Lindqvist" not in net.run("paths", "people", "--tier", "1", check=0).stdout
