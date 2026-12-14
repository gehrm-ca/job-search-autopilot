#!/usr/bin/env python3
"""The access engine (1.7.0): who can get you into each target company, and the asks that come first each day.

  python3 tools/paths.py build [--json]                       merge every people source into data/network.csv
  python3 tools/paths.py best "<Company>" [--role R] [--json] the best way in, with why, and two alternates
  python3 tools/paths.py coverage [--tier 1] [--json]         target companies with a path (any tie / a warm tie)
  python3 tools/paths.py gaps [--tier 1]                      target companies with no path, and the cheapest warm route
  python3 tools/paths.py people [--tier 1] [--json]           people at those companies known only from LinkedIn: the tie pass
  python3 tools/paths.py asks [--json]                        today's asks: roles with a path and no ask yet
  python3 tools/paths.py revive [--json]                      ties not contacted in a year, for a no-ask reconnect
  python3 tools/paths.py tie "<Name>" <tie>                   correct a tie: close colleague emailed acquaintance alumni connected stranger
  python3 tools/paths.py where "<Name>" "<Company>"           record where someone works now (names-only exports)
  python3 tools/paths.py asked "<Name>" --company C --kind refer|intro|catchup|reconnect [--role-id ID]
  python3 tools/paths.py ask <ask id> [--status S] [--nudged] [--thanked] [--note "..."]
                                                              S: sent replied intro referred declined no-reply
  python3 tools/paths.py nudges [--json]                      sent asks quiet for access.nudge_days business days, not nudged
  python3 tools/paths.py conversations [--days 7] [--json]    conversations started: asks answered and employer replies

Sources, each optional:
  - LinkedIn's Connections.csv: the full export kept in data/private/ (companies as of its date) and any newer
    names-only export (from Dec 20, 2026 LinkedIn leaves companies and titles out).
  - data/email-contacts.csv: people the user wrote to, built from Gmail by the outreach skill
    (name, domain, company, first, last, sent, received, context). Never an address or message text: a cell with
    an "@" is dropped.
  - data/contacts.csv: people the user named, with how they know them (these win).
  - The schools in resume/career-corpus.md (alumni) and its employers (connected while you worked there).
  - data/network-overrides.csv: ties and companies the user corrected with `tie` and `where`.
Everything stays in the folder. network.csv holds no email addresses, "send feedback" never reads it, and a quiet
search leaves out everyone at the current employer.
"""
from __future__ import annotations

import csv, datetime as dt, json, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ROOT, load_config, read_csv, norm, responded, today  # noqa: E402

NETWORK = ROOT / "data" / "network.csv"
NETMETA = ROOT / "data" / "network.json"
EMAILS = ROOT / "data" / "email-contacts.csv"
CONTACTS = ROOT / "data" / "contacts.csv"
OVERRIDES = ROOT / "data" / "network-overrides.csv"
ASKS = ROOT / "data" / "asks.csv"
PRIVATE = ROOT / "data" / "private"
TRACKER = ROOT / "data" / "tracker.csv"

TIES = {"close": 5, "colleague": 4, "emailed": 3, "acquaintance": 2.5, "alumni": 2, "connected": 1, "stranger": 0}
WARM = 2.5                                         # acquaintance or closer counts as a warm path
KIND_ORDER = ["refer", "intro", "catchup", "reconnect", "recruiter"]   # a day's asks: warm first
NET_FIELDS = ["name", "company", "title", "as_of", "tie", "how", "sources", "profile_url", "connected_on",
              "last_contact", "target"]
ASK_FIELDS = ["id", "date", "name", "company", "role_id", "kind", "status", "status_date", "nudged", "thanked", "note"]
ASK_STATUSES = ("drafted", "sent", "replied", "intro", "referred", "declined", "no-reply")
ANSWERED = {"replied", "intro", "referred", "declined"}
PERSONAL = {"gmail", "googlemail", "yahoo", "outlook", "hotmail", "live", "icloud", "me", "mac", "aol", "proton",
            "protonmail", "fastmail", "msn", "comcast", "att", "verizon", "hey", "zoho", "gmx", "yandex", "mail"}
COLLEAGUE_RE = re.compile(r"\b(?:colleague|co-?worker|worked (?:together|with)|teammate|same team|my (?:manager|boss|"
                          r"report|lead)|managed|reported to|former (?:manager|boss|colleague))\b", re.I)
ALUMNI_RE = re.compile(r"\b(?:alumn\w*|classmate|same school|went to school|studied together)\b", re.I)
RECRUITER_RE = re.compile(r"\b(?:recruit\w*|talent|sourcer|people partner)\b", re.I)
STOP = {"group", "technologies", "labs", "ai", "and", "global", "international", "usa", "us", "inc", "llc", "ltd",
        "corp", "corporation", "co", "company", "the"}
