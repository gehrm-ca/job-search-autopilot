"""Synthetic tracker histories for the Coach, each with one planted bottleneck (made-up companies only).

  build(name, today) -> {"rows": [...], "config": {...}, "offers": "<offers.csv text or ''>", "expect": "<stage or ''>"}

Used by tests/test_v150.py and evals/panel/repro.py. Dates count back from `today`.
"""
from __future__ import annotations

import datetime as dt

SCENARIOS = ["few-finds", "long-queue", "low-replies", "screens-stall", "interviews-stall", "offers-below-target", "too-little"]
OFFER_HEADER = ("company,role,status,as_of,source,currency,fx_usd,base,band_min,band_max,bonus_target,equity_total,"
                "equity_type,equity_vest_years,signing,signing_clawback,start_date,decision_deadline,title_level,manager,office,notes\n")


def _row(i, today, found_ago, status, applied=True, channel="Cold", interviews="", notes=""):
    found = today - dt.timedelta(days=found_ago)
    return {"id": f"J{i:04d}", "company": f"Example Co {i}", "role": "Product Manager", "date_found": found.isoformat(),
            "status": status, "status_date": today.isoformat(),
            "applied_date": (found + dt.timedelta(days=1)).isoformat() if applied else "",
            "channel": channel if applied else "", "interviews": interviews, "notes": notes, "fit": "80"}


def _spread(n, lo=50, hi=88):
    """n day-offsets between lo and hi days ago (all old enough for every stage's maturity window)."""
    return [lo + (i * (hi - lo)) // max(1, n - 1) for i in range(n)] if n > 1 else [lo]


def build(name: str, today: dt.date | None = None) -> dict:
    today = today or dt.date.today()
    rows, i = [], 0

    def add(n, status, applied=True, **kw):
        nonlocal i
        for ago in _spread(n):
            i += 1
            rows.append(_row(i, today, ago, status, applied, **kw))

    cfg = {"pace": {"weekly_target_applications": 8}}
    offers, expect = "", ""
    if name == "few-finds":                     # 12 good fits in 90 days against 8 a week
        add(9, "Rejected"); add(3, "Screening"); add(30, "Skipped", applied=False); expect = "finding"
    elif name == "long-queue":                  # plenty found, most never sent
        add(30, "Rejected"); add(6, "Screening"); add(74, "Package ready", applied=False); expect = "applying"
    elif name == "low-replies":                 # sent, but almost nobody answers
        add(99, "Ghosted"); add(1, "Screening"); add(10, "Skipped", applied=False); expect = "hearing_back"
    elif name == "screens-stall":               # replies come, first calls go nowhere
        add(80, "Ghosted"); add(18, "Rejected", notes="after the recruiter screen"); add(2, "Interviewing")
        add(10, "Skipped", applied=False); expect = "screens"
    elif name == "interviews-stall":            # interviews, no offers
        add(80, "Ghosted"); add(5, "Rejected", notes="after the recruiter screen")
        add(15, "Rejected", interviews="hiring manager interview; panel"); add(10, "Skipped", applied=False); expect = "interviews"
    elif name == "offers-below-target":         # offers come, below the target
        add(80, "Ghosted"); add(5, "Rejected", notes="after the recruiter screen")
        add(12, "Rejected", interviews="hiring manager interview"); add(2, "Offer", interviews="final round")
        add(10, "Skipped", applied=False)
        cfg["offers"] = {"total_comp_floor": 150000, "total_comp_target": 200000}
        offers = OFFER_HEADER + (f"Example Co 99,Product Manager,written,{today.isoformat()},offer letter,USD,,140000,,,"
                                 "14000,,none,,,,,,,,,\n")
        expect = "offer"
    elif name == "too-little":
        add(4, "Ghosted"); add(1, "Screening"); expect = ""
    else:
        raise KeyError(name)
    return {"rows": rows, "config": cfg, "offers": offers, "expect": expect}
