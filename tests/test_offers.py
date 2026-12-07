"""tools/offer_compare.py: the offer stage's records and comparison (made-up offers for the test person)."""
import json

HEADER = ("company,role,status,as_of,source,currency,fx_usd,base,band_min,band_max,bonus_target,equity_total,"
          "equity_type,equity_vest_years,signing,signing_clawback,start_date,decision_deadline,title_level,manager,office,notes\n")
LUMEN = ("Lumen Pay,Senior PM Payments,written,2026-12-04,offer letter 12/4,USD,,185000,170000,195000,18500,120000,"
         "late_private,4,20000,prorated over 12 months,2027-01-11,2099-12-09,Senior PM (L5),Avery Brooks,Remote,\n")
HARBOR = "Harbor Health,Senior PM Member Experience,verbal,2026-12-05,recruiter call 12/5,USD,,178000,,,,,,,,,,,,,Chicago 2 days,\n"


def write(ws, *rows):
    ws.path("data/offers.csv").write_text(HEADER + "".join(rows))


def test_template_has_an_empty_offers_file(blank_ws):
    assert blank_ws.path("data/offers.csv").read_text() == HEADER
    assert blank_ws.run("offer_compare", "--check").returncode == 0


def test_values_and_missing_items(ws):
    write(ws, LUMEN, HARBOR)
    data = {o["company"]: o for o in json.loads(ws.run("offer_compare", "--json", check=0).stdout)}
    lumen = data["Lumen Pay"]
    # base + bonus + equity x 0.6 / 4 years + sign-on / 4
    assert lumen["annualized"] == 185000 + 18500 + 120000 * 0.6 / 4 + 20000 / 4
    assert lumen["first_year"] == 185000 + 18500 + 20000
    assert lumen["four_year"] == 4 * (185000 + 18500) + 72000 + 20000
    assert lumen["missing_in_writing"] == [] and lumen["open"]
    harbor = data["Harbor Health"]
    assert "decision deadline" in harbor["missing_in_writing"] and "equity" in harbor["unknowns"]


def test_floors_from_the_config(ws):
    ws.set_config(offers={"total_comp_floor": 200000, "total_comp_target": 240000, "base_floor": 180000})
    write(ws, LUMEN, HARBOR)
    data = {o["company"]: o for o in json.loads(ws.run("offer_compare", "--json", check=0).stdout)}
    assert data["Lumen Pay"]["tier"] == "above your floor"
    assert data["Harbor Health"]["tier"] == "below your floor"
    page = ws.run("offer_compare", check=0).stdout
    assert "base is below your base floor ($180,000)" in page


def test_write_makes_the_compare_page(ws):
    write(ws, LUMEN)
    ws.run("offer_compare", "--write", check=0)
    page = ws.path("offers/compare.md").read_text()
    assert "Lumen Pay, Senior PM Payments" in page and "all 9 items in writing" in page


def test_check_catches_bad_rows(ws):
    write(ws, LUMEN.replace("written", "maybe").replace("185000", "199000"), HARBOR.replace("recruiter call 12/5", ""))
    out = ws.run("offer_compare", "--check").stdout
    assert ws.run("offer_compare", "--check").returncode == 1
    assert "status 'maybe'" in out and "base is above band_max" in out and "source is blank" in out
    assert ws.run("offer_compare", "--write").returncode == 1 and not ws.path("offers/compare.md").exists()


def test_doctor_warns_before_a_deadline(ws):
    import datetime as dt
    soon = (dt.date.today() + dt.timedelta(days=2)).isoformat()
    write(ws, LUMEN.replace("2099-12-09", soon))
    items = json.loads(ws.run("doctor", "--json", check=0).stdout)
    assert any(i["area"] == "Offers" and "2 day(s)" in i["message"] for i in items), items