MONTHS = {m: i + 1 for i, m in enumerate(["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"])}


def key(s: str) -> str:
    return " ".join(w for w in norm(s or "").split() if w not in STOP)


def nkey(name: str) -> str:
    return re.sub(r"[^a-z]", "", (name or "").lower())


def access_cfg(cfg=None) -> dict:
    a = dict({"asks_per_day": 3, "cold_per_day": 2, "revive_per_week": 2, "nudge_days": 5,
              "sources": ["linkedin", "email", "corpus", "schools", "named"]}, **((cfg or load_config()).get("access") or {}))
    return a


def iso(d) -> str:
    """'12 Mar 2018', '2018-03-12' or '' -> ISO date or ''."""
    s = (d or "").strip()
    if re.match(r"^\d{4}-\d{2}-\d{2}", s):
        return s[:10]
    m = re.match(r"^(\d{1,2}) ([A-Za-z]{3})\w* (\d{4})$", s)
    if m and m.group(2).lower() in MONTHS:
        return dt.date(int(m.group(3)), MONTHS[m.group(2).lower()], int(m.group(1))).isoformat()
    return ""


def _ord(d: str) -> int:
    try:
        return dt.date.fromisoformat((d or "")[:10]).toordinal()
    except ValueError:
        return 0


def within(d, on: str, n: int) -> bool:
    """True when date d is 0 to n-1 days before `on`."""
    a = days_ago(d or "", on)
    return a is not None and 0 <= a < n


def month(d: str) -> str:
    """'2026-03-12' -> 'March 2026'."""
    try:
        return dt.date.fromisoformat(d[:10]).strftime("%B %Y")
    except (ValueError, TypeError):
        return d or ""


def days_ago(d: str, on: str) -> int | None:
    try:
        return (dt.date.fromisoformat(on) - dt.date.fromisoformat(d[:10])).days
    except (ValueError, TypeError):
        return None


# ---------------------------------------------------------------- inputs
def targets(cfg=None) -> list:
    """(key, display name, tier) for target companies, then companies already in the tracker (tier 9)."""
    out, seen = [], set()
    _, comps = read_csv(ROOT / "profile" / "target-companies.csv")
    for c in comps:
        k = key(c.get("company", ""))
        if k and k not in seen:
            seen.add(k)
            out.append((k, c["company"].strip(), int(c.get("tier") or 9) if str(c.get("tier") or "").isdigit() else 9))
    _, rows = read_csv(TRACKER)
    for r in rows:
        k = key(r.get("company", ""))
        if k and k not in seen:
            seen.add(k)
            out.append((k, r["company"].strip(), 9))
    return out


def aliases(name: str) -> list:
    """Keys a target name answers to: 'ICF / Ad Hoc' -> icf, ad hoc; 'Redfin (Rocket Companies)' -> redfin."""
    main = re.split(r"\(", name or "")[0]
    return [k for k in {key(x) for x in re.split(r"\s*/\s*|\s+\|\s+", main)} | {key(name)} if k]


def match_target(company: str, tlist: list) -> str:
    k = key(company)
    if not k:
        return ""
    padded = f" {k} "
    for tk, name, _ in tlist:
        for a in aliases(name) or [tk]:
            if k == a or f" {a} " in padded or a.replace(" ", "") == k.replace(" ", ""):
                return name
    return ""


def domain_company(domain: str, tlist: list, employers: list) -> str:
    stem = (domain or "").lower().split("@")[-1].split(".")
    if not stem or stem[0] in PERSONAL or len(stem) < 2:
        return ""
    # the registrable part: mail.lumenpay.com -> lumenpay; lumen-pay.co.uk -> lumenpay
    core = stem[-3] if len(stem) >= 3 and stem[-2] in ("co", "com", "org", "net", "ac") else stem[-2]
    core = re.sub(r"[^a-z0-9]", "", core)
    for name in [n for _, n, _ in tlist] + employers:
        if core and any(core == re.sub(r"[^a-z0-9]", "", a.replace(" ", "")) for a in aliases(name)):
            return name
    return ""


