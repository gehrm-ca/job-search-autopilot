#!/usr/bin/env python3
"""Render resumes and cover letters to .docx (and optionally .pdf) from plain content files.

  python3 tools/build_docs.py resume <package-dir | resume-content.md> [--out F.docx] [--pdf] [--theme T] [--font F]
  python3 tools/build_docs.py letter <package-dir | cover-letter.md>   [--out F.docx] [--pdf] [--theme T] [--font F]
  python3 tools/build_docs.py filename "<Company>" "<Role>" [--kind resume|letter]
  python3 tools/build_docs.py themes

Theme, font, page target and the filename pattern default to settings/config.json ("resume" block).
Needs python-docx (pip install python-docx). --pdf uses LibreOffice (soffice) when it is installed.

Resume content format (resume-content.md):

    # FIRST LAST
    tagline: SENIOR PRODUCT MANAGER | PAYMENTS & MARKETPLACES       (optional, rendered in caps)
    contact: City, ST | 555-555-5555 | you@email.com | linkedin.com/in/you | yourportfolio.com
    links: Portfolio: yourportfolio.com | GitHub: github.com/you      (optional second line for work links)
    footer: no                                                       (yes = "Name • page" footer)

Web addresses and emails in the contact and links lines become clickable in the .docx and PDF.

    ## PROFESSIONAL PROFILE            (any "## " line starts a section; rendered in caps with a hairline rule)
    One paragraph.

    ## CORE CAPABILITIES
    Skill • Skill • Skill               (plain paragraph; "Label | a • b" renders the label bold)

    ## PROFESSIONAL EXPERIENCE
    ### Company | Title :: Jan 2021 - Present
    meta: City, ST                     (optional gray line under a role)
    - bullet (**bold** allowed)

    ## EDUCATION
    University | Degree

Cover letter format (cover-letter.md):

    # FIRST LAST
    contact: City, ST | you@email.com | linkedin.com/in/you | yourportfolio.com
    date: auto                          (or a written date; omit for none)
    to: Hiring Team, Company            (optional lines before the body; "to:" may repeat)

    Dear Hiring Team,

    Paragraph one.

    Paragraph two.

    Best regards,
    First Last
"""
import re, subprocess, sys, unicodedata, datetime as dt
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ROOT, load_config  # noqa: E402

try:
    import docx
    from docx.shared import Pt, Inches, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement
except ImportError:
    docx = None

THEMES = {
    # name, accent (tagline, bullets), muted (contact, dates), body, rule
    "navy":    ("193449", "3B6381", "596671", "252B2F", "CBD7DE"),
    "slate":   ("1E293B", "0F766E", "64748B", "1F2937", "CBD5E1"),
    "classic": ("111111", "444444", "666666", "1A1A1A", "BBBBBB"),
    "forest":  ("1B3B2F", "2F6B4F", "5F6B66", "23302B", "C9D6CF"),
    "plum":    ("2E1F3D", "6B3F8C", "6E6478", "2A2530", "D8CFE2"),
}
BODY_PT, SMALL_PT, NAME_PT = 10, 9, 19
PAGE_W, MARGIN_TB, MARGIN_LR = 8.5, 0.62, 0.72
BOLD_RE = re.compile(r"\*\*(.+?)\*\*")
DASHES = "‐‑‒–—―−"
RANGE_DASH_RE = re.compile(rf"\s*[{DASHES}]\s*")
YEAR_DASH_RE = re.compile(rf"(?<!\d)((?:19|20)\d\d)([^\S\n]*)[{DASHES}]|[{DASHES}]([^\S\n]*)((?:19|20)\d\d)(?!\d)")


