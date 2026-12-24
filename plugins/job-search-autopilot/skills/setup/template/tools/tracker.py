#!/usr/bin/env python3
"""The application tracker: data/tracker.csv (one row per role), plus the run log.

  python3 tools/tracker.py add --company X --role Y [--url U --source S --location L --work-model M
                               --salary $ --fit N --access A --score N --status S --channel C --notes T]
  python3 tools/tracker.py add-json data/matches/YYYY-MM-DD.json      bulk upsert of scored roles
  python3 tools/tracker.py update <id> [--status S] [--note T] [--force] [--<field> value ...]
  python3 tools/tracker.py seen --company X --role Y [--url U]          exit 0 + id if already tracked
  python3 tools/tracker.py list [--status S] [--group G] [--json]
  python3 tools/tracker.py stats [--json]                               funnel, this week, response rate
  python3 tools/tracker.py followups [--days 7] [--json]               what to send next, by stage: a nudge after applying,
                                                                        a check-in after an interview, closing quiet rows,
                                                                        an optional feedback ask after a rejection
  python3 tools/tracker.py company "<Company>" [--role R --url U] [--json]
                                                                        per-company limits: OK / LIMIT / SAME REQ / COOLDOWN
  python3 tools/tracker.py replies [--json]                             messages from employers waiting for your reply
  python3 tools/tracker.py apply-events data/events/YYYY-MM-DD.json [--dry-run]   Gmail status sync
  python3 tools/tracker.py hold <id> --referrer "Name" [--days N] [--sent]   referral first: hold the package (the clock starts when the ask is sent)
  python3 tools/tracker.py referral <id> --status asked|referred|declined|no-reply   asked = sent (starts the hold); the rest end it
  python3 tools/tracker.py holds [--json]                               held packages: still holding, or apply now
  python3 tools/tracker.py thanks [--json]                              referrers to thank now that the role has an outcome
  python3 tools/tracker.py skipped [--since YYYY-MM-DD] [--json]     what was skipped and why, and the skips worth a second look
  python3 tools/tracker.py close-quiet [--days N] [--dry-run]         mark quiet applications Ghosted (keeps their notes)
  python3 tools/tracker.py submit-intent <id> --dir applications/<dir>   autopilot: about to press Submit
  python3 tools/tracker.py submit-outcome <id> --result submitted|failed|unknown [--confirmation "..."]
  python3 tools/tracker.py submits [--open] [--json]                  the submit log; --open = intents with no outcome
  python3 tools/tracker.py log-run --mode copilot|autopilot --profile light|standard|deep --found N --shortlisted N
                                  --packages N --applied N --notes-drafted N [--career-pages yes|no] [--notes "..."]
  python3 tools/tracker.py export-xlsx [out.xlsx]                       needs openpyxl (optional)

Statuses move forward only (a closed outcome always wins); pass --force to move one back by hand.
Every write backs up the tracker once a day to data/backups/. Idempotent: re-running changes nothing.
"""
import argparse, datetime as dt, json, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import is_application, responded as is_responded, ROOT, TRACKER, RUNLOG, read_csv, write_csv, backup, today, now_iso, similar, load_config  # noqa: E402

FIELDS = ["id", "company", "role", "location", "work_model", "salary", "source", "url", "date_found",
          "fit", "access", "score", "status", "status_date", "applied_date", "channel", "contact",
          "next_step", "next_step_due", "last_activity", "interviews", "package",
          "legit", "employer_url", "applied_via", "referrer", "referral_status", "referral_date", "hold_until",
          "referrer_thanked", "reply_due", "reply_by", "outcome", "notes", "updated"]
REFERRAL_STATUSES = ("drafted", "asked", "referred", "declined", "no-reply")

# status -> (rank, group). Groups drive the dashboard's pipeline columns.
STATUSES = {
    "Found": (0, "Lead"), "Shortlisted": (1, "Lead"), "Package ready": (2, "Lead"),
    "Ready to submit": (3, "Lead"),
    "Applied": (4, "Applied"), "Screening": (5, "Screening"), "Interviewing": (6, "Interviewing"),
    "Final round": (7, "Interviewing"), "Offer": (8, "Offer"), "Accepted": (9, "Offer"),
    "Skipped": (99, "Closed"), "Rejected": (99, "Closed"), "Withdrawn": (99, "Closed"),
    "Ghosted": (99, "Closed"), "Closed": (99, "Closed"), "Declined": (99, "Closed"),
}
ALIASES = {"recruiter screen": "Screening", "hiring manager screen": "Screening", "phone screen": "Screening",
           "interview": "Interviewing", "onsite": "Final round", "final": "Final round",
           "offer received": "Offer", "offer accepted": "Accepted", "rejected by company": "Rejected",
           "position closed": "Closed", "filled": "Closed", "withdrew": "Withdrawn", "skip": "Skipped",
           "package": "Package ready", "ready": "Ready to submit", "queued": "Ready to submit"}
CLOSED = {s for s, (_, g) in STATUSES.items() if g == "Closed"}
RESPONDED = {"Screening", "Interviewing", "Final round", "Offer", "Accepted"}


def canon_status(s: str) -> str:
    if not s:
        return ""
    for k in STATUSES:
        if k.lower() == s.strip().lower():
            return k
    a = ALIASES.get(s.strip().lower())
    if a:
        return a
    raise SystemExit(f"unknown status {s!r}; use one of: {', '.join(STATUSES)}")


def load():
    fields, rows = read_csv(TRACKER)
    return rows


def save(rows, tag=""):
    backup(TRACKER, tag)
    write_csv(TRACKER, FIELDS, rows)