def corpus_facts() -> tuple:
    """(employers [(name, start, end)], schools [name]) from resume/career-corpus.md."""
    p = ROOT / "resume" / "career-corpus.md"
    text = p.read_text(encoding="utf-8") if p.exists() else ""
    emps = []
    for m in re.finditer(r"^###\s+([^|\n]+?)\s*\|[^|\n]*\|\s*([A-Za-z]{3})\w*\s+(\d{4})\s*-\s*(?:([A-Za-z]{3})\w*\s+(\d{4})|Present|Now|Current)",
                         text, re.M | re.I):
        name = m.group(1).strip()
        if name.lower() in ("company", "education"):
            continue
        start = f"{m.group(3)}-{MONTHS.get(m.group(2).lower()[:3], 1):02d}-01"
        end = f"{m.group(5)}-{MONTHS.get((m.group(4) or 'dec').lower()[:3], 12):02d}-28" if m.group(5) else "9999-12-31"
        emps.append((name, start, end))
    schools = []
    sec = re.search(r"^#{2,3}\s*Education\s*$(.*?)(?=^#{2,3}\s|\Z)", text, re.M | re.S | re.I)
    edu = sec.group(1) if sec else "\n".join(l for l in text.splitlines() if "**Education:**" in l)
    for line in edu.splitlines():
        line = re.sub(r"^\s*[-*]\s*(\*\*Education:\*\*)?", "", line).strip()
        name = re.split(r"\s*[|,(]", line)[0].strip()
        if len(name) > 3 and re.search(r"(?i)universit|college|school|institut|academy", name):
            schools.append(name)
    return emps, schools