def rgb(h):
    return RGBColor(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def ascii_range(dates):
    # Plain hyphens in date ranges: some ATS imports split ranges only on "-" and drop en-dashed dates.
    return RANGE_DASH_RE.sub(" - ", dates).strip()


def ascii_year_dashes(text):
    return YEAR_DASH_RE.sub(lambda m: (m.group(1) + m.group(2) + "-") if m.group(1) else ("-" + m.group(3) + m.group(4)), text)


# ---------- filenames ----------
def _part(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    s = s.replace("&", " and ")
    s = re.sub(r"[–—\-/|:+,]", " ", s)
    s = re.sub(r"[^A-Za-z0-9 ]", "", s)
    return "_".join(s.split())


def resume_name() -> str:
    """The name at the top of the master resume ('# Jordan Lee'): file names use it, not a preferred name."""
    for cand in (ROOT / "resume" / "master-resume.md",):
        if cand.exists():
            for line in cand.read_text(encoding="utf-8").splitlines():
                if line.startswith("# "):
                    return line[2:].strip()
    return ""


def doc_filename(company, role, kind="resume", limit=70, name=""):
    cfg = load_config()
    owner = cfg.get("owner", {})
    first, last = _part(owner.get("first_name", "")), _part(owner.get("last_name", ""))
    on_resume = [w for w in re.split(r"\s+", (name or resume_name()).strip()) if w]
    if len(on_resume) >= 2:
        first, last = _part(on_resume[0].title()), _part(on_resume[-1].title())
    pattern = cfg.get("resume", {}).get("filename_pattern") or "{First}_{Last}_{Company}_{Role}"
    words = _part(role).split("_")
    suffix = "_Cover_Letter" if kind == "letter" else ""

    def render(ws):
        name = pattern.format(First=first, Last=last, Company=_part(company), Role="_".join(ws))
        name = re.sub(r"_+", "_", name).strip("_")
        return f"{name}{suffix}.docx"

    name = render(words)
    while len(name) > limit and len(words) > 2:
        words = words[:-1]
        name = render(words)
    return name


# ---------- docx helpers ----------
def _font(run, size, bold=None, color="252B2F", font=None, caps=False, italic=None):
    run.font.size = Pt(size)
    if bold is not None:
        run.font.bold = bold
    if italic is not None:
        run.font.italic = italic
    run.font.color.rgb = rgb(color)
    if font:
        run.font.name = font
        rpr = run._element.get_or_add_rPr()
        rf = rpr.find(qn("w:rFonts"))
        if rf is None:
            rf = OxmlElement("w:rFonts"); rpr.append(rf)
        for k in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
            rf.set(qn(k), font)
    if caps:
        c = OxmlElement("w:caps"); c.set(qn("w:val"), "1"); run._element.get_or_add_rPr().append(c)


def _spacing(p, before=0, after=0, line=1.08):
    pf = p.paragraph_format
    pf.space_before, pf.space_after, pf.line_spacing = Pt(before), Pt(after), line


def _rule(p, color):
    ppr = p._p.get_or_add_pPr()
    pbdr = OxmlElement("w:pBdr"); b = OxmlElement("w:bottom")
    for k, v in (("w:val", "single"), ("w:sz", "5"), ("w:space", "3"), ("w:color", color)):
        b.set(qn(k), v)
    pbdr.append(b); ppr.append(pbdr)


def _runs(p, text, size, color, font):
    pos = 0
    for m in BOLD_RE.finditer(text):
        if m.start() > pos:
            _font(p.add_run(text[pos:m.start()]), size, False, color, font)
        _font(p.add_run(m.group(1)), size, True, color, font)
        pos = m.end()
    if pos < len(text):
        _font(p.add_run(text[pos:]), size, False, color, font)


def _new_doc(font, body):
    if docx is None:
        sys.exit("python-docx is required: pip install python-docx  (add --break-system-packages if pip refuses)")
    d = docx.Document()
    sec = d.sections[0]
    sec.page_width, sec.page_height = Inches(PAGE_W), Inches(11)
    sec.top_margin = sec.bottom_margin = Inches(MARGIN_TB)
    sec.left_margin = sec.right_margin = Inches(MARGIN_LR)
    normal = d.styles["Normal"]
    normal.font.name = font; normal.font.size = Pt(BODY_PT); normal.font.color.rgb = rgb(body)
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), font)
    normal.paragraph_format.space_before = Pt(0); normal.paragraph_format.space_after = Pt(0)
    for p in list(d.paragraphs):
        p._p.getparent().remove(p._p)
    return d


URLISH_RE = re.compile(r"^(?:https?://)?(?:[\w-]+\.)+[a-z]{2,}(?:/[^\s|]*)?$", re.I)
EMAIL_RE = re.compile(r"^[\w.+-]+@[\w-]+(?:\.[\w-]+)+$")


def _link_target(token):
    t = token.strip().rstrip(".,;")
    if EMAIL_RE.match(t):
        return "mailto:" + t
    if URLISH_RE.match(t) and not re.match(r"^\d", t):
        return t if t.lower().startswith("http") else "https://" + t
    return None


