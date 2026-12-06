#!/usr/bin/env python3
"""Render an interview guide or company prep sheet (Markdown) into a clean page for phone, screen or print.

  python3 tools/build_guide.py interviews/<Company>/<date>-<round>.md [--out file.html]

Writes the .html next to the .md. Standard library only; works offline. Supports headings, paragraphs,
bullet and numbered lists, tables, block quotes, **bold**, *italic*, `code`, [links](https://...) and bare
links. Under a "## Walk-in card" heading, bullets written "- **Label:** text" become the card you read on
your phone in the minute before the call.
"""
import html, re, sys
from pathlib import Path

CSS = """
:root{color-scheme:light;--bg:#f3f5f8;--card:#fff;--ink:#172033;--mut:#566175;--line:#e1e5eb;--acc:#18325c;--tint:#edf2fa;--warn:#7a5300;--warn-bg:#fff6e0}
@media (prefers-color-scheme:dark){:root{color-scheme:dark;--bg:#0d1219;--card:#151b25;--ink:#e7ebf1;--mut:#a0a9b8;--line:#263041;--acc:#9dbcf2;--tint:#1b2330;--warn:#f3cd7a;--warn-bg:#2d2412}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;-webkit-font-smoothing:antialiased}
main{max-width:820px;margin:0 auto;padding:28px 18px 64px}
h1{font-family:Charter,"Iowan Old Style",Georgia,serif;font-weight:400;font-size:clamp(26px,4.4vw,34px);line-height:1.15;letter-spacing:-.01em;margin:0 0 8px}
.by{color:var(--mut);font-size:14px;margin:0 0 22px}
h2{font-size:18px;margin:30px 0 10px;padding-top:14px;border-top:1px solid var(--line)}
h3{font-size:15.5px;margin:18px 0 6px}
p{margin:0 0 10px}ul,ol{margin:0 0 12px;padding-left:22px}li{margin:3px 0}
a{color:var(--acc);text-underline-offset:.2em;overflow-wrap:anywhere}
code{background:var(--tint);padding:1px 5px;border-radius:4px;font-size:.92em}
blockquote{margin:10px 0;padding:10px 14px;background:var(--card);border-left:3px solid var(--acc);border-radius:0 8px 8px 0}
table{border-collapse:collapse;width:100%;font-size:14.5px;margin:8px 0 14px;display:block;overflow-x:auto}
th,td{border-bottom:1px solid var(--line);padding:7px 10px 7px 0;text-align:left;vertical-align:top}th{color:var(--mut);font-weight:600;border-bottom:1.5px solid var(--ink)}
.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px 18px;margin:8px 0 6px;box-shadow:inset 4px 0 0 var(--acc)}
.card dl{display:grid;grid-template-columns:8.5em 1fr;gap:8px 14px;margin:0}.card dt{font-weight:650;color:var(--acc)}.card dd{margin:0}
.note{background:var(--warn-bg);color:var(--warn);border-radius:8px;padding:9px 12px}
hr{border:0;border-top:1px solid var(--line);margin:22px 0}
@media (max-width:560px){.card dl{grid-template-columns:1fr;gap:2px}.card dt{margin-top:8px}}
@media print{body{background:#fff}main{max-width:none;padding:0}h2{break-after:avoid}.card{break-inside:avoid}a{color:inherit}}
"""


def inline(t: str) -> str:
    t = html.escape(t, quote=False)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    t = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r'<a href="\2">\1</a>', t)
    t = re.sub(r'(?<!["=>])(https?://[^\s<)]+)', r'<a href="\1">\1</a>', t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<![*\w])\*(?!\s)(.+?)(?<!\s)\*(?!\w)", r"<em>\1</em>", t)
    return t


