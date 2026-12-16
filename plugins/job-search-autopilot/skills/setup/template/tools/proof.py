#!/usr/bin/env python3
"""The proof page (1.7.0): three or four short case studies, how you work, and how to reach you, as one
self-contained web page and a PDF. Nothing is published: you choose where it goes.

  python3 tools/proof.py build [--hide-employer] [--no-pdf]   profile/proof/proof.md -> profile/proof/index.html (+ .pdf)
  python3 tools/proof.py check                                 the page through checks.py proof

proof.md (written by Claude from the career corpus, numbers only from resume/approved-numbers.md):

  ---
  name: Jordan Lee
  title: Senior Product Manager, card onboarding and payments
  email: jordan.lee@example.com
  links: LinkedIn: linkedin.com/in/jordan-lee-example
  employer_as: a consumer lender          (what to call the current employer when it is hidden)
  ---
  ## How I work
  One or two short paragraphs.

  ## <Case study title>
  Problem: ...
  What I did: ...
  Result: ...

In a quiet search (situation.quiet_search.enabled), the current employer's name is always replaced; --hide-employer
does the same any time. The PDF needs Google Chrome, Chromium, Edge or LibreOffice on this computer; without one,
open index.html in a browser and print it to PDF.
"""
from __future__ import annotations

import html
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ROOT, load_config  # noqa: E402

DIR = ROOT / "profile" / "proof"
SRC = DIR / "proof.md"
OUT = DIR / "index.html"
PARTS = ("Problem", "What I did", "Result")
BROWSERS = ("google-chrome", "chromium", "chromium-browser", "microsoft-edge",
            "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
            "/Applications/Chromium.app/Contents/MacOS/Chromium",
            "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
            r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")


def parse(text: str) -> dict:
    meta, body = {}, text
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", text, re.S)
    if m:
        for line in m.group(1).splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip().lower()] = re.sub(r"\s+\(.*\)\s*$", "", v.strip())
        body = m.group(2)
    sections = []
    for block in re.split(r"(?m)^##\s+", body)[1:]:
        head, _, rest = block.partition("\n")
        parts, current = {}, None
        for line in rest.splitlines():
            pm = re.match(r"^\s*\**(Problem|What I did|Result)\**\s*[:.]\**\s*(.*)$", line, re.I)
            if pm:
                current = next(p for p in PARTS if p.lower() == pm.group(1).lower())
                parts[current] = pm.group(2).strip()
            elif current and line.strip():
                parts[current] += " " + line.strip()
        sections.append({"title": head.strip(), "parts": parts, "text": rest.strip()})
    return {"meta": meta, "sections": sections}


def hide(text: str, employer: str, as_: str) -> str:
    if not employer:
        return text
    return re.sub(re.escape(employer), as_ or "my current employer", text, flags=re.I)


def paras(text: str) -> str:
    return "".join(f"<p>{html.escape(p.strip())}</p>" for p in re.split(r"\n\s*\n", text) if p.strip())


CSS = """
:root { --ink: #1b2a33; --ink-2: #4a5a64; --rule: #d9e0e4; --accent: #0f5c63; --paper: #ffffff; }
* { box-sizing: border-box; }
html { -webkit-text-size-adjust: 100%; }
body { margin: 0; background: var(--paper); color: var(--ink); font: 17px/1.6 -apple-system, "Segoe UI", Roboto,
       "Helvetica Neue", Arial, sans-serif; }
main { max-width: 760px; margin: 0 auto; padding: 64px 28px 80px; }
header { border-bottom: 3px solid var(--accent); padding-bottom: 24px; margin-bottom: 40px; }
h1 { font: 600 40px/1.1 Charter, "Iowan Old Style", "Palatino Linotype", Georgia, serif; margin: 0 0 8px; letter-spacing: -0.01em; }
.role { font-size: 19px; color: var(--ink-2); margin: 0 0 16px; }
.contact { display: flex; flex-wrap: wrap; gap: 6px 22px; font-size: 15px; margin: 0; padding: 0; list-style: none; }
.contact a { color: var(--accent); text-decoration: none; border-bottom: 1px solid currentColor; }
.contact a:focus-visible { outline: 2px solid var(--accent); outline-offset: 3px; }
h2 { font: 600 24px/1.25 Charter, "Iowan Old Style", "Palatino Linotype", Georgia, serif; margin: 48px 0 14px; }
.how p { margin: 0 0 12px; max-width: 64ch; }
.case { margin-top: 40px; border-top: 1px solid var(--rule); break-inside: avoid; page-break-inside: avoid; }
.case h2 { margin-top: 28px; }
.case dl { display: grid; grid-template-columns: 9.5em minmax(0, 1fr); gap: 10px 20px; margin: 0; }
.case dt { font-size: 14px; font-weight: 600; color: var(--accent); padding-top: 3px; }
.case dd { margin: 0; max-width: 60ch; }
footer { margin-top: 56px; font-size: 14px; color: var(--ink-2); }
@media (max-width: 560px) { main { padding: 40px 20px 56px; } h1 { font-size: 32px; }
  .case dl { grid-template-columns: 1fr; gap: 2px; } .case dd { margin-bottom: 10px; } }
@media print { body { font-size: 11.5pt; } main { padding: 0; max-width: none; } h2 { margin-top: 28px; }
  .contact a { border: 0; color: var(--ink); } }
"""