def _hyperlink(p, url, text, size, color, font):
    """A clickable run that keeps the surrounding look (no blue, no underline)."""
    part = p.part
    rid = part.relate_to(url, "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink", is_external=True)
    h = OxmlElement("w:hyperlink"); h.set(qn("r:id"), rid)
    r = p.add_run(text)
    _font(r, size, False, color, font)
    h.append(r._r)
    p._p.append(h)


def _link_line(p, text, size, color, font):
    """Render 'a | b | c' with the separators spaced, and each web address or email clickable."""
    parts = [x.strip() for x in re.split(r"\s*\|\s*", text) if x.strip()]
    for i, part in enumerate(parts):
        if i:
            _font(p.add_run("  |  "), size, False, color, font)
        label, _, value = part.partition(": ") if re.match(r"^[A-Za-z][\w /&-]{1,18}: \S", part) else ("", "", part)
        if label:
            _font(p.add_run(label + ": "), size, False, color, font)
        target = _link_target(value)
        if target:
            _hyperlink(p, target, value, size, color, font)
        else:
            _font(p.add_run(value), size, False, color, font)


def _header(d, name, tagline, contact, theme, font, links=""):
    nm, acc, mut, body, rule = theme
    p = d.add_paragraph(); _spacing(p, 0, 2, 1.0)
    _font(p.add_run(name), NAME_PT, True, nm, font)
    if tagline:
        p = d.add_paragraph(); _spacing(p, 0, 4, 1.0)
        _font(p.add_run(re.sub(r"\s*\|\s*", "  |  ", tagline)), BODY_PT, True, acc, font, caps=True)
    if contact:
        p = d.add_paragraph(); _spacing(p, 0, 0, 1.0)
        _link_line(p, contact, SMALL_PT, mut, font)
    if links:
        p = d.add_paragraph(); _spacing(p, 1, 0, 1.0)
        _link_line(p, links, SMALL_PT, mut, font)


# ---------- resume ----------
def parse_resume(md):
    doc = {"name": "", "tagline": "", "contact": "", "links": "", "footer": False, "sections": []}
    cur = role = None
    for raw in md.splitlines():
        s = raw.strip()
        if not s or s.startswith("<!--"):
            continue
        if s.startswith("# ") and cur is None:
            doc["name"] = s[2:].strip(); continue
        m = re.match(r"^(tagline|contact|links|footer):\s*(.*)$", s, re.I)
        if m and cur is None:
            k, v = m.group(1).lower(), m.group(2).strip()
            doc[k] = v.lower() in ("yes", "true", "1") if k == "footer" else v
            continue
        if s.startswith("## "):
            cur = {"title": s[3:].strip(), "items": []}; doc["sections"].append(cur); role = None; continue
        if cur is None:
            raise SystemExit(f"content before the first '## ' section: {s!r}")
        if s.startswith("### "):
            head = s[4:].strip()
            left, dates = ([x.strip() for x in head.rsplit("::", 1)] if "::" in head else (head, ""))
            company, title = ([x.strip() for x in left.split("|", 1)] if "|" in left else (left, ""))
            role = {"kind": "role", "company": company, "title": title, "dates": ascii_range(dates), "meta": "", "bullets": []}
            cur["items"].append(role); continue
        m = re.match(r"^meta:\s*(.*)$", s, re.I)
        if m and role is not None:
            role["meta"] = ascii_year_dashes(m.group(1).strip()); continue
        if s.startswith(("- ", "• ", "* ")):
            b = ascii_year_dashes(s[2:].strip())
            (role["bullets"].append(b) if role is not None else cur["items"].append({"kind": "bullet", "text": b}))
            continue
        role = None
        cur["items"].append({"kind": "para", "text": ascii_year_dashes(s)})
    if not doc["name"]:
        raise SystemExit("resume content needs a '# FIRST LAST' line at the top")
    return doc