def table(rows):
    cells = [[c.strip() for c in r.strip().strip("|").split("|")] for r in rows]
    head, body = cells[0], [r for r in cells[1:] if not all(re.fullmatch(r":?-{2,}:?", c) for c in r)]
    out = ["<table><thead><tr>" + "".join(f"<th>{inline(c)}</th>" for c in head) + "</tr></thead><tbody>"]
    out += ["<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in body]
    return "".join(out) + "</tbody></table>"


def render(md: str) -> tuple[str, str]:
    lines = md.splitlines()
    out, title, i, section = [], "Interview guide", 0, ""
    para, items, kind, quote, card = [], [], None, [], []

    def flush():
        nonlocal para, items, kind, quote
        if para:
            out.append(f"<p>{inline(' '.join(para))}</p>"); para = []
        if items:
            tag = "ol" if kind == "ol" else "ul"

            def li(x):
                main, *subs = x.split("\n- ")
                sub = ("<ul>" + "".join(f"<li>{inline(y)}</li>" for y in subs) + "</ul>") if subs else ""
                return f"<li>{inline(main)}{sub}</li>"
            out.append(f"<{tag}>" + "".join(li(x) for x in items) + f"</{tag}>"); items = []; kind = None
        if quote:
            out.append(f"<blockquote>{inline(' '.join(quote))}</blockquote>"); quote = []

    def flush_card():
        nonlocal card
        if card:
            out.append('<div class="card"><dl>' + "".join(f"<dt>{inline(k)}</dt><dd>{inline(v)}</dd>" for k, v in card) + "</dl></div>")
            card = []

    first_para_done = False
    while i < len(lines):
        line = lines[i].rstrip()
        s = line.strip()
        if s.startswith("<!--"):
            i += 1; continue
        if s.startswith("# ") and title == "Interview guide":
            flush(); title = s[2:].strip(); out.append(f"<h1>{inline(title)}</h1>"); i += 1
            # the first paragraph after the title is the byline
            while i < len(lines) and not lines[i].strip():
                i += 1
            if i < len(lines) and not lines[i].lstrip().startswith(("#", "-", "|", ">")):
                by = []
                while i < len(lines) and lines[i].strip():
                    by.append(lines[i].strip()); i += 1
                out.append(f'<p class="by">{inline(" ".join(by))}</p>')
            continue
        if s.startswith("## "):
            flush(); flush_card(); section = s[3:].strip().lower(); out.append(f"<h2>{inline(s[3:].strip())}</h2>"); i += 1; continue
        if s.startswith("### "):
            flush(); flush_card(); out.append(f"<h3>{inline(s[4:].strip())}</h3>"); i += 1; continue
        if s in ("---", "***"):
            flush(); flush_card(); out.append("<hr>"); i += 1; continue
        if section.startswith("walk-in card"):
            m = re.match(r"^[-*]\s+\*\*(.+?):?\*\*:?\s*(.*)$", s)
            if m:
                flush(); card.append((m.group(1).rstrip(":"), m.group(2))); i += 1; continue
        if s.startswith("|"):
            flush(); flush_card(); rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append(lines[i]); i += 1
            out.append(table(rows)); continue
        if not s:
            flush(); i += 1; continue
        m = re.match(r"^[-*]\s+(.*)$", s)
        if m and items and line.startswith(("  ", "\t")):
            items[-1] += "\n- " + m.group(1); i += 1; continue
        if m:
            if para or quote or kind == "ol":
                flush()
            kind = "ul"; items.append(m.group(1)); i += 1; continue
        m = re.match(r"^\d+[.)]\s+(.*)$", s)
        if m:
            if para or quote or kind == "ul":
                flush()
            kind = "ol"; items.append(m.group(1)); i += 1; continue
        if s.startswith(">"):
            if para or items:
                flush()
            quote.append(s.lstrip("> ")); i += 1; continue
        if items and line.startswith(("  ", "\t")):
            items[-1] += " " + s; i += 1; continue
        if items:
            flush()
        para.append(s); i += 1
    flush(); flush_card()
    return title, "\n".join(out)


def main(argv):
    if len(argv) < 2:
        print(__doc__); return 2
    src = Path(argv[1])
    if not src.exists():
        sys.exit(f"not found: {src}")
    out = Path(argv[argv.index("--out") + 1]) if "--out" in argv else src.with_suffix(".html")
    title, body = render(src.read_text(encoding="utf-8"))
    page = (f'<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width, initial-scale=1">'
            f"<title>{html.escape(title)}</title><style>{CSS}</style></head><body><main>\n{body}\n</main></body></html>\n")
    out.write_text(page, encoding="utf-8")
    print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