def next_id(rows) -> str:
    n = max([int(r["id"][1:]) for r in rows if r.get("id", "").startswith("J") and r["id"][1:].isdigit()] or [0])
    return f"J{n + 1:04d}"


def find(rows, company="", role="", url="", rid=""):
    if rid:
        return next((r for r in rows if r["id"] == rid), None)
    url = (url or "").strip().rstrip("/")
    if url:
        hit = next((r for r in rows if r.get("url", "").strip().rstrip("/") == url), None)
        if hit:
            return hit
    best, best_s = None, 0.0
    for r in rows:
        if similar(r.get("company", ""), company) < 0.8:
            continue
        s = similar(r.get("role", ""), role)
        if s > best_s:
            best, best_s = r, s
    return best if best_s >= 0.85 else None


def advance(row, status, force=False) -> bool:
    """Move row to status if it is forward (or force). Returns True when changed."""
    status = canon_status(status)
    cur = row.get("status") or "Found"
    if cur == status:
        return False
    if not force:
        if cur in CLOSED and cur != "Skipped":
            return False
        if cur == "Skipped" and status not in CLOSED:
            add_note(row, f"override: was Skipped, moved to {status} at the owner's request")   # recorded, not silent
        elif status not in CLOSED and STATUSES[status][0] < STATUSES.get(cur, (0, ""))[0]:
            return False
    row["status"], row["status_date"] = status, today()
    if STATUSES[status][0] >= STATUSES["Applied"][0] and status not in ("Skipped",) and not row.get("applied_date"):
        if status != "Withdrawn" or cur in ("Applied", "Screening", "Interviewing", "Final round", "Offer"):
            row["applied_date"] = today()
    return True


def add_note(row, text):
    if text:
        row["notes"] = (row.get("notes", "") + (" | " if row.get("notes") else "") + f"[{today()}] {text}").strip()


def cmd_add(a):
    rows = load()
    hit = find(rows, a.company, a.role, a.url)
    if hit:
        print(f"exists {hit['id']} ({hit['status']}): {hit['company']} | {hit['role']}")
        return 0
    row = {k: "" for k in FIELDS}
    row.update(id=next_id(rows), company=a.company, role=a.role, url=a.url or "", source=a.source or "",
               location=a.location or "", work_model=a.work_model or "", salary=a.salary or "",
               fit=a.fit or "", access=a.access or "", score=a.score or "", channel=a.channel or "",
               date_found=today(), status=canon_status(a.status or "Found"), status_date=today(),
               last_activity=today(), updated=now_iso())
    if row["status"] == "Applied":
        row["applied_date"] = today()
    add_note(row, a.notes)
    rows.append(row)
    save(rows)
    print(f"added {row['id']}: {row['company']} | {row['role']} ({row['status']})")
    return 0


def cmd_add_json(a):
    items = json.loads(Path(a.file).read_text(encoding="utf-8"))
    if isinstance(items, dict):
        items = items.get("roles") or items.get("matches") or []
    rows, added, updated = load(), 0, 0
    for it in items:
        hit = find(rows, it.get("company", ""), it.get("role", ""), it.get("url", ""))
        if hit:
            changed = False
            for k in ("fit", "access", "score", "salary", "location", "work_model", "package", "contact", "legit", "employer_url"):
                if it.get(k) not in (None, "") and str(it[k]) != hit.get(k, ""):
                    hit[k] = str(it[k]); changed = True
            if it.get("status") and advance(hit, it["status"]):
                changed = True
            why = it.get("notes") or it.get("why") or ""
            if why and why not in (hit.get("notes") or ""):
                add_note(hit, why); changed = True
            if changed:
                hit["updated"] = now_iso(); updated += 1
            continue
        row = {k: "" for k in FIELDS}
        for k in FIELDS:
            if it.get(k) not in (None, ""):
                row[k] = str(it[k])
        row["id"] = next_id(rows)
        row["status"] = canon_status(it.get("status") or "Found")
        row["date_found"] = it.get("date_found") or today()
        row["status_date"] = today()
        row["last_activity"] = row["date_found"] if row["date_found"] <= today() else today()
        row["updated"] = now_iso()
        row["notes"] = ""
        add_note(row, it.get("notes") or it.get("why") or "")
        rows.append(row); added += 1
    save(rows)
    print(f"{added} added, {updated} updated ({len(rows)} rows)")
    return 0


def cmd_update(a, extra):
    rows = load()
    row = find(rows, rid=a.id)
    if not row:
        raise SystemExit(f"no row {a.id}")
    changed = False
    if a.status:
        changed |= advance(row, a.status, a.force)
    it = iter(extra)
    explicit = set()
    for k in it:
        key = k.lstrip("-").replace("-", "_")
        if key not in FIELDS or key == "id":
            raise SystemExit(f"unknown field {k}")
        row[key] = next(it, ""); changed = True; explicit.add(key)
    if a.note:
        add_note(row, a.note); changed = True
    if changed:
        if "last_activity" not in explicit:
            row["last_activity"] = today()
        row["updated"] = now_iso()
        save(rows)
    print(f"{row['id']}: {row['company']} | {row['role']} -> {row['status']}{'' if changed else ' (no change)'}")
    return 0


def cmd_seen(a):
    hit = find(load(), a.company, a.role, a.url)
    if hit:
        age = days_since(hit.get("date_found") or "")
        extra = f"  REPOST? first seen {hit.get('date_found')} ({age} days ago): pass this to the 'Is this real?' check" \
            if age is not None and age >= 14 else ""
        print(f"{hit['id']} {hit['status']}" + (f" legit={hit['legit']}" if hit.get("legit") else "") + extra)
        return 0
    return 1