def linkedin_files() -> tuple:
    """(full export path or None, names-only export newer than it or None)."""
    files = sorted(PRIVATE.glob("Connections-*.csv")) if PRIVATE.exists() else []
    inbox = ROOT / "inbox" / "Connections.csv"
    if inbox.exists():
        files.append(inbox)
    full, names = None, None
    for f in files:
        rows = read_linkedin(f)
        if sum(1 for r in rows if (r.get("Company") or "").strip()) >= max(1, len(rows) // 5):
            full = f
        else:
            names = f
    if full and names and names.stat().st_mtime < full.stat().st_mtime:
        names = None
    return full, names


def read_linkedin(path: Path) -> list:
    lines = path.read_text(encoding="utf-8-sig", errors="ignore").splitlines()
    start = next((i for i, l in enumerate(lines) if l.startswith("First Name")), None)
    return list(csv.DictReader(lines[start:])) if start is not None else []


def clean(cell: str) -> str:
    """No email address ever enters the map."""
    return "" if "@" in (cell or "") else (cell or "").strip()


# ---------------------------------------------------------------- build
def build(cfg=None) -> dict:
    cfg = cfg or load_config()
    acc = access_cfg(cfg)
    src = set(acc.get("sources") or [])
    tlist = targets(cfg)
    employers, schools = corpus_facts()
    emp_names = [e[0] for e in employers]
    quiet = key(((cfg.get("situation") or {}).get("quiet_search") or {}).get("current_employer", ""))
    on = today()
    people: dict = {}
    counts = {"linkedin": 0, "linkedin_names_only": 0, "email": 0, "named": 0, "overrides": 0, "dropped_addresses": 0}

    def get(name, url=""):
        nk = nkey(name)
        if not nk:
            return None
        k = url.rstrip("/").lower() if url else ""
        for pk, p in people.items():
            if (k and p["profile_url"].rstrip("/").lower() == k) or nkey(p["name"]) == nk:
                if k and not p["profile_url"]:
                    p["profile_url"] = url
                return p
        p = {f: "" for f in NET_FIELDS}
        p.update(name=name.strip(), profile_url=url, tie="", sources=set(), how=[])
        people[k or nk] = p
        return p

    def raise_tie(p, t):
        if TIES.get(t, -1) > TIES.get(p["tie"], -1):
            p["tie"] = t

    if "linkedin" in src:
        full, names = linkedin_files()
        meta_p = ROOT / "data" / "linkedin-export.json"
        meta = json.loads(meta_p.read_text()) if meta_p.exists() else {}
        for path, is_full in ((full, True), (names, False)):
            if not path:
                continue
            m = re.search(r"(\d{4}-\d{2}-\d{2})", path.name)
            as_of = m.group(1) if m else (meta.get("file_date") if meta.get("full") == is_full else "") or \
                dt.date.fromtimestamp(path.stat().st_mtime).isoformat()
            counts["linkedin_file" if is_full else "names_only_file"] = as_of
            for r in read_linkedin(path):
                name = f"{r.get('First Name', '').strip()} {r.get('Last Name', '').strip()}".strip()
                p = get(name, (r.get("URL") or "").strip())
                if not p:
                    continue
                p["sources"].add("linkedin")
                raise_tie(p, "connected")
                p["connected_on"] = p["connected_on"] or iso(r.get("Connected On", ""))
                if is_full and (r.get("Company") or "").strip() and not p["company"]:
                    p["company"], p["title"], p["as_of"] = r["Company"].strip(), (r.get("Position") or "").strip(), as_of
                    p["how"].append(f"at {p['company']} as of your LinkedIn export of {as_of}")
                counts["linkedin" if is_full else "linkedin_names_only"] += 1
                for ename, start, end in employers:            # at a former employer and connected while you were there
                    c = p["connected_on"]
                    if c and start <= c <= end and key(p["company"]) and key(p["company"]) == key(ename):
                        raise_tie(p, "colleague")
                        p["how"].append(f"worked together at {ename} (connected {month(c)}, while you were both there)")
                        break

    if "email" in src and EMAILS.exists():
        _, rows = read_csv(EMAILS)
        for r in rows:
            for k in list(r):
                if "@" in (r.get(k) or "") and k != "domain":
                    r[k] = ""
                    counts["dropped_addresses"] += 1
            p = get(clean(r.get("name", "")))
            if not p:
                continue
            p["sources"].add("email")
            counts["email"] += 1
            sent, recv = int(r.get("sent") or 0), int(r.get("received") or 0)
            last = iso(r.get("last", ""))
            if last > (p["last_contact"] or ""):
                p["last_contact"] = last
            comp = clean(r.get("company", "")) or domain_company(r.get("domain", ""), tlist, emp_names)
            if comp and not p["company"]:
                p["company"], p["as_of"] = comp, last
                p["how"].append(f"works at {comp} (from their email address)")
            age = days_ago(last, on) if last else None
            context = " ".join(clean(r.get("context", "")).split()[:12])     # a short label, never message text
            if COLLEAGUE_RE.search(context):
                raise_tie(p, "colleague")
                p["how"].append(context)
            first = iso(r.get("first", ""))
            for ename, start, end in employers:            # wrote from a former employer's domain while the user was there
                if comp and key(comp) == key(ename) and first and start <= first <= end:
                    raise_tie(p, "colleague")
                    p["how"].append(f"worked together at {ename} (emailed from there while you were both there)")
            if sent >= 3 and recv >= 3 and age is not None and age <= 365:
                raise_tie(p, "close")
            elif sent and age is not None and age <= 730:
                raise_tie(p, "emailed")
            elif sent:
                raise_tie(p, "acquaintance")
            p["how"].append(f"you emailed {sent} time{'s' if sent != 1 else ''}" + (f", last in {month(last)}" if last else ""))

    if "named" in src and CONTACTS.exists():
        _, rows = read_csv(CONTACTS)
        for r in rows:
            p = get(clean(r.get("name", "")), (r.get("linkedin_url") or "").strip())
            if not p:
                continue
            p["sources"].add("named")
            counts["named"] += 1
            if clean(r.get("company", "")):
                p["company"], p["as_of"] = clean(r["company"]), (r.get("last_contact") or on)[:10]
                p["title"] = clean(r.get("title", "")) or p["title"]
            if (r.get("last_contact") or "")[:10] > (p["last_contact"] or ""):
                p["last_contact"] = r["last_contact"][:10]
            words = " ".join([r.get("relationship") or "", r.get("how_we_know") or "", r.get("notes") or ""])
            t = (r.get("tie") or "").strip().lower()
            if t in TIES:
                p["tie"] = t if t != "stranger" or not p["tie"] else p["tie"]
            if t != "close" and COLLEAGUE_RE.search(words):
                raise_tie(p, "colleague")
            if "schools" in src and (ALUMNI_RE.search(words) or any(s.lower() in words.lower() for s in schools)):
                raise_tie(p, "alumni")
            if clean(r.get("how_we_know", "")):
                p["how"].insert(0, f"you said: {clean(r['how_we_know'])}")
            note = f" {key(r.get('notes') or '')} "
            for tk, tname, _ in tlist:
                if tk and f" {tk} " in note and key(p["company"]) != tk:
                    p["how"].append(f"may know people at {tname} (your note)")

    if OVERRIDES.exists():
        _, rows = read_csv(OVERRIDES)
        for r in rows:
            p = get(clean(r.get("name", "")))
            if not p:
                continue
            counts["overrides"] += 1
            if (r.get("tie") or "").strip().lower() in TIES:
                p["tie"] = r["tie"].strip().lower()
            if clean(r.get("company", "")):
                p["company"], p["as_of"] = clean(r["company"]), (r.get("date") or on)[:10]
                p["how"].insert(0, f"you said they work at {p['company']} ({p['as_of']})")

    out = []
    for p in people.values():
        if quiet and key(p["company"]) and (key(p["company"]) == quiet or f" {quiet} " in f" {key(p['company'])} "):
            continue                                    # a quiet search never maps the current employer
        p["target"] = match_target(p["company"], tlist)
        p["sources"] = ";".join(sorted(p["sources"]))
        hows = []
        for h in sorted((h for h in p["how"] if h), key=how_rank):
            if not any(h.lower().replace("you said: ", "") in o.lower() for o in hows):
                hows.append(h)
        p["how"] = "; ".join(hows)
        p["tie"] = p["tie"] or "connected"
        out.append({f: p.get(f, "") for f in NET_FIELDS})
    out.sort(key=lambda r: (r["target"] == "", r["target"], -TIES.get(r["tie"], 0), r["name"]))
    NETWORK.parent.mkdir(parents=True, exist_ok=True)
    tmp = NETWORK.with_suffix(".tmp")
    with tmp.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=NET_FIELDS)
        w.writeheader()
        w.writerows(out)
    tmp.replace(NETWORK)
    summary = {"built": on, "people": len(out), "at_targets": sum(1 for r in out if r["target"]),
               "no_company": sum(1 for r in out if not r["company"]), "sources": counts}
    NETMETA.write_text(json.dumps(summary, indent=1))
    return summary


