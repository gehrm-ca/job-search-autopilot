#!/usr/bin/env python3
"""Build the user-panel report (HTML, then PDF) from the consolidated findings and the panelists' ratings.

  python3 evals/panel/report/build_report.py [--pdf out.pdf]

Reads evals/panel/report/consolidated.json (written by the coordinator after reading every panelist's
report) and evals/panel/results/<slug>/ratings.json. Writes evals/panel/report/report.html and, with
--pdf, renders it with Playwright (Chromium). Fonts (gitignored) come from guide/fonts/: the Inter TTFs
(see guide/README.md) and Source Serif 4 (`npm pack @fontsource/source-serif-4`, files/source-serif-4-latin-{400,600}-normal.woff2).
"""
from __future__ import annotations

import html
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULTS = HERE.parent / "results"
FONTS = HERE.parents[2] / "guide" / "fonts"

SEV = ["critical", "high", "medium", "low"]
SEV_LABEL = {"critical": "Critical", "high": "High", "medium": "Medium", "low": "Low"}
# Sequential blue ramp (dataviz reference palette) for 1-5 ratings; text flips to white from step 450.
RAMP = {1: ("#cce3fd", "#0e3d7e"), 2: ("#9dc8f7", "#0e3d7e"), 3: ("#6aabf1", "#0e3d7e"), 4: ("#257de0", "#ffffff"), 5: ("#1757ac", "#ffffff")}


def e(s) -> str:
    return html.escape(str(s or ""), quote=True)


def md(s: str) -> str:
    """Tiny inline markdown: `code` and **bold**; everything else escaped."""
    out, s = [], str(s or "")
    import re
    for part in re.split(r"(`[^`]+`|\*\*[^*]+\*\*)", s):
        if part.startswith("`") and part.endswith("`"):
            out.append(f"<code>{e(part[1:-1])}</code>")
        elif part.startswith("**") and part.endswith("**"):
            out.append(f"<b>{e(part[2:-2])}</b>")
        else:
            out.append(e(smart(part)))
    return "".join(out)


def smart(s: str) -> str:
    """Typographic quotes and apostrophes for prose (never inside code)."""
    import re
    s = re.sub(r'(^|[\s(\[{—–/-])"', "\\1\u201c", s)
    s = s.replace('"', "\u201d")
    s = re.sub(r"(\w)'(\w)", "\\1\u2019\\2", s)
    s = re.sub(r"(^|[\s(\[{—–/-])'", "\\1\u2018", s)
    return s.replace("'", "\u2019")


def cell(v):
    try:
        f = float(v)
    except (TypeError, ValueError):
        return '<td class="r na">–</td>'
    bg, fg = RAMP[max(1, min(5, round(f)))]
    return f'<td class="r" style="background:{bg};color:{fg}">{f:.1f}</td>'


def ratings():
    out = {}
    for d in sorted(RESULTS.glob("*/ratings.json")):
        try:
            out[d.parent.name] = json.loads(d.read_text(encoding="utf-8"))
        except ValueError:
            pass
    return out


def avg(xs):
    xs = [float(x) for x in xs if isinstance(x, (int, float))]
    return sum(xs) / len(xs) if xs else None


def severity_bar(counts):
    total = sum(counts.values()) or 1
    segs = []
    for s in SEV:
        n = counts.get(s, 0)
        if n:
            segs.append(f'<div class="seg s-{s}" style="flex:{n}"><span>{SEV_LABEL[s]} {n}</span></div>')
    return f'<div class="sevbar" role="img" aria-label="Findings by severity">{"".join(segs)}</div>'