def build_resume(doc, out, theme, font):
    nm, acc, mut, body, rule = theme
    d = _new_doc(font, body)
    text_w = PAGE_W - 2 * MARGIN_LR
    _header(d, doc["name"], doc["tagline"], doc["contact"], theme, font, doc.get("links", ""))
    for s in doc["sections"]:
        p = d.add_paragraph(); _spacing(p, 12, 4, 1.0); p.paragraph_format.keep_with_next = True; _rule(p, rule)
        _font(p.add_run(s["title"]), BODY_PT, True, nm, font, caps=True)
        for it in s["items"]:
            if it["kind"] == "para":
                p = d.add_paragraph(); _spacing(p, 0, 3)
                m = re.match(r"^([A-Za-z&/ \-]{2,28})\s\|\s(.+)$", it["text"])
                if m and "•" in m.group(2):
                    _font(p.add_run(m.group(1) + "  |  "), BODY_PT, True, body, font)
                    _runs(p, m.group(2), BODY_PT, body, font)
                else:
                    _runs(p, it["text"], BODY_PT, body, font)
            elif it["kind"] == "bullet":
                _bullet(d, it["text"], acc, body, font)
            else:
                p = d.add_paragraph(); _spacing(p, 7, 2, 1.0); p.paragraph_format.keep_with_next = True
                p.paragraph_format.tab_stops.add_tab_stop(Inches(text_w), WD_TAB_ALIGNMENT.RIGHT)
                _font(p.add_run(it["company"]), BODY_PT, True, nm, font)
                if it["title"]:
                    _font(p.add_run("  |  "), BODY_PT, False, mut, font)
                    _font(p.add_run(it["title"]), BODY_PT, False, body, font)
                if it["dates"]:
                    _font(p.add_run("\t" + it["dates"]), SMALL_PT, False, mut, font)
                if it["meta"]:
                    p = d.add_paragraph(); _spacing(p, 0, 2, 1.0); p.paragraph_format.keep_with_next = True
                    _font(p.add_run(re.sub(r"\s*\|\s*", "  |  ", it["meta"])), SMALL_PT, False, mut, font)
                for b in it["bullets"]:
                    _bullet(d, b, acc, body, font)
    if doc.get("footer"):
        sec = d.sections[0]
        fp = sec.footer.paragraphs[0]; fp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        _font(fp.add_run(doc["name"].title() + "  •  "), 8, False, mut, font)
        r = fp.add_run()
        for tag, txt in (("begin", None), (None, " PAGE "), ("end", None)):
            el = OxmlElement("w:fldChar" if tag else "w:instrText")
            if tag:
                el.set(qn("w:fldCharType"), tag)
            else:
                el.set(qn("xml:space"), "preserve"); el.text = txt
            r._r.append(el)
        _font(r, 8, False, mut, font)
    d.core_properties.author = doc["name"].title(); d.core_properties.title = f"{doc['name'].title()} - Resume"
    d.core_properties.comments = ""
    d.save(out)


def _bullet(d, text, acc, body, font):
    p = d.add_paragraph(); _spacing(p, 0, 2)
    p.paragraph_format.left_indent = Inches(0.2); p.paragraph_format.first_line_indent = Inches(-0.14)
    _font(p.add_run("•  "), BODY_PT, False, acc, font)
    _runs(p, text, BODY_PT, body, font)


def resume_words(doc):
    n = len((doc.get("tagline", "") + " " + doc.get("contact", "") + " " + doc.get("links", "")).split())
    for s in doc["sections"]:
        n += len(s["title"].split())
        for it in s["items"]:
            if it["kind"] == "role":
                n += len(f"{it['company']} {it['title']} {it['meta']}".split()) + sum(len(b.split()) for b in it["bullets"])
            else:
                n += len(it["text"].split())
    return n


# ---------- letter ----------
def parse_letter(md):
    doc = {"name": "", "contact": "", "date": "", "to": [], "paras": []}
    buf, started = [], False
    for raw in md.splitlines() + [""]:
        s = raw.strip()
        if s.startswith("<!--"):
            continue
        if not started:
            if s.startswith("# "):
                doc["name"] = s[2:].strip(); continue
            m = re.match(r"^(contact|date|to):\s*(.*)$", s, re.I)
            if m:
                k, v = m.group(1).lower(), m.group(2).strip()
                if k == "to":
                    doc["to"].append(v)
                elif k == "date":
                    t = dt.date.today()
                    doc["date"] = f"{t:%B} {t.day}, {t.year}" if v.lower() == "auto" else v
                else:
                    doc["contact"] = v
                continue
            if not s:
                continue
            started = True
        if s:
            buf.append(s)
        elif buf:
            doc["paras"].append(buf); buf = []
    if not doc["name"]:
        raise SystemExit("cover letter needs a '# FIRST LAST' line at the top")
    return doc