def days_since(d):
    try:
        return (dt.date.today() - dt.date.fromisoformat(d[:10])).days
    except Exception:
        return None


def cmd_list(a):
    rows = load()
    if a.status:
        s = canon_status(a.status); rows = [r for r in rows if r["status"] == s]
    if a.group:
        rows = [r for r in rows if STATUSES.get(r["status"], (0, ""))[1].lower() == a.group.lower()]
    if a.json:
        print(json.dumps(rows, indent=1)); return 0
    for r in rows:
        print(f"{r['id']}  {r['status']:<15} {r['company'][:24]:<24} {r['role'][:44]:<44} fit {r['fit'] or '-':>3}  {r['access'] or ''}")
    print(f"{len(rows)} row(s)")
    return 0


def stats(rows):
    by_status = {s: 0 for s in STATUSES}
    by_group = {}
    for r in rows:
        s = r.get("status") or "Found"
        by_status[s] = by_status.get(s, 0) + 1
        g = STATUSES.get(s, (0, "Lead"))[1]
        by_group[g] = by_group.get(g, 0) + 1
    applied = [r for r in rows if is_application(r)]
    responded = [r for r in applied if is_responded(r)]
    monday = dt.date.today() - dt.timedelta(days=dt.date.today().weekday())
    this_week = [r for r in applied if r["applied_date"] >= monday.isoformat()]
    by_channel, by_via = {}, {}
    for r in applied:
        ch = r.get("channel") or "Cold"
        c = by_channel.setdefault(ch, {"applied": 0, "responded": 0})
        c["applied"] += 1
        c["responded"] += r in responded
        v = by_via.setdefault(r.get("applied_via") or "not recorded", {"applied": 0, "responded": 0})
        v["applied"] += 1
        v["responded"] += r in responded
    asked = [r for r in rows if r.get("referral_status") not in ("", None, "drafted")]
    two_weeks = (dt.date.today() - dt.timedelta(days=14)).isoformat()
    return {
        "rejections_14d": sum(1 for r in rows if r.get("status") == "Rejected" and (r.get("status_date") or "") >= two_weeks),
        "referral_asks_this_week": sum(1 for r in asked if (r.get("referral_date") or "") >= monday.isoformat()),
        "replies_due": sum(1 for r in rows if r.get("reply_due")),
        "by_via": by_via,
        "referrals": {"drafted": sum(1 for r in rows if r.get("referral_status") == "drafted"),
                      "asked": len(asked), "referred": sum(1 for r in asked if r["referral_status"] == "referred"),
                      "holding": sum(1 for r in rows if hold_state(r)[0] == "hold")},
        "legit": {v: sum(1 for r in rows if r.get("legit") == v) for v in ("Unclear", "Likely ghost", "Possible scam")},
        "total": len(rows), "by_status": by_status, "by_group": by_group,
        "applied": len(applied), "responded": len(responded),
        "response_rate": round(100 * len(responded) / len(applied)) if applied else 0,
        "applied_this_week": len(this_week),
        "cold_this_week": sum(1 for r in this_week if (r.get("channel") or "Cold").lower() in ("cold", "direct", "direct apply")),
        "cold_ready": sum(1 for r in rows if r.get("status") in ("Package ready", "Ready to submit") and (r.get("access") or "none") == "none"),
        "by_channel": by_channel,
        "active": sum(1 for r in rows if STATUSES.get(r["status"], (0, ""))[1] in ("Applied", "Screening", "Interviewing", "Offer")),
    }


def cmd_stats(a):
    st = stats(load())
    if a.json:
        print(json.dumps(st, indent=1)); return 0
    print(f"{st['total']} tracked · {st['applied']} applied ({st['applied_this_week']} this week) · "
          f"{st['responded']} responses ({st['response_rate']}%) · {st['active']} active")
    for g, n in st["by_group"].items():
        print(f"  {g:<13}{n}")
    return 0


def bdays_since(d):
    """Business days (Mon-Fri) from date d to today."""
    try:
        start = dt.date.fromisoformat((d or "")[:10])
    except ValueError:
        return None
    n, day = 0, start
    while day < dt.date.today():
        day += dt.timedelta(days=1)
        n += day.weekday() < 5
    return n


INTERVIEWED_RE = ("screen", "interview", "round", "panel", "onsite")