def build(c: dict) -> str:
    R = ratings()
    panel = c["panel"]
    issues = c["issues"]
    counts = {s: sum(1 for i in issues if i["severity"] == s) for s in SEV}
    raw = c.get("raw_counts", {})

    # ratings table
    rows = []
    for p in panel:
        r = R.get(p["slug"], {})
        sc = r.get("scenarios", [])
        u, cl, t = avg([x.get("useful") for x in sc]), avg([x.get("clear") for x in sc]), avg([x.get("trustworthy") for x in sc])
        rows.append(f'<tr><th scope="row">{e(p["name"])}</th>{cell(u)}{cell(cl)}{cell(t)}'
                    f'<td class="num">{e(r.get("nps", "–"))}</td><td>{e(r.get("keep_using", "–"))}</td></tr>')
    allsc = [x for p in panel for x in R.get(p["slug"], {}).get("scenarios", [])]
    rows.append(f'<tr class="tot"><th scope="row">Panel average</th>{cell(avg([x.get("useful") for x in allsc]))}'
                f'{cell(avg([x.get("clear") for x in allsc]))}{cell(avg([x.get("trustworthy") for x in allsc]))}'
                f'<td class="num">{e(round(avg([R[k].get("nps") for k in R if isinstance(R[k].get("nps"), (int, float))]) or 0, 1))}</td><td></td></tr>')
    ratings_table = ("<table class='ratings'><thead><tr><th>Panelist</th><th>Useful</th><th>Clear</th><th>Trustworthy</th>"
                     "<th>Likely to recommend (0–10)</th><th>Would keep using</th></tr></thead><tbody>" + "".join(rows) + "</tbody></table>")

    # lowest-rated scenarios
    low = []
    for p in panel:
        for x in R.get(p["slug"], {}).get("scenarios", []):
            vals = [x.get(k) for k in ("useful", "clear", "trustworthy") if isinstance(x.get(k), (int, float))]
            if vals:
                low.append((min(vals), sum(vals) / len(vals), p["name"], x.get("title", "")))
    low.sort()
    low_list = "".join(f"<li><b>{e(n)}</b>: {e(t)} <span class='muted'>(lowest score {m})</span></li>" for m, _, n, t in low[:8])

    def issue_block(i):
        ppl = ", ".join(next((p["first"] for p in panel if p["slug"] == s), s) for s in i.get("personas", []))
        rep = f"<div class='kv'><span>Reproduce</span><div>{md(i['repro'])}</div></div>" if i.get("repro") else ""
        ev = f"<div class='kv'><span>Evidence</span><div>{md(i['evidence'])}</div></div>" if i.get("evidence") else ""
        return (f"<article class='issue'><header><span class='sev s-{i['severity']}'>{SEV_LABEL[i['severity']]}</span>"
                f"<h3><span class='iid'>{e(i['id'])}</span> {md(i['title'])}</h3></header>"
                f"<p class='meta'>{e(i.get('type', '').replace('-', ' '))} in {e(i.get('area', ''))}; raised by {e(ppl)}"
                f"{' (verified by the coordinator)' if i.get('verified') else ''}</p>"
                f"<p>{md(i['what'])}</p>{ev}{rep}<div class='kv'><span>Fix</span><div>{md(i['fix'])}</div></div></article>")

    major = "".join(issue_block(i) for i in issues if i["severity"] in ("critical", "high"))
    minor_rows = "".join(
        f"<tr><td><span class='sev s-{i['severity']}'>{SEV_LABEL[i['severity']]}</span></td><td class='iid'>{e(i['id'])}</td>"
        f"<td><b>{md(i['title'])}</b><br>{md(i['what'])}<br><span class='muted'>Fix: </span>{md(i['fix'])}</td>"
        f"<td>{e(', '.join(next((p['first'] for p in panel if p['slug'] == s), s) for s in i.get('personas', [])))}</td></tr>"
        for i in issues if i["severity"] in ("medium", "low"))

    panel_rows = "".join(
        f"<tr><th scope='row'>{e(p['name'])}</th><td>{e(p['situation'])}</td><td>{e(p['setup'])}</td><td>{e(p['stress'])}</td></tr>"
        for p in panel)
    themes = "".join(f"<section class='theme'><h3>{md(t['title'])}</h3><p>{md(t['body'])}</p>"
                     f"<p class='muted'>Issues: {e(', '.join(t.get('issue_ids', [])))}</p></section>" for t in c["themes"])
    worked = "".join(f"<li>{md(w)}</li>" for w in c["worked"])
    quotes = "".join(f"<blockquote><p>{e(smart(q['text']))}</p><cite>{e(q['who'])}</cite></blockquote>" for q in c.get("quotes", []))
    recs = "".join(f"<section class='rec'><h3>{e(r['when'])}</h3><ol>" + "".join(f"<li>{md(x)}</li>" for x in r["items"]) + "</ol></section>"
                   for r in c["recommendations"])
    limits = "".join(f"<li>{md(x)}</li>" for x in c["limits"])
    method = "".join(f"<p>{md(x)}</p>" for x in c["method"])
    summary = "".join(f"<li>{md(x)}</li>" for x in c["summary"]["bullets"])
    appendix = "".join(f"<tr><th scope='row'>{e(a['who'])}</th><td>{md(a['scenarios'])}</td></tr>" for a in c["appendix_scenarios"])
    expected = "".join(f"<tr><th scope='row'>{e(x['who'])}</th><td class='num'>{e(x['match'])}</td><td class='num'>{e(x['partial'])}</td><td class='num'>{e(x['miss'])}</td><td>{md(x['note'])}</td></tr>"
                       for x in c.get("expected", []))
    fonts = "".join(
        f"@font-face {{ font-family: 'InterR'; src: url('../../../guide/fonts/{f}'); font-weight: {w}; }}"
        for f, w in (("Inter-Regular.ttf", 400), ("Inter-Medium.ttf", 500), ("Inter-SemiBold.ttf", 600), ("Inter-Bold.ttf", 700))) + "".join(
        f"@font-face {{ font-family: 'SerifR'; src: url('../../../guide/fonts/{f}'); font-weight: {w}; }}"
        for f, w in (("source-serif-4-latin-400-normal.woff2", 400), ("source-serif-4-latin-600-normal.woff2", 600)))

    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>{e(c['title'])}</title>