def build_letter(doc, out, theme, font):
    nm, acc, mut, body, rule = theme
    d = _new_doc(font, body)
    d.sections[0].left_margin = d.sections[0].right_margin = Inches(1.0)
    d.sections[0].top_margin = Inches(0.8)
    _header(d, doc["name"], "", doc["contact"], theme, font)
    p = d.add_paragraph(); _spacing(p, 4, 14, 1.0); _rule(p, rule)
    for line in ([doc["date"]] if doc["date"] else []) + doc["to"]:
        p = d.add_paragraph(); _spacing(p, 0, 0, 1.1); _runs(p, line, 10.5, body, font)
    if doc["date"] or doc["to"]:
        p = d.add_paragraph(); _spacing(p, 0, 6)
    for para in doc["paras"]:
        # a paragraph keeps its internal line breaks (sign-off blocks)
        p = d.add_paragraph(); _spacing(p, 0, 9, 1.15)
        for i, line in enumerate(para):
            if i:
                p.add_run().add_break()
            _runs(p, line, 10.5, body, font)
    d.core_properties.author = doc["name"].title(); d.core_properties.title = f"{doc['name'].title()} - Cover Letter"
    d.save(out)


def to_pdf(path):
    for exe in ("soffice", "libreoffice", "/Applications/LibreOffice.app/Contents/MacOS/soffice"):
        try:
            subprocess.run([exe, "--headless", "--convert-to", "pdf", "--outdir", str(path.parent), str(path)],
                           check=True, capture_output=True, timeout=120)
            pdf = path.with_suffix(".pdf")
            if pdf.exists():
                return pdf
        except (FileNotFoundError, subprocess.CalledProcessError, subprocess.TimeoutExpired):
            continue
    print("  (PDF skipped: LibreOffice not found; the .docx is ready. Word or Pages can export a PDF.)")
    return None


def _opt(argv, flag, default=None):
    return argv[argv.index(flag) + 1] if flag in argv else default


def main(argv):
    if len(argv) < 2 or argv[1] not in ("resume", "letter", "filename", "themes"):
        print(__doc__); return 2
    cfg = load_config().get("resume", {})
    if argv[1] == "themes":
        for k, v in THEMES.items():
            print(f"{k:<8} name #{v[0]}  accent #{v[1]}")
        return 0
    if argv[1] == "filename":
        print(doc_filename(argv[2], argv[3], _opt(argv, "--kind", "resume"))); return 0
    kind, src = argv[1], Path(argv[2])
    theme = THEMES.get(_opt(argv, "--theme", cfg.get("theme", "navy")), THEMES["navy"])
    font = _opt(argv, "--font", cfg.get("font", "Calibri"))
    content = src / ("resume-content.md" if kind == "resume" else "cover-letter.md") if src.is_dir() else src
    if not content.exists():
        sys.exit(f"not found: {content}")
    out = _opt(argv, "--out")
    if out:
        out = Path(out)
    else:
        pkg = content.resolve().parent
        meta = pkg / "job.json"
        company = role = ""
        if meta.exists():
            import json
            j = json.loads(meta.read_text(encoding="utf-8"))
            company, role = j.get("company", ""), j.get("role", "")
        if not company:
            parts = pkg.name.split("_", 1)
            company, role = parts[0], (parts[1].replace("_", " ") if len(parts) > 1 else "Resume")
        if pkg == (ROOT / "resume").resolve():
            company, role = "", "Resume"
        text0 = content.read_text(encoding="utf-8")
        nm = next((l[2:].strip() for l in text0.splitlines() if l.startswith("# ")), "") if kind == "resume" else ""
        out = pkg / doc_filename(company, role, kind, name=nm)
    text = content.read_text(encoding="utf-8")
    if kind == "resume":
        doc = parse_resume(text)
        build_resume(doc, out, theme, font)
        wc = resume_words(doc)
        pages = int(cfg.get("pages", 2))
        limit = 500 if pages == 1 else 800
        warn = f"; WARNING: over {limit} words, it may not fit {pages} page(s) - cut the oldest bullets" if wc > limit else ""
        print(f"wrote {out} ({wc} words{warn})")
    else:
        doc = parse_letter(text)
        build_letter(doc, out, theme, font)
        wc = sum(len(" ".join(p).split()) for p in doc["paras"])
        print(f"wrote {out} ({wc} words)")
    if "--pdf" in argv:
        pdf = to_pdf(out)
        if pdf:
            print(f"wrote {pdf}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
