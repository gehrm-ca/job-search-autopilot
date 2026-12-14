#!/usr/bin/env python3
"""Build the made-up network fixtures for the access engine (1.7.0). Everyone here is invented.

  python3 tests/fixtures/network/build.py     rewrites the files next to this script

The test person (Jordan Lee) worked at Brightwater Lending, Northgate Bank and Cedarline Credit (current) and went to
Lakeshore State University. Files:
  Connections-full.csv        400 LinkedIn connections, the export taken before Dec 20, 2026: 200 with a company
  Connections-names-only.csv  the same 400 as the export after Dec 20, 2026: names, profile links and dates only
  email-contacts.csv          60 people Jordan emailed (no addresses; one planted address must be dropped)
  contacts.csv                6 people Jordan named, with how they know them
Planted paths (tests/test_v170.py checks them):
  Lumen Pay        Dana Whitfield, a colleague from Northgate Bank (named) beats Owen Castillo, an alumnus
                   connected only on LinkedIn
  Harbor Health    Rhea Kapoor: names only on LinkedIn, emailed at harborhealth.example (domain fills the company)
  Tidewater        two connections only (a catch-up, not a referral ask)
  Orbit Analytics  no one there; Miles Okafor (close) may know people there: an intro
  Fernway Payments Talia Brooks, a recruiter: the recruiter path
  Cedar Bank       no path at all
  Cedarline Credit 30 connections at the current employer: left out entirely in a quiet search
"""
from __future__ import annotations

import csv
import io
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIRST = ["Avery", "Blake", "Casey", "Devon", "Emery", "Finley", "Gray", "Harper", "Indy", "Jules", "Kai", "Logan",
         "Marlo", "Noel", "Oakley", "Parker", "Quinn", "Reese", "Sage", "Tatum"]
LAST = ["Ashdown", "Birchall", "Calloway", "Dunmore", "Eastwick", "Fairbank", "Glenholm", "Hartwell", "Ingleby",
        "Jessop", "Kirkland", "Larkspur", "Merriweather", "Northcott", "Oakhurst", "Pemberton", "Quayle", "Rookwood",
        "Stanmore", "Thornbury"]
FILLER = ["Copperline Systems", "Juniper Freight", "Bluebay Insurance", "Kestrel Software", "Silverleaf Retail",
          "Granite Mutual", "Willowmere Analytics", "Ridgeback Energy", "Lanternfish Media", "Saltmarsh Foods"]
TITLES = ["Product Manager", "Senior Engineer", "Designer", "Data Analyst", "Operations Lead", "Director of Product"]
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
HEAD = 'Notes:\n"When exporting your connection data, you may notice that some of the email addresses are missing."\n\n'

# (first, last, company, title, connected on) for the planted people
PLANTED = [
    ("Dana", "Whitfield", "Lumen Pay", "Director of Product", "14 Sep 2017"),
    ("Owen", "Castillo", "Lumen Pay Inc.", "Senior Engineer", "03 Mar 2023"),
    ("Pia", "Lindqvist", "Lumen Pay", "Designer", "11 Jan 2024"),
    ("Rhea", "Kapoor", "", "", "22 Jun 2022"),
    ("Theo", "Marsh", "Tidewater Logistics", "Data Analyst", "05 Feb 2019"),
    ("Una", "Bell", "Tidewater Logistics", "Product Manager", "17 Aug 2021"),
    ("Talia", "Brooks", "Fernway Payments", "Technical Recruiter", "30 Oct 2025"),
    ("Miles", "Okafor", "Juniper Freight", "Operations Lead", "09 May 2015"),
    ("Iris", "Navarro", "Copperline Systems", "Product Manager", "01 Jul 2018"),
]


