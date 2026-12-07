#!/usr/bin/env python3
"""Offer comparison for the offer stage (standard library only).

  python3 tools/offer_compare.py            print the comparison
  python3 tools/offer_compare.py --check    validate data/offers.csv; exit 1 on errors
  python3 tools/offer_compare.py --write    also write offers/compare.md (the page the offer skill points to)
  python3 tools/offer_compare.py --json     the numbers as data (for the digest and the dashboard)

data/offers.csv holds one row per offer or scenario. A blank cell means "not known yet", never zero. Money is
annual and in the row's currency; fx_usd converts a non-USD row to US dollars (leave it blank until you've
checked a rate, and the row shows without a dollar figure).

Value, per row:
  annualized   = base + bonus target + equity value / vest years + sign-on / 4
  first year   = base + bonus target + sign-on
  four years   = 4 x (base + bonus target) + equity value + sign-on
  equity value = equity_total x a discount by type, from settings/config.json "offers.equity_discount"
                 (public RSUs 1.0; private-company stock and options much less, because it may never be cash)
Floors and targets come from settings/config.json "offers" (base_floor, base_target, total_comp_floor,
total_comp_target; total_comp_target is a total-pay target only: a target base goes in base_target);
bonus_target may be a dollar amount or a percent of base ("15%");
a 0 means "not set" and that line is left out.
"""
from __future__ import annotations

import csv, datetime as dt, json, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ROOT, load_config  # noqa: E402

CSV = ROOT / "data" / "offers.csv"
PAGE = ROOT / "offers" / "compare.md"

COLUMNS = ["company", "role", "status", "as_of", "source", "currency", "fx_usd", "base", "band_min", "band_max",
           "bonus_target", "equity_total", "equity_type", "equity_vest_years", "signing", "signing_clawback",
           "start_date", "decision_deadline", "title_level", "manager", "office", "notes"]
STATUSES = ["estimate", "scenario", "verbal", "written", "countered", "final", "accepted", "declined"]
FIRM = {"written", "countered", "final", "accepted"}
OPEN = {"verbal", "written", "countered", "final"}
DEFAULT_DISCOUNT = {"public_rsu": 1.0, "late_private": 0.6, "mid_private": 0.4, "early_private": 0.2,
                    "options": 0.2, "none": 0.0}
MONEY = ["fx_usd", "base", "band_min", "band_max", "bonus_target", "equity_total", "signing", "equity_vest_years"]
DATES = ["as_of", "start_date", "decision_deadline"]

# The nine things to have in writing before countering or deciding (references/offer-playbook.md in the offer skill).
NINE = [
    ("base", lambda r: r["base"] is not None),
    ("pay band (min and max)", lambda r: r["band_min"] is not None and r["band_max"] is not None),
    ("bonus target", lambda r: r["bonus_target"] is not None),
    ("equity", lambda r: bool(r["equity_type"])),
    ("sign-on and its clawback", lambda r: r["signing"] is not None and bool(r["signing_clawback"])),
    ("start date", lambda r: bool(r["start_date"])),
    ("title, level and manager", lambda r: bool(r["title_level"]) and bool(r["manager"])),
    ("work location and office days", lambda r: bool(r["office"])),
    ("decision deadline", lambda r: bool(r["decision_deadline"])),
]


def settings():
    o = load_config().get("offers", {})
    disc = dict(DEFAULT_DISCOUNT)
    disc.update({k: float(v) for k, v in (o.get("equity_discount") or {}).items()})
    return {"base_floor": float(o.get("base_floor") or 0), "base_target": float(o.get("base_target") or 0),
            "floor": float(o.get("total_comp_floor") or 0), "target": float(o.get("total_comp_target") or 0),
            "discount": disc}


def setting_warnings(st):
    """Targets below their floors usually mean a base was saved as a total-pay target."""
    out = []
    if st["target"] and st["floor"] and st["target"] < st["floor"]:
        out.append(f"offers.total_comp_target ({money(st['target'])}) is below total_comp_floor ({money(st['floor'])}): "
                   "if it is a target base, move it to offers.base_target")
    if st["base_target"] and st["base_floor"] and st["base_target"] < st["base_floor"]:
        out.append(f"offers.base_target ({money(st['base_target'])}) is below base_floor ({money(st['base_floor'])})")
    return out


def num(v):
    v = (v or "").strip().replace(",", "").replace("$", "")
    if not v:
        return None
    return float(v)


def date(v):
    v = (v or "").strip()
    return dt.date.fromisoformat(v) if v else None


