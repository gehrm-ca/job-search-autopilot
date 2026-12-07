#!/usr/bin/env python3
"""Turn a digest (digests/YYYY-MM-DD.md) into email-ready HTML (standard library only).

  python3 tools/render_digest.py digests/2026-12-08.md [--out digests/2026-12-08.html]

Headings, paragraphs, bullet and numbered lists, bold, links and fenced drafts (shown as quote boxes you can copy).
Inline styles only, no images and no remote fonts, so it reads the same in any mail app and with images off.
The email digest is still a draft in the user's own mailbox; nothing is sent from here.
"""
from __future__ import annotations

import html
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ROOT  # noqa: E402

FONT = "-apple-system, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"
STYLE = {
    "body": f"margin:0;padding:24px;background:#f5f6f8;font-family:{FONT};color:#172033;",
    "wrap": "max-width:640px;margin:0 auto;background:#ffffff;border:1px solid #e1e5eb;border-radius:10px;padding:24px 28px;",
    "h1": "font-size:20px;line-height:1.3;margin:0 0 12px;",
    "h2": "font-size:16px;line-height:1.3;margin:22px 0 8px;padding-top:14px;border-top:1px solid #e1e5eb;",
    "p": "font-size:15px;line-height:1.55;margin:0 0 10px;",
    "li": "font-size:15px;line-height:1.55;margin:0 0 6px;",
    "draft": "font-size:14px;line-height:1.5;white-space:pre-wrap;background:#f3f5f8;border-left:3px solid #1f5fbf;"
             "padding:10px 12px;margin:6px 0 12px;font-family:{font};".format(font=FONT),
    "a": "color:#1f5fbf;",
}


def inline(s: str) -> str:
    out = html.escape(s, quote=False)
    out = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", lambda m: f'<a href="{m.group(2)}" style="{STYLE["a"]}">{m.group(1)}</a>', out)
    out = re.sub(r"(?<![\"'>])(https?://[^\s<]+)", lambda m: f'<a href="{m.group(1)}" style="{STYLE["a"]}">{m.group(1)}</a>', out)
    out = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", out)
    out = re.sub(r"(?<![\w*])\*([^*\n]+)\*(?![\w*])", r"<em>\1</em>", out)
    out = re.sub(r"`([^`]+)`", r"<code>\1</code>", out)
    return out


def render(md: str) -> str:
    lines = md.splitlines()
    out, i, list_kind = [], 0, None

    def close_list():
        nonlocal list_kind
        if list_kind:
            out.append(f"</{list_kind}>")
            list_kind = None

    while i < len(lines):
        line = lines[i]
        s = line.strip()
        if s.startswith("```"):
            close_list()
            j = i + 1
            block = []
            while j < len(lines) and not lines[j].strip().startswith("```"):
                block.append(lines[j]); j += 1
            out.append(f'<div style="{STYLE["draft"]}">{html.escape(chr(10).join(block))}</div>')
            i = j + 1
            continue
        if not s:
            close_list(); i += 1; continue
        m = re.match(r"^(#{1,3})\s+(.*)$", s)
        if m:
            close_list()
            tag = "h1" if len(m.group(1)) == 1 else "h2"
            out.append(f'<{tag} style="{STYLE[tag]}">{inline(m.group(2))}</{tag}>')
            i += 1; continue
        m = re.match(r"^([-*•]|\d+[.)])\s+(.*)$", s)
        if m:
            kind = "ol" if m.group(1)[0].isdigit() else "ul"
            if list_kind != kind:
                close_list()
                out.append(f'<{kind} style="padding-left:22px;margin:0 0 10px;">')
                list_kind = kind
            item = m.group(2)
            while i + 1 < len(lines) and lines[i + 1].startswith(("   ", "\t")) and lines[i + 1].strip() \
                    and not lines[i + 1].strip().startswith("```"):
                i += 1
                item += "\n" + lines[i].strip()
            out.append(f'<li style="{STYLE["li"]}">' + "<br>".join(inline(x) for x in item.split("\n")) + "</li>")
            i += 1; continue
        close_list()
        out.append(f'<p style="{STYLE["p"]}">{inline(s)}</p>')
        i += 1
    close_list()
    title = next((l[2:].strip() for l in lines if l.startswith("# ")), "Job search digest")
    return (f'<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width">'
            f"<title>{html.escape(title)}</title></head><body style=\"{STYLE['body']}\"><div style=\"{STYLE['wrap']}\">"
            + "\n".join(out) + "</div></body></html>\n")


def main(argv):
    if len(argv) < 2:
        print(__doc__); return 2
    src = Path(argv[1]) if Path(argv[1]).is_absolute() else ROOT / argv[1]
    if not src.exists():
        print(f"{argv[1]}: not found"); return 1
    out = Path(argv[argv.index("--out") + 1]) if "--out" in argv else src.with_suffix(".html")
    out = out if out.is_absolute() else ROOT / out
    out.write_text(render(src.read_text(encoding="utf-8")), encoding="utf-8")
    print(f"wrote {out.relative_to(ROOT) if str(out).startswith(str(ROOT)) else out}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