def how_rank(h: str) -> int:
    """The why-line leads with what the user said, then shared work, then email, then where they are now."""
    for i, start in enumerate(("you said", "worked together", "you emailed", "may know", "at ", "works at")):
        if h.startswith(start):
            return i
    return 9


def load_network() -> list:
    if not NETWORK.exists():
        build()
    _, rows = read_csv(NETWORK)
    return rows


# ---------------------------------------------------------------- paths
def why(r: dict) -> str:
    bits = [b for b in (r.get("how") or "").split("; ") if b]
    if r.get("connected_on") and not any("connected" in b for b in bits):
        bits.append(f"LinkedIn connection since {r['connected_on']}")
    return "; ".join(bits[:3]) or "in your network"


def best(company: str, role: str = "", network=None, tracker=None) -> dict:
    """The best way into one company: a person there by tie strength, else someone who can introduce, else a
    connection or alumnus there, else the recruiter, else the cheapest warm route."""
    network = network if network is not None else load_network()
    tl = [(key(company), company, 1)]
    at = [r for r in network if match_target(r.get("target") or r.get("company"), tl) and r.get("tie") != "stranger"]
    recruiters = [r for r in at if RECRUITER_RE.search(r.get("title") or "")]
    people = [r for r in at if r not in recruiters]
    people.sort(key=lambda r: (-TIES.get(r["tie"], 0), -_ord(r.get("last_contact") or r.get("connected_on")), r["name"]))
    warm = [r for r in people if TIES.get(r["tie"], 0) >= WARM]
    ck = key(company)
    introducers = [r for r in network if TIES.get(r.get("tie"), 0) >= TIES["emailed"] and r not in at and ck
                   and any(f" {ck} " in f" {key(h)} " for h in (r.get("how") or "").split("; ") if h.startswith("may know people at"))]
    introducers.sort(key=lambda r: (-TIES.get(r["tie"], 0), r["name"]))
    weak = [r for r in people if r not in warm]

    def item(r, kind):
        return {"kind": kind, "name": r["name"], "company": r.get("company", ""), "title": r.get("title", ""),
                "tie": r.get("tie", ""), "why": why(r), "as_of": r.get("as_of", ""), "profile_url": r.get("profile_url", "")}

    ranked = [item(r, "refer") for r in warm] + [item(r, "intro") for r in introducers] + \
             [item(r, "catchup") for r in weak] + [item(r, "recruiter") for r in recruiters]
    if not ranked and tracker is not False:
        _, rows = read_csv(TRACKER) if tracker is None else ([], tracker)
        for t in rows:
            if key(t.get("company", "")) == ck and (t.get("contact") or "").strip():
                ranked.append({"kind": "recruiter", "name": t["contact"].strip(), "company": company, "title": "",
                               "tie": "stranger", "why": "named on the posting or in the email thread", "as_of": "", "profile_url": ""})
                break
    _, schools = corpus_facts()
    suggest = []
    if not any(x["kind"] in ("refer", "intro") for x in ranked):
        suggest.append("ask a close tie in your field whether they know anyone there (an intro beats a cold note)")
        plain = re.split(r"\s*[/(]", company)[0].strip() or company
        for s in schools[:2]:
            suggest.append(f"alumni of {s} at {plain}: https://www.linkedin.com/search/results/people/?keywords="
                           + re.sub(r"\s+", "%20", f"{plain} {s}"))
    return {"company": company, "role": role, "best": ranked[0] if ranked else None, "alternates": ranked[1:3],
            "warm": bool(warm or introducers), "suggest": suggest}


def coverage(tier: int = 1, network=None) -> dict:
    network = network if network is not None else load_network()
    comps = [(n, t) for _, n, t in targets() if t == tier or (tier == 0 and t < 9)]
    rows = []
    for name, t in comps:
        b = best(name, network=network, tracker=False)
        kind = b["best"]["kind"] if b["best"] else "none"
        rows.append({"company": name, "tier": t, "path": kind, "warm": b["warm"],
                     "who": b["best"]["name"] if b["best"] else ""})
    n = len(rows)
    return {"tier": tier, "companies": n, "with_path": sum(1 for r in rows if r["path"] not in ("none", "recruiter")),
            "warm": sum(1 for r in rows if r["warm"]), "rows": rows}