def followup_items(rows, applied_days=None):
    """Stage-aware next steps. Every row should end with an outcome: a reply, a close, or a decision to let it go."""
    f = load_config().get("followups", {})
    ad = applied_days if applied_days is not None else int(f.get("applied_days", 7))
    alast = int(f.get("applied_last_days", 21))
    if f.get("note_on_apply"):            # 1.9.0 experiment: a note the day you apply, one follow-up 3 days later
        ad, alast = (applied_days if applied_days is not None else 3), 10
    ci, last, close = (int(f.get("interview_checkin_bdays", 5)), int(f.get("interview_last_bdays", 12)),
                       int(f.get("close_after_bdays", 25)))
    out = []
    for r in rows:
        st, notes = r.get("status", ""), (r.get("notes") or "").lower()
        since = r.get("last_activity") or r.get("applied_date") or ""
        if st == "Applied":
            d = days_since(since)
            if d is None or d < ad:
                continue
            if d >= alast + 14:
                kind, hint = "close", f"{d} days with no reply: mark it Ghosted to close the loop (it can always reopen)"
            elif d >= alast:
                kind, hint = "last", "send one last short follow-up if you have a contact, or mark Ghosted"
            else:
                kind, hint = "nudge", "follow up if you have a contact (outreach skill, nudge shape)"
            out.append({"kind": kind, "days": d, "unit": "d", "row": r, "hint": hint})
        elif st in ("Screening", "Interviewing", "Final round"):
            b = bdays_since(since)
            if b is None or b < ci:
                continue
            if b >= close:
                kind, hint = "close", f"{b} business days since the last word: mark it Ghosted to close the loop"
            elif b >= last:
                kind, hint = "last", "one last short note to the recruiter (outreach skill, 'Post-interview, last note'), then close it if nothing comes"
            else:
                kind, hint = "checkin", "a short check-in with the recruiter (outreach skill, 'Post-interview check-in')"
            out.append({"kind": kind, "days": b, "unit": "bd", "row": r, "hint": hint})
        elif st == "Rejected":
            d = days_since(r.get("status_date") or "")
            interviewed = bool(r.get("interviews")) or any(w in notes for w in INTERVIEWED_RE)
            if f.get("feedback_ask", True) and d is not None and d <= 3 and interviewed and "feedback asked" not in notes:
                out.append({"kind": "feedback", "days": d, "unit": "d", "row": r,
                            "hint": "optional: a two-line reply thanking them and asking for one piece of feedback (outreach skill, 'After a rejection')"})
    # by value: interview check-ins first, then notes to a person on file, then feedback asks, then closes
    order = {"checkin": 0, "last": 1, "nudge": 2, "feedback": 3, "close": 4}
    has_contact = lambda x: 0 if (x["row"].get("contact") or x["row"].get("referrer")) else 1
    interview = lambda x: 0 if x["row"].get("status") in ("Screening", "Interviewing", "Final round") else 1
    return sorted(out, key=lambda x: (order[x["kind"]], interview(x), has_contact(x), -x["days"]))


def cmd_followups(a):
    items = followup_items(load(), a.days)
    if a.json:
        print(json.dumps([{"id": i["row"]["id"], "company": i["row"]["company"], "role": i["row"]["role"],
                           "status": i["row"]["status"], "kind": i["kind"], "days": i["days"], "unit": i["unit"],
                           "contact": i["row"].get("contact", ""), "hint": i["hint"]} for i in items], indent=1))
        return 0
    closes = [i for i in items if i["kind"] == "close"]
    for i in items:
        if i["kind"] == "close" and len(closes) > 3:
            continue
        r = i["row"]
        print(f"{r['id']}  {i['days']:>3}{i['unit']:<2} {r['status']:<13} {r['company']} | {r['role']}  -> {i['hint']}")
    if len(closes) > 3:
        print(f"{len(closes)} quiet applications ready to close: say 'close the quiet ones' (tracker.py close-quiet)")
    if not items:
        print("no follow-ups due")
    return 0


def cmd_close_quiet(a):
    """Mark every row the follow-ups call 'close' as Ghosted, keeping its notes. --dry-run lists them."""
    rows = load()
    items = [i for i in followup_items(rows) if i["kind"] == "close"
             and (a.days is None or i["days"] >= a.days)]
    for i in items:
        r = i["row"]
        print(f"{'would close' if a.dry_run else 'closed'} {r['id']} {r['company']} | {r['role']} ({i['days']}{i['unit']} quiet)")
        if not a.dry_run:
            advance(r, "Ghosted")
            add_note(r, f"closed as Ghosted after {i['days']}{i['unit']} with no reply (close-quiet)")
            r["updated"] = now_iso()
    if items and not a.dry_run:
        save(rows)
    if not items:
        print("nothing quiet enough to close")
    return 0


def skipped_summary(rows, since=""):
    """Skipped rows since a date: counts by reason, and the skips worth a second look (a tier-1 company, a person
    behind it, or a fit of 80 or more lost to one knockout)."""
    since = since or today()
    tiers = {}
    tc = ROOT / "profile" / "target-companies.csv"
    if tc.exists():
        for r in read_csv(tc)[1]:
            tiers[(r.get("company") or "").strip().lower()] = (r.get("tier") or "").strip()
    sk = [r for r in rows if r.get("status") == "Skipped" and (r.get("status_date") or r.get("date_found") or "") >= since]
    reasons = {}
    notable = []
    for r in sk:
        note = re.sub(r"^\s*\[\d{4}-\d{2}-\d{2}\]\s*", "", (r.get("notes") or "").split(" | ")[0])
        key = " ".join(re.split(r"[.;:(]", note, maxsplit=1)[0].strip().lower().split()[:5]) or "no reason given"
        reasons[key] = reasons.get(key, 0) + 1
        why = []
        if tiers.get((r.get("company") or "").strip().lower()) == "1":
            why.append("tier 1")
        if (r.get("access") or "none") not in ("", "none", "cold"):
            why.append(f"access {r.get('access')}")
        try:
            if float(r.get("fit") or 0) >= 80:
                why.append(f"fit {r.get('fit')}")
        except ValueError:
            pass
        if why:
            notable.append({"id": r["id"], "company": r["company"], "role": r["role"], "why": ", ".join(why), "reason": key})
    return {"since": since, "total": len(sk), "reasons": sorted(reasons.items(), key=lambda x: -x[1]), "notable": notable}


def cmd_skipped(a):
    s = skipped_summary(load(), a.since or "")
    if a.json:
        print(json.dumps(s, indent=1)); return 0
    if not s["total"]:
        print(f"nothing skipped since {s['since']}"); return 0
    print(f"Skipped {s['total']}: " + ", ".join(f"{n} {k}" for k, n in s["reasons"]))
    for n in s["notable"]:
        print(f"  worth a look: {n['id']} {n['company']} | {n['role']} ({n['why']}): {n['reason']}")
    return 0