def load(path: Path = CSV, discount=None):
    discount = discount or DEFAULT_DISCOUNT
    errors, rows = [], []
    if not path.exists():
        return rows, ["missing data/offers.csv (setup's upgrade step adds it)"]
    with path.open(newline="", encoding="utf-8-sig") as f:
        rd = csv.DictReader(f)
        missing = [c for c in COLUMNS if c not in (rd.fieldnames or [])]
        if missing:
            return rows, [f"offers.csv is missing columns: {', '.join(missing)}"]
        for n, raw in enumerate(rd, start=2):
            if not any((v or "").strip() for v in raw.values()):
                continue
            r = {k: (raw.get(k) or "").strip() for k in COLUMNS}
            tag = f"row {n} ({r['company'] or '?'})"
            for k in MONEY:
                try:
                    if k == "bonus_target" and r[k].endswith("%"):
                        pct = float(r[k].rstrip("%").strip())
                        r["bonus_pct"] = pct
                        r[k] = r["base"] * pct / 100 if r["base"] is not None else None
                        continue
                    r[k] = num(r[k])
                except ValueError:
                    errors.append(f"{tag}: {k} is not a number: {raw.get(k)!r}")
                    r[k] = None
            for k in DATES:
                try:
                    r[k] = date(r[k])
                except ValueError:
                    errors.append(f"{tag}: {k} is not YYYY-MM-DD: {raw.get(k)!r}")
                    r[k] = None
            if not r["company"]:
                errors.append(f"{tag}: company is blank")
            if r["status"] not in STATUSES:
                errors.append(f"{tag}: status {r['status']!r} is not one of {', '.join(STATUSES)}")
            if r["equity_type"] and r["equity_type"] not in discount:
                errors.append(f"{tag}: equity_type {r['equity_type']!r} is not one of {', '.join(discount)}")
            r["currency"] = (r["currency"] or "USD").upper()
            if not r["source"]:
                errors.append(f"{tag}: source is blank (say where each figure came from: the letter, an email, a call)")
            if r["base"] is not None and r["band_max"] is not None and r["base"] > r["band_max"]:
                errors.append(f"{tag}: base is above band_max")
            rows.append(r)
    return rows, errors


def usd(r, k):
    v = r[k]
    if v is None:
        return None
    if r["currency"] == "USD":
        return v
    return v * r["fx_usd"] if r["fx_usd"] else None


def value(r, discount):
    """(annualized, first_year_cash, four_year, unknowns) in USD; None where it can't be computed."""
    if r["currency"] != "USD" and not r["fx_usd"]:
        return None, None, None, ["exchange rate"]
    base, bonus, eq, sign = usd(r, "base"), usd(r, "bonus_target"), usd(r, "equity_total"), usd(r, "signing")
    unknown = [k for k, v in (("base", base), ("bonus", bonus), ("sign-on", sign)) if v is None]
    if not r["equity_type"]:
        unknown.append("equity")
    if base is None:
        return None, None, None, unknown
    eqv = (eq or 0.0) * discount.get(r["equity_type"], 0.0)
    if r["equity_type"] and r["equity_type"] != "none" and eq is None:
        unknown.append("equity amount")
    years = r["equity_vest_years"] or 4.0
    b, s = bonus or 0.0, sign or 0.0
    return base + b + eqv / years + s / 4, base + b + s, 4 * (base + b) + eqv + s, unknown


def money(v):
    return "-" if v is None else f"${v:,.0f}"


def tier(v, st):
    """The floor is checked first: an offer under the floor is under it whatever the target says."""
    if v is None or not (st["floor"] or st["target"]):
        return "-"
    if st["floor"] and v < st["floor"]:
        return "below your floor"
    if st["target"] and v >= st["target"]:
        return "at or above your target"
    if st["target"]:
        return "above your floor, below your target" if st["floor"] else "below your target"
    return "above your floor"


def base_vs(b, st):
    """One line comparing the base with the base floor and the target base."""
    if b is None:
        return ""
    if st["base_floor"] and b < st["base_floor"]:
        return f"base is below your base floor ({money(st['base_floor'])})"
    if st["base_target"]:
        gap = b - st["base_target"]
        if gap >= 0:
            return f"base is {money(gap)} above your target base ({money(st['base_target'])})" if gap else \
                f"base meets your target base ({money(st['base_target'])})"
        return f"base is {money(-gap)} below your target base ({money(st['base_target'])})"
    return ""


def deadline_text(r, today):
    if not r["decision_deadline"]:
        return "none in writing"
    d = (r["decision_deadline"] - today).days
    day = f"{r['decision_deadline']:%a} {r['decision_deadline'].month}/{r['decision_deadline'].day}"
    return f"{day} ({d} days)" if d >= 0 else f"{r['decision_deadline'].month}/{r['decision_deadline'].day} (passed)"