def render(doc: dict, employer: str = "", employer_as: str = "") -> str:
    m = doc["meta"]
    h = lambda s: html.escape(hide(s or "", employer, employer_as))
    contact = []
    if m.get("email"):
        contact.append(f'<li><a href="mailto:{html.escape(m["email"])}">{html.escape(m["email"])}</a></li>')
    for link in [x.strip() for x in (m.get("links") or "").split("|") if x.strip()]:
        lm = re.match(r"^([A-Za-z][A-Za-z ]*):\s*(\S.*)$", link)
        label, url = (lm.group(1), lm.group(2)) if lm and not lm.group(2).startswith("//") else ("", link)
        href = url if re.match(r"^https?://", url) else "https://" + url
        contact.append(f'<li><a href="{html.escape(href)}">{html.escape(label.strip() or url)}</a></li>')
    out = [f'<header><h1>{h(m.get("name"))}</h1><p class="role">{h(m.get("title"))}</p>'
           f'<ul class="contact">{"".join(contact)}</ul></header>']
    for s in doc["sections"]:
        if s["parts"]:
            rows = "".join(f"<dt>{p}</dt><dd>{h(s['parts'][p])}</dd>" for p in PARTS if s["parts"].get(p))
            out.append(f'<section class="case"><h2>{h(s["title"])}</h2><dl>{rows}</dl></section>')
        else:
            out.append(f'<section class="how"><h2>{h(s["title"])}</h2>{paras(hide(s["text"], employer, employer_as))}</section>')
    out.append(f'<footer>{h(m.get("name"))}{" · " + html.escape(m["email"]) if m.get("email") else ""}</footer>')
    title = h(m.get("name")) + (" · " + h(m.get("title")) if m.get("title") else "")
    return ("<!DOCTYPE html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">"
            "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">"
            f"<title>{title}</title><style>{CSS}</style></head><body><main>{''.join(out)}</main></body></html>\n")


def to_pdf(page: Path) -> Path | None:
    pdf = page.with_name(page.stem.replace("index", "proof") + ".pdf")
    for exe in BROWSERS:
        path = shutil.which(exe) or (exe if os.path.exists(exe) else None)
        if not path:
            continue
        args = [path, "--headless", "--disable-gpu", "--no-pdf-header-footer", "--no-first-run", "--no-default-browser-check",
                "--disable-background-networking", "--disable-component-update", "--disable-sync",
                "--disable-domain-reliability", "--disable-client-side-phishing-detection", "--metrics-recording-only",
                f"--print-to-pdf={pdf}", page.as_uri()]           # a local file only: no network
        if hasattr(os, "geteuid") and os.geteuid() == 0:
            args.insert(1, "--no-sandbox")
        try:
            subprocess.run(args, capture_output=True, timeout=90)
        except (OSError, subprocess.SubprocessError):
            continue
        if pdf.exists() and pdf.stat().st_size > 0:
            return pdf
    for exe in ("soffice", "libreoffice", "/Applications/LibreOffice.app/Contents/MacOS/soffice"):
        path = shutil.which(exe) or (exe if os.path.exists(exe) else None)
        if path:
            try:
                subprocess.run([path, "--headless", "--convert-to", "pdf", "--outdir", str(page.parent), str(page)],
                               capture_output=True, timeout=120)
            except (OSError, subprocess.SubprocessError):
                continue
            made = page.with_suffix(".pdf")
            if made.exists():
                made.replace(pdf)
                return pdf
    return None


def main(argv: list) -> int:
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    if argv[0] == "check":
        r = subprocess.run([sys.executable, str(Path(__file__).with_name("checks.py")), "proof", str(OUT)], cwd=ROOT)
        return r.returncode
    if argv[0] != "build":
        print(__doc__)
        return 2
    if not SRC.exists():
        print("No profile/proof/proof.md yet: write it from the career corpus first (the be-found skill).")
        return 2
    doc = parse(SRC.read_text(encoding="utf-8"))
    cases = [s for s in doc["sections"] if s["parts"]]
    cfg = load_config()
    q = (cfg.get("situation") or {}).get("quiet_search") or {}
    employer = (q.get("current_employer") or "").strip() if (q.get("enabled") or "--hide-employer" in argv) else ""
    if "--hide-employer" in argv and not employer:
        employer = (q.get("current_employer") or "").strip()
    DIR.mkdir(parents=True, exist_ok=True)
    OUT.write_text(render(doc, employer, doc["meta"].get("employer_as", "")), encoding="utf-8")
    print(f"Proof page: {OUT.relative_to(ROOT)} ({len(cases)} case stud{'y' if len(cases) == 1 else 'ies'}"
          + (f"; your current employer shown as '{doc['meta'].get('employer_as') or 'my current employer'}'" if employer else "") + ")")
    if not 3 <= len(cases) <= 4:
        print(f"  It works best with three or four case studies (it has {len(cases)}).")
    missing = [s["title"] for s in cases if len(s["parts"]) < 3]
    if missing:
        print("  Each case study needs Problem, What I did and Result: " + ", ".join(missing))
    if "--no-pdf" not in argv:
        pdf = to_pdf(OUT)
        print(f"  PDF: {pdf.relative_to(ROOT)}" if pdf else
              "  No PDF: open index.html in a browser and print it to PDF (no Chrome, Edge or LibreOffice found).")
    print("Nothing is published. Next: python3 tools/proof.py check, then choose where it lives.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