SUBMITS = ROOT / "data" / "submits.csv"
SUBMIT_FIELDS = ["time", "id", "kind", "dir", "result", "confirmation"]


def cmd_submit_intent(a):
    _, log = read_csv(SUBMITS)
    log.append({"time": now_iso(), "id": a.id, "kind": "intent", "dir": a.dir or "", "result": "", "confirmation": ""})
    write_csv(SUBMITS, SUBMIT_FIELDS, log)
    print(f"{a.id}: intent recorded; record the outcome right after Submit")
    return 0


def cmd_submit_outcome(a):
    if a.result not in ("submitted", "failed", "unknown"):
        raise SystemExit("--result must be submitted, failed or unknown")
    _, log = read_csv(SUBMITS)
    log.append({"time": now_iso(), "id": a.id, "kind": "outcome", "dir": "", "result": a.result, "confirmation": a.confirmation or ""})
    write_csv(SUBMITS, SUBMIT_FIELDS, log)
    print(f"{a.id}: {a.result}")
    return 0


def open_intents(log=None):
    """Intents with no outcome after them: a run that stopped between pressing Submit and recording it."""
    if log is None:
        _, log = read_csv(SUBMITS)
    last = {}
    for e in log:
        last[e["id"]] = e
    return [e for e in last.values() if e["kind"] == "intent"]


def cmd_submits(a):
    _, log = read_csv(SUBMITS)
    items = open_intents(log) if a.open else log
    if a.json:
        print(json.dumps(items, indent=1)); return 0
    for e in items:
        print(f"{e['time'][:16]}  {e['id']}  {e['kind']:<8} {e.get('result', '')} {e.get('dir', '')} {e.get('confirmation', '')}".rstrip())
    if a.open and items:
        print("settle each one from the confirmation email (or ask the owner) before any new submit to that role; never submit it again blind")
    if not items:
        print("no open submits" if a.open else "no submits logged")
    return 0


ACTIVE_STATUSES = ("Applied", "Screening", "Interviewing", "Final round")
GENERIC_TITLE_WORDS = {"senior", "sr", "staff", "principal", "lead", "head", "junior", "jr", "associate", "manager", "director",
                       "product", "program", "project", "engineer", "engineering", "designer", "analyst", "specialist",
                       "coordinator", "i", "ii", "iii", "iv", "of", "and", "the", "for", "a", "vp", "chief", "officer", "team"}


def similar_function(a: str, b: str) -> bool:
    """Same team or function: they share a word beyond the generic title words (payments, platform, data), or the
    titles are nearly the same. 'Senior Product Manager, Payments' vs 'Senior Product Manager, Growth' is not."""
    wa = {w for w in re.findall(r"[a-z0-9]+", a.lower()) if w not in GENERIC_TITLE_WORDS}
    wb = {w for w in re.findall(r"[a-z0-9]+", b.lower()) if w not in GENERIC_TITLE_WORDS}
    if wa and wb:
        return bool(wa & wb)
    return similar(a, b) >= 0.85


def company_check(rows, company, role="", url="", exclude_id=""):
    """Per-company limits. Applying many times to one company lowers the odds of each application (Huntr, 2026)."""
    v = load_config().get("volume", {})
    max_open, window = int(v.get("max_open_per_company", 2)), int(v.get("company_window_days", 60))
    cool = int(v.get("reapply_after_rejection_days", 90))
    since_window = (dt.date.today() - dt.timedelta(days=window)).isoformat()
    since_cool = (dt.date.today() - dt.timedelta(days=cool)).isoformat()
    same = [r for r in rows if similar(r.get("company", ""), company) >= 0.8 and r.get("id") != exclude_id]
    url = (url or "").strip().rstrip("/")
    same_req = [r for r in same if r.get("applied_date") and (
        (url and url in (r.get("url", "").rstrip("/"), r.get("employer_url", "").rstrip("/"))) or (role and similar(r.get("role", ""), role) >= 0.85))]
    open_now = [r for r in same if (r.get("status") in ACTIVE_STATUSES and (r.get("applied_date") or "") >= since_window)
                or (r.get("status") in ("Package ready", "Ready to submit") and (r.get("date_found") or "") >= since_window)]
    cooldown = [r for r in same if r.get("status") == "Rejected" and (r.get("status_date") or "") >= since_cool
                and role and similar_function(r.get("role", ""), role)]
    if same_req:
        verdict, why = "SAME REQ", f"already applied to this role ({same_req[0]['id']}, {same_req[0].get('applied_date')}, {same_req[0]['status']})"
    elif len(open_now) >= max_open:
        oldest = min((r.get("applied_date") or r.get("date_found") or today()) for r in open_now)
        eases = (dt.date.fromisoformat(oldest[:10]) + dt.timedelta(days=window)).isoformat()
        verdict, why = "LIMIT", (f"{len(open_now)} open or queued at {company} in the last {window} days (limit {max_open}: "
                                 f"{', '.join(r['id'] + ' ' + r['role'] for r in open_now)}); eases {eases}, or sooner if one closes")
    elif cooldown:
        ends = (dt.date.fromisoformat(cooldown[0].get("status_date")[:10]) + dt.timedelta(days=cool)).isoformat()
        verdict, why = "COOLDOWN", (f"rejected for a similar role on {cooldown[0].get('status_date')} ({cooldown[0]['id']} "
                                    f"{cooldown[0]['role']}); wait until {ends} unless a person there invites you")
    else:
        verdict, why = "OK", f"{len(open_now)} open application(s) at {company}"
    return {"verdict": verdict, "why": why, "open": [r["id"] for r in open_now], "max_open": max_open}