# ---------------------------------------------------------------- asks
def load_asks() -> list:
    _, rows = read_csv(ASKS)
    return rows


def save_asks(rows: list):
    ASKS.parent.mkdir(parents=True, exist_ok=True)
    tmp = ASKS.with_suffix(".tmp")
    with tmp.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=ASK_FIELDS, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    tmp.replace(ASKS)


def todays_asks(cfg=None, network=None) -> list:
    """Roles not yet applied to, with a path, and no ask yet; best role score first; up to asks_per_day a day."""
    cfg = cfg or load_config()
    acc = access_cfg(cfg)
    network = network if network is not None else load_network()
    _, rows = read_csv(TRACKER)
    asks = load_asks()
    on = today()
    room = int(acc["asks_per_day"]) - sum(1 for a in asks if a.get("date") == on and a.get("kind") != "reconnect")
    if room <= 0:
        return []
    asked_roles = {a.get("role_id") for a in asks if a.get("role_id")}
    asked_people = {nkey(a.get("name")) for a in asks if within(a.get("date"), on, 30)}
    cands = []
    lead = [r for r in rows if r.get("status") in ("Found", "Shortlisted", "Package ready", "Ready to submit")
            and r.get("id") not in asked_roles and (r.get("referral_status") or "") not in ("asked", "referred")]
    lead.sort(key=lambda r: -float(r.get("score") or r.get("fit") or 0))
    for r in lead:
        b = best(r["company"], r.get("role", ""), network=network, tracker=False)
        p = b["best"]
        if not p or p["kind"] == "recruiter":
            continue
        cands.append({"role_id": r["id"], "company": r["company"], "role": r.get("role", ""), "name": p["name"],
                      "tie": p["tie"], "kind": p["kind"], "why": p["why"]})
    out = []
    for c in sorted(cands, key=lambda c: KIND_ORDER.index(c["kind"])):   # stable: best role first within a kind
        if nkey(c["name"]) not in asked_people:
            out.append(c)
            asked_people.add(nkey(c["name"]))
        if len(out) >= room:
            break
    return out


def revive(cfg=None, network=None) -> list:
    acc = access_cfg(cfg)
    network = network if network is not None else load_network()
    on = today()
    asks = load_asks()
    week = [a for a in asks if a.get("kind") == "reconnect" and within(a.get("date"), on, 7)]
    room = int(acc["revive_per_week"]) - len(week)
    recent = {nkey(a.get("name")) for a in asks if within(a.get("date"), on, 90)}
    current = {key(n) for n, _, end in corpus_facts()[0] if end.startswith("9999")}   # you see them every day
    cands = [r for r in network if r.get("tie") in ("close", "colleague", "emailed") and r.get("last_contact")
             and (days_ago(r["last_contact"], on) or 0) > 365 and nkey(r["name"]) not in recent
             and key(r.get("company")) not in current]
    cands.sort(key=lambda r: (r.get("target") == "", -TIES.get(r["tie"], 0), r["last_contact"]))
    return [{"name": r["name"], "company": r.get("company", ""), "tie": r["tie"], "last_contact": r["last_contact"],
             "at_target": bool(r.get("target"))} for r in cands[:max(0, room)]]


def business_days_since(d: str, on: str) -> int:
    try:
        a, b = dt.date.fromisoformat(d[:10]), dt.date.fromisoformat(on)
    except ValueError:
        return 0
    n = 0
    while a < b:
        a += dt.timedelta(days=1)
        n += a.weekday() < 5
    return n


def nudges(cfg=None) -> list:
    acc = access_cfg(cfg)
    on = today()
    return [a for a in load_asks() if a.get("status") == "sent" and not a.get("nudged")
            and business_days_since(a.get("status_date") or a.get("date", ""), on) >= int(acc["nudge_days"])]


def conversations(days: int = 7) -> dict:
    on = today()
    asks = load_asks()
    answered = [a for a in asks if a.get("status") in ANSWERED - {"declined"}
                and within(a.get("status_date"), on, days)]
    sent = [a for a in asks if a.get("status") != "drafted" and within(a.get("status_date") or a.get("date"), on, days)]
    _, rows = read_csv(TRACKER)
    replies = [r for r in rows if responded(r) and within(r.get("status_date"), on, days)]
    return {"days": days, "asks_answered": len(answered), "employer_replies": len(replies),
            "total": len(answered) + len(replies), "asks_sent": len(sent)}


def ask_counts(since: str = "") -> dict:
    """Counts only, for the outcome card: asks sent, answered and referred (never names or companies)."""
    asks = [a for a in load_asks() if a.get("status") != "drafted" and (a.get("date") or "") >= since]
    return {"sent": len(asks), "answered": sum(a.get("status") in ANSWERED for a in asks),
            "referred": sum(a.get("status") == "referred" for a in asks)}