def people():
    rng = random.Random(1707)
    names = [(f, l) for l in LAST for f in FIRST]          # 400 invented combinations
    rng.shuffle(names)
    out = [dict(first=f, last=l, company=c, title=t, on=on) for f, l, c, t, on in PLANTED]
    taken = {(p["first"], p["last"]) for p in out}
    names = [n for n in names if n not in taken]
    for i, (f, l) in enumerate(names[:400 - len(out)]):
        y = 2012 + (i * 7) % 15
        on = f"{1 + i % 28:02d} {MON[i % 12]} {y}"
        if i < 30:
            comp, title = "Cedarline Credit", TITLES[i % len(TITLES)]
        elif i < 192:
            comp, title = FILLER[i % len(FILLER)], TITLES[i % len(TITLES)]
        else:
            comp, title = "", ""                             # half the export has no company (hidden or blank)
        out.append(dict(first=f, last=l, company=comp, title=title, on=on))
    return out


def slug(p):
    return f"https://www.linkedin.com/in/{p['first'].lower()}-{p['last'].lower()}-example"


def write(name, header, rows):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(header)
    w.writerows(rows)
    (HERE / name).write_text((HEAD if name.startswith("Connections") else "") + buf.getvalue(), encoding="utf-8")


def main():
    ps = people()
    write("Connections-full.csv", ["First Name", "Last Name", "URL", "Email Address", "Company", "Position", "Connected On"],
          [[p["first"], p["last"], slug(p), "", p["company"], p["title"], p["on"]] for p in ps])
    write("Connections-names-only.csv", ["First Name", "Last Name", "URL", "Connected On"],
          [[p["first"], p["last"], slug(p), p["on"]] for p in ps])
    # 60 emailed people: the planted ones, 6 close two-way ties, and the rest spread over two years
    em = [
        ["Rhea Kapoor", "harborhealth.example", "", "2024-02-01", "2026-09-10", 4, 2, "asked about the member app launch"],
        ["Dana Whitfield", "lumenpay.example", "", "2017-01-10", "2026-06-02", 6, 2, "worked together at Northgate Bank"],
        ["Miles Okafor", "gmail.example", "", "2015-05-01", "2026-11-20", 9, 8, "old friend from Brightwater Lending"],
        ["Iris Navarro", "copperline.example", "", "2018-07-01", "2025-01-15", 5, 4, "worked together at Northgate Bank"],
        ["Sol Ferreira", "gmail.example", "", "2019-03-01", "2024-08-30", 3, 1, "met at a payments meetup, jo.sol@example.com"],
    ]
    rng = random.Random(60)
    for i, p in enumerate(ps[9:64]):
        sent, recv = rng.randint(1, 6), rng.randint(0, 5)
        last = f"{2025 + (i % 2)}-{1 + i % 12:02d}-{1 + i % 27:02d}"
        dom = "gmail.example" if i % 6 == 0 else (p["company"] or "unknownco").lower().replace(" ", "") + ".example"
        em.append([f"{p['first']} {p['last']}", dom, "", "2023-01-01", last, sent, recv, ""])
    write("email-contacts.csv", ["name", "domain", "company", "first", "last", "sent", "received", "context"], em)
    write("contacts.csv", ["id", "name", "company", "title", "linkedin_url", "email", "relationship", "tie", "how_we_know",
                           "last_contact", "status", "notes"], [
        ["C001", "Dana Whitfield", "Lumen Pay", "Director of Product", slug(ps[0]), "", "former colleague", "",
         "worked together at Northgate Bank, 2017 to 2020", "2026-06-02", "", ""],
        ["C002", "Owen Castillo", "Lumen Pay", "Senior Engineer", slug(ps[1]), "", "alumni", "",
         "Lakeshore State University alumni, never met", "", "", ""],
        ["C003", "Miles Okafor", "Juniper Freight", "Operations Lead", slug(ps[7]), "", "friend", "close",
         "friends since Brightwater Lending", "2026-11-20", "", "knows people at Orbit Analytics"],
        ["C004", "Iris Navarro", "Copperline Systems", "Product Manager", slug(ps[8]), "", "former colleague", "",
         "worked together at Northgate Bank", "2025-01-15", "", ""],
        ["C005", "Ezra Vale", "Pinecrest Insurance", "VP Product", "", "", "former manager", "close",
         "my manager at Northgate Bank", "2026-10-01", "", ""],
        ["C006", "Wren Sato", "", "", "", "", "met once", "stranger", "conference panel", "", "", ""],
    ])


if __name__ == "__main__":
    main()