def cmd_company(a):
    r = company_check(load(), a.company, a.role or "", a.url or "")
    if a.json:
        print(json.dumps(r, indent=1))
    else:
        print(f"{r['verdict']}: {r['why']}")
    return 0 if r["verdict"] == "OK" else 1


INBOUND = "they reached out"          # the tracker source for a recruiter or hiring manager who wrote first (1.7)


def reply_items(rows):
    """Messages waiting for the user's reply, most urgent first: their deadline when they gave one, else a day after
    the message came in (answering within a day is what moves a process)."""
    out = []
    for r in rows:
        if not (r.get("reply_due") or r.get("reply_by")):
            continue
        since = r.get("reply_due") or ""
        waited = days_since(since) if since else None
        by = r.get("reply_by") or ""
        left = -days_since(by) if by and days_since(by) is not None else None
        if left is not None:
            when = "due today" if left == 0 else (f"due in {left} day(s)" if left > 0 else f"{-left} day(s) past their deadline")
        else:
            when = "came in today" if not waited else f"waiting {waited} day(s)"
        due = by or (dt.date.fromisoformat(since[:10]) + dt.timedelta(days=1)).isoformat() if (by or since) else "9999"
        inbound = (r.get("source") or "").lower() == INBOUND and not r.get("applied_date")
        out.append({"id": r["id"], "company": r["company"], "role": r["role"], "contact": r.get("contact", ""),
                    "since": since, "by": by, "days": waited, "days_left": left, "when": when, "due": due,
                    "inbound": inbound})
    return sorted(out, key=lambda x: (not x["inbound"], x["due"]))     # someone who reached out comes first


def cmd_replies(a):
    out = reply_items(load())
    if a.json:
        print(json.dumps(out, indent=1)); return 0
    for o in out:
        print(f"{o['id']}  {'THEY REACHED OUT: ' if o['inbound'] else ''}reply to {o['contact'] or 'the recruiter'} at "
              f"{o['company']} ({o['role']}): {o['when']}")
    if not out:
        print("no replies waiting")
    return 0


def cmd_apply_events(a):
    events = json.loads(Path(a.file).read_text(encoding="utf-8"))
    rows = load()
    changes = []
    for ev in events:
        if not ev.get("company") or not (ev.get("stage") or ev.get("needs_reply") or ev.get("replied")):
            changes.append(f"SKIP  event without company/stage: {ev}"); continue
        stage = canon_status(ev["stage"]) if ev.get("stage") else ""
        row = find(rows, ev.get("company", ""), ev.get("role", ""), ev.get("url", ""), ev.get("id", ""))
        if row is None and not stage:
            changes.append(f"SKIP  no tracker row for {ev['company']} | {ev.get('role', '')}"); continue
        if row is None:
            row = {k: "" for k in FIELDS}
            row.update(id=next_id(rows), company=ev["company"], role=ev.get("role") or "Unnamed role",
                       source=ev.get("source") or "Gmail", date_found=ev.get("event_date") or today(),
                       status="Found", status_date=today(), channel=ev.get("channel", ""))
            rows.append(row)
            changes.append(f"NEW   {row['id']} {row['company']} | {row['role']}")
        before = row["status"]
        had_applied = bool(row.get("applied_date"))
        moved = advance(row, stage) if stage else False
        if moved and not had_applied and row.get("applied_date"):
            row["applied_date"] = (ev.get("stage_date") if stage == "Applied" else None) or ev.get("event_date") or today()
        for k_ev, k_row in (("channel", "channel"), ("contact", "contact"), ("next_step", "next_step"),
                            ("next_step_due", "next_step_due"), ("location", "location")):
            if ev.get(k_ev):
                row[k_row] = ev[k_ev]
        if ev.get("needs_reply"):
            row["reply_due"] = row.get("reply_due") or ev.get("event_date") or today()   # waiting since
            row["reply_by"] = ev.get("reply_by") or row.get("reply_by") or ""          # their deadline, if they gave one
        if ev.get("replied"):
            row["reply_due"] = row["reply_by"] = ""
        if ev.get("interview_note"):
            row["interviews"] = (row.get("interviews", "") + "; " if row.get("interviews") else "") + ev["interview_note"]
        tag = f"[sync {ev.get('event_date') or today()}] {ev.get('note', '')}".strip()
        if tag not in row.get("notes", ""):
            row["notes"] = (row.get("notes", "") + " | " if row.get("notes") else "") + tag
        row["last_activity"] = max(row.get("last_activity") or "", ev.get("event_date") or today())
        row["updated"] = now_iso()
        if moved:
            changes.append(f"MOVE  {row['id']} {row['company']} | {row['role']}: {before or 'new'} -> {row['status']}")
    for c in changes:
        print(c)
    if a.dry_run:
        print("(dry run: nothing written)"); return 0
    save(rows, "sync")
    print(f"{sum(c.startswith('MOVE') for c in changes)} stage change(s) written")
    return 0