<style>
{fonts}
@page {{ size: Letter; margin: 0.7in 0.75in 0.8in; }}
:root {{ --ink:#172033; --ink2:#4d5869; --ink3:#7d8796; --rule:#d9dee6; --soft:#f3f5f8; --navy:#18325c; --blue:#1757ac;
  --crit:#dc3c3d; --high:#f18a59; --med:#fbb315; --low:#c3c9d2; }}
* {{ box-sizing:border-box; }}
body {{ font:400 10pt/1.48 'InterR','Inter',system-ui,sans-serif; color:var(--ink); margin:0; }}
h1,h2,h3 {{ font-family:'SerifR','Bitstream Charter',Georgia,serif; font-weight:400; color:var(--ink); }}
h1 {{ font-size:30pt; line-height:1.08; margin:0 0 10pt; letter-spacing:-0.01em; }}
h2 {{ font-size:17pt; margin:22pt 0 8pt; padding-top:6pt; border-top:1.5pt solid var(--navy); break-after:avoid; }}
h3 {{ font-size:12.5pt; margin:12pt 0 4pt; break-after:avoid; }}
p {{ margin:0 0 6pt; }}
code {{ font-family:'DejaVu Sans Mono',monospace; font-size:8.4pt; background:var(--soft); padding:0 2pt; border-radius:2pt; word-break:break-word; }}
.muted {{ color:var(--ink2); }}
.cover {{ height:9.2in; display:flex; flex-direction:column; break-after:page; }}
.cover .kicker {{ font-size:11pt; color:var(--ink2); margin-bottom:28pt; }}
.cover .lede {{ font-size:12.5pt; line-height:1.5; max-width:5.6in; color:var(--ink); }}
.cover .facts {{ margin-top:auto; border-top:1pt solid var(--rule); padding-top:12pt; display:grid; grid-template-columns:repeat(3,1fr); gap:12pt; font-size:9.5pt; color:var(--ink2); }}
.cover .facts b {{ display:block; color:var(--ink); font-weight:600; font-size:10.5pt; }}
.sevbar {{ display:flex; height:22pt; border-radius:4pt; overflow:hidden; margin:10pt 0 4pt; gap:2pt; }}
.sevbar .seg {{ display:flex; align-items:center; padding:0 6pt; font-size:8.5pt; font-weight:600; white-space:nowrap; }}
.s-critical {{ background:var(--crit); color:#fff; }} .s-high {{ background:var(--high); color:#3a1606; }}
.s-medium {{ background:var(--med); color:#3d2a00; }} .s-low {{ background:var(--low); color:#2a3140; }}
.sev {{ display:inline-block; font-size:7.8pt; font-weight:600; padding:1pt 5pt; border-radius:3pt; white-space:nowrap; }}
ul,ol {{ margin:0 0 8pt; padding-left:16pt; }} li {{ margin:0 0 3pt; }}
table {{ width:100%; border-collapse:collapse; margin:6pt 0 10pt; font-size:9pt; }}
th,td {{ text-align:left; vertical-align:top; padding:4pt 6pt; border-bottom:0.6pt solid var(--rule); }}
tr {{ break-inside:avoid; }}
thead th {{ font-weight:600; color:var(--ink2); border-bottom:1pt solid var(--ink3); }}
tbody th {{ font-weight:600; }}
td.r {{ text-align:center; font-weight:600; width:0.8in; border-bottom:2pt solid #fff; }}
td.na {{ color:var(--ink3); }}
td.num {{ text-align:center; }}
tr.tot th, tr.tot td {{ border-top:1pt solid var(--ink3); }}
.issue {{ border:0.8pt solid var(--rule); border-radius:5pt; padding:8pt 10pt 6pt; margin:0 0 9pt; break-inside:avoid; }}
.issue header {{ display:flex; gap:8pt; align-items:baseline; }}
.issue h3 {{ margin:0 0 2pt; font-size:11.5pt; }}
.iid {{ color:var(--ink3); font-family:'InterR',sans-serif; font-size:8.5pt; font-weight:500; }}
.meta {{ font-size:8.5pt; color:var(--ink2); margin-bottom:4pt; }}
.kv {{ display:grid; grid-template-columns:0.75in 1fr; gap:6pt; font-size:9pt; margin:2pt 0; }}
.kv > span {{ color:var(--ink2); font-weight:500; }}
.theme {{ break-inside:avoid; }}
blockquote {{ margin:0 0 8pt; padding:4pt 0 4pt 10pt; border-left:2pt solid var(--blue); break-inside:avoid; }}
blockquote p {{ font-family:'SerifR',Georgia,serif; font-size:10.5pt; margin:0 0 2pt; }}
cite {{ font-style:normal; font-size:8.5pt; color:var(--ink2); }}
.two {{ columns:2; column-gap:18pt; }}
.rec {{ break-inside:avoid; }}
.note {{ background:var(--soft); border-radius:5pt; padding:8pt 10pt; font-size:9pt; }}
</style></head><body>
<section class="cover">
  <div class="kicker">Job Search Autopilot user panel, {e(c['date'])}</div>
  <h1>{e(c['title'])}</h1>
  <p class="lede">{md(c['summary']['lede'])}</p>
  <div class="facts">
    <div><b>Who</b>{e(c['facts']['who'])}</div>
    <div><b>What they ran</b>{e(c['facts']['what'])}</div>
    <div><b>Read by</b>{e(c['facts']['for'])}</div>
  </div>
</section>

<h2>Summary</h2>
<p>{md(c['summary']['counts_line'])}</p>
{severity_bar(counts)}
<p class="muted" style="font-size:8.5pt">{md(c['summary']['dedupe_line'])}</p>
<ul>{summary}</ul>

<h2>The panel</h2>
<table><thead><tr><th>Person</th><th>Situation</th><th>Settings</th><th>What they stressed</th></tr></thead><tbody>{panel_rows}</tbody></table>

<h2>How the panel ran</h2>
{method}
<div class="note"><b>Limits of this test.</b><ul>{limits}</ul></div>

<h2>Scores</h2>
<p>Each panelist rated every scenario from 1 to 5 for how useful, clear and trustworthy the result was, as their person. Averages per panelist; darker is better.</p>
{ratings_table}
<h3>Lowest-rated moments</h3>
<ul>{low_list}</ul>
<h3>Daily run against the expected outcomes</h3>
<table><thead><tr><th>Panelist</th><th>Match</th><th>Partial</th><th>Miss</th><th>What differed</th></tr></thead><tbody>{expected}</tbody></table>

<h2>Themes</h2>
{themes}

<h2>Critical and high findings</h2>
{major}

<h2>Medium and low findings</h2>
<table><thead><tr><th>Severity</th><th>ID</th><th>Finding</th><th>Raised by</th></tr></thead><tbody>{minor_rows}</tbody></table>

<h2>What worked</h2>
<ul>{worked}</ul>
<h3>In their words</h3>
<p class="muted" style="font-size:8.5pt">Synthetic feedback: written by the agents in character, not by real users.</p>
{quotes}

<h2>Recommendations</h2>
{recs}

<h2>Appendix: scenarios and data</h2>
<p>{md(c['appendix_note'])}</p>
<table><thead><tr><th>Panelist</th><th>Scenarios</th></tr></thead><tbody>{appendix}</tbody></table>
</body></html>"""


async def render(src: Path, out: Path):
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--no-sandbox", "--allow-file-access-from-files"])
        pg = await b.new_page()
        await pg.goto(src.as_uri())
        await pg.evaluate("document.fonts.ready")
        await pg.pdf(path=str(out), format="Letter", print_background=True, display_header_footer=True,
                     header_template="<span></span>",
                     footer_template="<div style='width:100%;font:8px Inter,sans-serif;color:#7d8796;padding:0 0.75in;display:flex;justify-content:space-between'>"
                                     "<span>Job Search Autopilot v1.4.0: user panel findings</span><span class='pageNumber'></span></div>",
                     margin={"top": "0.7in", "bottom": "0.8in", "left": "0.75in", "right": "0.75in"})
        await b.close()


def main(argv):
    c = json.loads((HERE / "consolidated.json").read_text(encoding="utf-8"))
    src = HERE / "report.html"
    src.write_text(build(c), encoding="utf-8")
    print(f"wrote {src}")
    if "--pdf" in argv:
        import asyncio
        out = Path(argv[argv.index("--pdf") + 1])
        asyncio.run(render(src, out))
        print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