def summary(rows, st, today):
    out = []
    for r in rows:
        ann, fy, four, unk = value(r, st["discount"])
        missing = [name for name, ok in NINE if not ok(r)]
        out.append({"company": r["company"], "role": r["role"], "status": r["status"],
                    "as_of": r["as_of"].isoformat() if r["as_of"] else "", "base": usd(r, "base"),
                    "annualized": ann, "first_year": fy, "four_year": four, "unknowns": list(dict.fromkeys(unk)),
                    "tier": tier(ann, st), "base_vs_target": base_vs(usd(r, "base"), st), "missing_in_writing": missing,
                    "deadline": r["decision_deadline"].isoformat() if r["decision_deadline"] else "",
                    "days_left": (r["decision_deadline"] - today).days if r["decision_deadline"] else None,
                    "open": r["status"] in OPEN})
    return out


def table(rows, st, today):
    out = ["| Offer | Status (as of) | Base | Band position | Bonus | Equity | Sign-on | Annualized | vs. your numbers | First-year cash | 4 years | Deadline |",
           "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        ann, fy, four, unk = value(r, st["discount"])
        band = "-"
        if r["base"] is not None and r["band_max"]:
            band = f"{r['base'] / r['band_max']:.0%} of max"
        eq = r["equity_type"] or "?"
        if r["equity_total"] is not None:
            eq += f" {money(usd(r, 'equity_total'))}"
        label = f"{r['company']}, {r['role']}" if r["role"] else r["company"]
        as_of = f"{r['as_of'].month}/{r['as_of'].day}" if r["as_of"] else "?"
        ann_s = money(ann) + (" + unknowns" if ann is not None and unk else "")
        out.append(f"| {label} | {r['status']} ({as_of}) | {money(usd(r, 'base'))} | {band} | {money(usd(r, 'bonus_target'))} "
                   f"| {eq} | {money(usd(r, 'signing'))} | {ann_s} | {tier(ann, st)} | {money(fy)} | {money(four)} | {deadline_text(r, today)} |")
    return "\n".join(out)


def notes(rows, st):
    out = []
    for r in rows:
        _, _, _, unk = value(r, st["discount"])
        missing = [name for name, ok in NINE if not ok(r)]
        bits = []
        if r["status"] in ("estimate", "scenario"):
            bits.append("public data, not an offer" if r["status"] == "estimate" else "a counter being weighed, not an offer")
        elif r["status"] in FIRM:
            bits.append(f"missing in writing ({len(missing)} of 9): " + ", ".join(missing) if missing else "all 9 items in writing")
        else:
            bits.append("nothing in writing yet: a counter or a decision waits for the written offer")
            if missing:
                bits.append("still unknown: " + ", ".join(missing))
        if unk:
            bits.append("not in the value yet: " + ", ".join(dict.fromkeys(unk)))
        line = base_vs(usd(r, "base"), st)
        if line:
            bits.append(line)
        if r.get("bonus_pct") is not None:
            bits.append(f"bonus target {r['bonus_pct']:g}% of base")
        if r["currency"] != "USD":
            bits.append(f"paid in {r['currency']}" + (f" at {r['fx_usd']} USD" if r["fx_usd"] else "; add fx_usd to compare"))
        tail = f" {r['notes'].rstrip('.')}." if r["notes"] else ""
        out.append(f"- **{r['company']} ({r['status']})**: " + "; ".join(bits) + "." + tail + f" Source: {r['source'].rstrip('.')}.")
    return "\n".join(out)


def page(rows, st, today):
    head = (f"# Offer comparison\n\nWritten by `tools/offer_compare.py` on {today.isoformat()}. Edit `data/offers.csv`, "
            "not this page, then run it again.\n\nAnnualized = base + bonus target + equity after its discount / vesting "
            "years + sign-on / 4. `estimate` rows are public data and `scenario` rows are counters being weighed; "
            "neither is an offer. Numbers are one part of the decision: the manager, the work, the team and the "
            "trajectory go in `offers/decision.md` when you ask for a decision memo.\n")
    if not rows:
        return head + "\nNo offers in data/offers.csv yet.\n"
    return head + "\n" + table(rows, st, today) + "\n\n" + notes(rows, st) + "\n"


def main(argv):
    today = dt.date.today()
    st = settings()
    rows, errors = load(CSV, st["discount"])
    say = sys.stderr if "--json" in argv else sys.stdout   # keep --json output parseable
    for e in errors:
        print("ERROR", e, file=say)
    for w in setting_warnings(st):
        print("WARN", w, file=say)
    if "--check" in argv:
        if not errors:
            print(f"offers.csv OK: {len(rows)} row(s)")
        return 1 if errors else 0
    if "--json" in argv:
        print(json.dumps(summary(rows, st, today), indent=1))
        return 1 if errors else 0
    text = page(rows, st, today)
    print(text)
    if "--write" in argv:
        if errors:
            print("not written: fix the errors above first")
            return 1
        PAGE.parent.mkdir(parents=True, exist_ok=True)
        PAGE.write_text(text, encoding="utf-8")
        print(f"wrote {PAGE.relative_to(ROOT)}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