def hold_state(r):
    """('hold', why) while a referral ask holds the package; ('release', why) when it's time to apply; ('', '') otherwise."""
    if r.get("status") not in ("Shortlisted", "Package ready", "Ready to submit") or not r.get("referral_status"):
        return "", ""
    who = r.get("referrer") or "your contact"
    st, until = r.get("referral_status"), r.get("hold_until") or ""
    if st == "drafted":
        return "hold", f"the ask to {who} is drafted but not sent: send it, then say 'I sent the ask to {who}' (the hold starts then)"
    if st == "referred":
        return "release", f"{who} referred you: apply now and name them as the referral"
    if st in ("declined", "no-reply"):
        return "release", f"no referral from {who}: apply anyway"
    if until and until > today():
        return "hold", f"referral ask out to {who} since {r.get('referral_date') or '?'}; apply on {until} either way"
    return "release", f"the hold for {who}'s referral ended {until or 'already'}: apply now (a late referral still helps)"


def cmd_hold(a):
    rows = load()
    row = find(rows, rid=a.id)
    if not row:
        raise SystemExit(f"no row {a.id}")
    row["referrer"] = a.referrer
    if a.sent:
        start_hold(row, a.days)
        add_note(row, f"referral ask sent to {a.referrer}; holding until {row['hold_until']}")
        msg = f"held until {row['hold_until']} (referral ask to {a.referrer})"
    else:
        row["referral_status"], row["referral_date"], row["hold_until"] = "drafted", "", ""
        add_note(row, f"referral ask to {a.referrer} drafted; held until it's sent")
        msg = f"held: the ask to {a.referrer} is drafted; the {hold_days(a.days)}-day hold starts when it's sent " \
              f"(tracker.py referral {row['id']} --status asked)"
    row["last_activity"], row["updated"] = today(), now_iso()
    save(rows)
    print(f"{row['id']}: {row['company']} | {row['role']} {msg}")
    return 0


def hold_days(days=None) -> int:
    return days if days is not None else int(load_config().get("referral_first", {}).get("hold_days", 2))


def start_hold(row, days=None):
    row["referral_status"], row["referral_date"] = "asked", today()
    row["hold_until"] = (dt.date.today() + dt.timedelta(days=hold_days(days))).isoformat()


def cmd_referral(a):
    rows = load()
    row = find(rows, rid=a.id)
    if not row:
        raise SystemExit(f"no row {a.id}")
    if a.status not in REFERRAL_STATUSES:
        raise SystemExit(f"--status must be one of: {', '.join(REFERRAL_STATUSES)}")
    if a.referrer:
        row["referrer"] = a.referrer
    if a.status == "asked":
        start_hold(row, getattr(a, "days", None))   # the ask went out: the hold clock starts now
    else:
        row["referral_status"] = a.status
        row["hold_until"] = ""
    if a.status == "referred":
        row["channel"] = "Referral"
        if row.get("access") in ("", "none", "cold", "1st-degree", "former-employer"):
            row["access"] = "referral"
    add_note(row, f"referral: {a.status}" + (f" ({row.get('referrer')})" if row.get("referrer") else ""))
    row["last_activity"], row["updated"] = today(), now_iso()
    save(rows)
    extra = f"; held until {row['hold_until']}" if a.status == "asked" else ""
    print(f"{row['id']}: {row['company']} | {row['role']} referral {a.status}{extra}")
    if a.status == "referred":
        print(f"  thank {row.get('referrer') or 'the person who referred you'} now (outreach skill, 'Thank the referrer'), "
              f"then: tracker.py update {row['id']} --referrer_thanked referral:{today()}")
    return 0


def cmd_holds(a):
    out = []
    for r in load():
        state, why = hold_state(r)
        if state:
            out.append({"id": r["id"], "company": r["company"], "role": r["role"], "state": state, "why": why,
                        "referrer": r.get("referrer", ""), "hold_until": r.get("hold_until", ""), "package": r.get("package", ""),
                        "autopilot": False})   # a referral row is applied by the user (often through the referrer's link)
    if a.json:
        print(json.dumps(out, indent=1)); return 0
    for o in out:
        print(f"{o['id']}  {o['state'].upper():<8} {o['company']} | {o['role']}: {o['why']}"
              + (" (you apply: autopilot never submits a referral row)" if o["state"] == "release" else ""))
    if not out:
        print("no referral holds")
    return 0


def cmd_thanks(a):
    """Referrers to thank: once when the referral goes in, and again when the role reaches an outcome (an offer, a hire,
    a rejection or a close). referrer_thanked holds 'referral:<date>' after the first and '<date>' after the second."""
    out = []
    for r in load():
        rs, thanked = r.get("referral_status"), r.get("referrer_thanked") or ""
        if rs not in ("referred", "asked") or (thanked and not thanked.startswith("referral:")):
            continue
        who = r.get("referrer") or "the person who referred you"
        group = STATUSES.get(r.get("status"), (0, ""))[1]
        if group in ("Closed", "Offer") and r.get("status") != "Skipped":
            out.append({"id": r["id"], "company": r["company"], "role": r["role"], "referrer": who, "when": "outcome",
                        "outcome": r["status"], "referral_status": rs, "mark": today()})
        elif rs == "referred" and not thanked:
            out.append({"id": r["id"], "company": r["company"], "role": r["role"], "referrer": who, "when": "referral",
                        "outcome": "", "referral_status": rs, "mark": f"referral:{today()}"})
    if a.json:
        print(json.dumps(out, indent=1)); return 0
    for o in out:
        what = f"ended {o['outcome']}" if o["when"] == "outcome" else "the referral went in"
        print(f"{o['id']}  thank {o['referrer']}: {o['company']} | {o['role']} {what}"
              f" (then: tracker.py update {o['id']} --referrer_thanked {o['mark']})")
    if not out:
        print("no referrer thank-yous due")
    return 0