# ---------------------------------------------------------------- CLI
def _opt(args, name, default=""):
    return args[args.index(name) + 1] if name in args and args.index(name) + 1 < len(args) else default


def _tracker(*args) -> str:
    """Keep the tracker's referral-first hold in step with an ask tied to a role (tools/tracker.py does the work)."""
    import subprocess
    r = subprocess.run([sys.executable, str(Path(__file__).with_name("tracker.py")), *args], cwd=ROOT,
                       capture_output=True, text=True)
    return (r.stdout or r.stderr).strip()


HOLD_KINDS = ("refer", "intro")                       # a catch-up or reconnect never holds an application
TRACKER_STATUS = {"sent": "asked", "referred": "referred", "declined": "declined", "no-reply": "no-reply"}


def _write_override(name, tie="", company=""):
    fields = ["name", "tie", "company", "date"]
    _, rows = read_csv(OVERRIDES)
    rows = [r for r in rows if not (nkey(r.get("name")) == nkey(name) and ((tie and r.get("tie")) or (company and r.get("company"))))]
    rows.append({"name": name, "tie": tie, "company": company, "date": today()})
    OVERRIDES.parent.mkdir(parents=True, exist_ok=True)
    with OVERRIDES.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def main(argv: list) -> int:
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    cmd, args, js = argv[0], argv[1:], "--json" in argv
    if cmd == "build":
        s = build()
        if js:
            print(json.dumps(s, indent=1))
        else:
            src = s["sources"]
            print(f"Network map: {s['people']} people, {s['at_targets']} at your target companies "
                  f"({src['linkedin']} from your full LinkedIn export, {src['linkedin_names_only']} names only, "
                  f"{src['email']} from email, {src['named']} you named) -> data/network.csv")
            if s["no_company"]:
                print(f"{s['no_company']} people have no company on file: say who works where at your top companies "
                      "(paths.py where), or let email fill it in.")
            if src.get("names_only_file") and not src.get("linkedin_file"):
                print("Your LinkedIn export has names only: from Dec 20, 2026 LinkedIn leaves companies and titles out "
                      "of the connections export, so the map can't tell where these people work. Email and the people "
                      "you name fill in the rest; for your tier-1 companies, say who works where (paths.py where).")
            elif src.get("names_only_file") and src.get("linkedin_file"):
                print(f"Companies come from your full export of {src['linkedin_file']}; people connected since then "
                      "have names only (LinkedIn's export no longer includes companies).")
            if src["dropped_addresses"]:
                print(f"Dropped {src['dropped_addresses']} email address(es) from data/email-contacts.csv: the map never keeps them.")
        return 0
    if cmd == "best":
        if not args or args[0].startswith("--"):
            print('usage: paths.py best "<Company>" [--role R] [--json]'); return 2
        b = best(args[0], _opt(args, "--role"))
        if js:
            print(json.dumps(b, indent=1)); return 0
        if not b["best"]:
            print(f"{b['company']}: no path yet.")
        else:
            x = b["best"]
            print(f"{b['company']}: {x['kind']} via {x['name']} ({x['tie']}): {x['why']}")
            for a in b["alternates"]:
                print(f"  also: {a['kind']} via {a['name']} ({a['tie']})")
        for s in b["suggest"]:
            print(f"  try: {s}")
        return 0
    if cmd in ("coverage", "gaps"):
        tier = int(_opt(args, "--tier", "1"))
        c = coverage(tier)
        if js:
            print(json.dumps(c, indent=1)); return 0
        if cmd == "coverage":
            n = c["companies"] or 1
            print(f"Tier {tier}: a path into {c['with_path']} of {c['companies']} companies ({round(100 * c['with_path'] / n)}%), "
                  f"a warm one into {c['warm']}.")
            for r in c["rows"]:
                print(f"  {r['company']}: {r['path']}{' via ' + r['who'] if r['who'] else ''}")
        else:
            gaps = [r for r in c["rows"] if r["path"] in ("none", "recruiter")]
            if not gaps:
                print(f"Every tier-{tier} company has a path.")
            for r in gaps:
                print(f"{r['company']}: no one you know there yet")
                for s in best(r["company"])["suggest"]:
                    print(f"  try: {s}")
        return 0
    if cmd == "people":
        tier = int(_opt(args, "--tier", "1"))
        names = {n for _, n, t in targets() if t == tier}
        weak = [r for r in load_network() if r.get("target") in names and r.get("tie") in ("connected", "alumni", "acquaintance")]
        if js:
            print(json.dumps([{k: r[k] for k in ("name", "target", "title", "tie")} for r in weak], indent=1)); return 0
        if not weak:
            print(f"No one at your tier-{tier} companies is waiting for a tie."); return 0
        print(f"Who do you know well? {len(weak)} people at your tier-{tier} companies, LinkedIn only so far:")
        for comp in sorted({r["target"] for r in weak}):
            print(f"  {comp}: " + "; ".join(f"{r['name']}" + (f" ({r['title']})" if r.get("title") else "")
                                         for r in weak if r["target"] == comp))
        print("Say who is close, a former colleague, or someone you have only met: "
              'paths.py tie "<Name>" close|colleague|acquaintance')
        return 0
    if cmd == "asks":
        a = todays_asks()
        if js:
            print(json.dumps(a, indent=1)); return 0
        for x in a:
            print(f"{x['company']} ({x['role']}): {x['kind']} via {x['name']} ({x['tie']}): {x['why']}")
        if not a:
            print("No asks today: no open role has a path, or today's asks are drafted.")
        return 0
    if cmd == "revive":
        r = revive()
        print(json.dumps(r, indent=1) if js else "\n".join(f"{x['name']} ({x['tie']}), last contact {x['last_contact']}"
                                                            for x in r) or "No one to reconnect with this week.")
        return 0
    if cmd in ("tie", "where"):
        if len(args) < 2:
            print(f'usage: paths.py {cmd} "<Name>" <{"tie" if cmd == "tie" else "Company"}>'); return 2
        if cmd == "tie" and args[1].lower() not in TIES:
            print(f"tie must be one of: {', '.join(TIES)}"); return 2
        _write_override(args[0], tie=args[1].lower() if cmd == "tie" else "", company=args[1] if cmd == "where" else "")
        build()
        print(f"{args[0]}: {'tie ' + args[1].lower() if cmd == 'tie' else 'works at ' + args[1]} (saved; map rebuilt)")
        return 0
    if cmd == "asked":
        if not args or args[0].startswith("--"):
            print('usage: paths.py asked "<Name>" --company C --kind refer|intro|catchup|reconnect [--role-id ID]'); return 2
        kind = _opt(args, "--kind", "refer")
        if kind not in ("refer", "intro", "catchup", "reconnect"):
            print("kind: refer, intro, catchup or reconnect"); return 2
        rows = load_asks()
        nid = f"K{len(rows) + 1:03d}"
        rows.append({"id": nid, "date": today(), "name": args[0], "company": _opt(args, "--company"),
                     "role_id": _opt(args, "--role-id"), "kind": kind, "status": "drafted", "status_date": today(),
                     "nudged": "", "thanked": "", "note": _opt(args, "--note")})
        save_asks(rows)
        print(f"{nid}: {kind} to {args[0]} drafted. When it's sent: paths.py ask {nid} --status sent")
        if rows[-1]["role_id"] and kind in HOLD_KINDS:
            print("  " + _tracker("hold", rows[-1]["role_id"], "--referrer", args[0]))
        return 0
    if cmd == "ask":
        rows = load_asks()
        row = next((r for r in rows if args and r.get("id") == args[0]), None)
        if not row:
            print("unknown ask id"); return 2
        st = _opt(args, "--status")
        if st:
            if st not in ASK_STATUSES:
                print(f"status: {', '.join(ASK_STATUSES)}"); return 2
            row["status"], row["status_date"] = st, today()
        if "--nudged" in args:
            row["nudged"] = today()
        if "--thanked" in args:
            row["thanked"] = today()
        if _opt(args, "--note"):
            row["note"] = _opt(args, "--note")
        save_asks(rows)
        if st in TRACKER_STATUS and row.get("role_id") and row.get("kind") in HOLD_KINDS:
            print("  " + _tracker("referral", row["role_id"], "--status", TRACKER_STATUS[st], "--referrer", row["name"]))
        follow = ""
        if st in ("replied", "intro", "referred") and not row.get("thanked"):
            follow = " Draft a thank-you, whatever happens next."
        print(f"{row['id']}: {row['kind']} to {row['name']}: {row['status']}.{follow}")
        return 0
    if cmd == "nudges":
        n = nudges()
        print(json.dumps(n, indent=1) if js else "\n".join(f"{a['id']} {a['name']} ({a['company']}): one nudge, then let it rest"
                                                            for a in n) or "No nudges due.")
        return 0
    if cmd == "conversations":
        c = conversations(int(_opt(args, "--days", "7")))
        print(json.dumps(c, indent=1) if js else
              f"{c['total']} conversation(s) started in {c['days']} days: {c['asks_answered']} ask(s) answered, "
              f"{c['employer_replies']} employer repl{'y' if c['employer_replies'] == 1 else 'ies'} ({c['asks_sent']} ask(s) sent)")
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