def cmd_log_run(a):
    fields = ["date", "mode", "profile", "found", "shortlisted", "packages", "applied", "notes_drafted", "career_pages", "notes"]
    cfg = load_config()
    mode = a.mode or cfg.get("mode") or ""
    profile = a.profile or cfg.get("run_profile") or ""
    for k in ("found", "shortlisted", "packages", "applied", "notes_drafted"):
        if not str(getattr(a, k)).isdigit():
            raise SystemExit(f"--{k.replace('_', '-')} must be a whole number, not {getattr(a, k)!r}")
    if mode and mode not in ("copilot", "autopilot", "manual", "rest", "skipped"):
        raise SystemExit("--mode must be copilot, autopilot, manual, rest or skipped")
    _, rows = read_csv(RUNLOG)
    rows.append({"date": now_iso(), "mode": mode, "profile": profile, "found": a.found, "shortlisted": a.shortlisted,
                 "packages": a.packages, "applied": a.applied, "notes_drafted": a.notes_drafted,
                 "career_pages": (a.career_pages or "").lower(), "notes": a.notes or ""})
    write_csv(RUNLOG, fields, rows)
    print(f"logged run ({len(rows)} total)")
    return 0


def cmd_export_xlsx(a):
    try:
        import openpyxl
        from openpyxl.styles import Font, PatternFill
    except ImportError:
        raise SystemExit("openpyxl is not installed: pip install openpyxl")
    out = Path(a.out or ROOT / "data" / "tracker.xlsx")
    wb = openpyxl.Workbook(); ws = wb.active; ws.title = "Tracker"
    ws.append(FIELDS)
    for c in ws[1]:
        c.font = Font(bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor="1F2A44")
    for r in load():
        ws.append([r.get(k, "") for k in FIELDS])
    ws.freeze_panes = "A2"
    wb.save(out)
    print(f"wrote {out}")
    return 0


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    sp = p.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("add")
    for f in ("company", "role"):
        s.add_argument(f"--{f}", required=True)
    for f in ("url", "source", "location", "work-model", "salary", "fit", "access", "score", "status", "channel", "notes"):
        s.add_argument(f"--{f}")
    s = sp.add_parser("add-json"); s.add_argument("file")
    s = sp.add_parser("update", allow_abbrev=False); s.add_argument("id"); s.add_argument("--status"); s.add_argument("--note"); s.add_argument("--force", action="store_true")
    s = sp.add_parser("seen"); s.add_argument("--company", required=True); s.add_argument("--role", required=True); s.add_argument("--url")
    s = sp.add_parser("list"); s.add_argument("--status"); s.add_argument("--group"); s.add_argument("--json", action="store_true")
    s = sp.add_parser("stats"); s.add_argument("--json", action="store_true")
    s = sp.add_parser("followups"); s.add_argument("--days", type=int); s.add_argument("--json", action="store_true")
    s = sp.add_parser("close-quiet"); s.add_argument("--days", type=int); s.add_argument("--dry-run", dest="dry_run", action="store_true")
    s = sp.add_parser("skipped"); s.add_argument("--since"); s.add_argument("--json", action="store_true")
    s = sp.add_parser("submit-intent"); s.add_argument("id"); s.add_argument("--dir")
    s = sp.add_parser("submit-outcome"); s.add_argument("id"); s.add_argument("--result", required=True); s.add_argument("--confirmation")
    s = sp.add_parser("submits"); s.add_argument("--open", action="store_true"); s.add_argument("--json", action="store_true")
    s = sp.add_parser("company"); s.add_argument("company"); s.add_argument("--role"); s.add_argument("--url"); s.add_argument("--json", action="store_true")
    s = sp.add_parser("replies"); s.add_argument("--json", action="store_true")
    s = sp.add_parser("apply-events"); s.add_argument("file"); s.add_argument("--dry-run", action="store_true")
    s = sp.add_parser("hold"); s.add_argument("id"); s.add_argument("--referrer", required=True); s.add_argument("--days", type=int); s.add_argument("--sent", action="store_true")
    s = sp.add_parser("referral"); s.add_argument("id"); s.add_argument("--status", required=True); s.add_argument("--referrer"); s.add_argument("--days", type=int)
    s = sp.add_parser("holds"); s.add_argument("--json", action="store_true")
    s = sp.add_parser("thanks"); s.add_argument("--json", action="store_true")
    s = sp.add_parser("log-run")
    for f in ("found", "shortlisted", "packages", "applied", "notes-drafted"):
        s.add_argument(f"--{f}", default="0")
    s.add_argument("--mode"); s.add_argument("--notes"); s.add_argument("--profile")
    s.add_argument("--career-pages", dest="career_pages", choices=["yes", "no", "tier1", "tier1+2"])
    s = sp.add_parser("export-xlsx"); s.add_argument("out", nargs="?")
    a, extra = p.parse_known_args()
    if extra and a.cmd != "update":
        p.error(f"unrecognized arguments: {' '.join(extra)}")
    fn = {"add": cmd_add, "add-json": cmd_add_json, "seen": cmd_seen, "list": cmd_list, "stats": cmd_stats,
          "followups": cmd_followups, "apply-events": cmd_apply_events, "log-run": cmd_log_run,
          "close-quiet": cmd_close_quiet, "skipped": cmd_skipped, "submit-intent": cmd_submit_intent,
          "submit-outcome": cmd_submit_outcome, "submits": cmd_submits,
          "export-xlsx": cmd_export_xlsx, "hold": cmd_hold, "referral": cmd_referral, "holds": cmd_holds,
          "thanks": cmd_thanks, "company": cmd_company, "replies": cmd_replies}
    if a.cmd == "update":
        return cmd_update(a, extra)
    return fn[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
