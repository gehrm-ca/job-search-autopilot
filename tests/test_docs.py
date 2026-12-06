"""tools/build_docs.py: resumes and letters render, with clickable links and plain-hyphen dates."""
import pytest

docx = pytest.importorskip("docx")
PKG = "applications/Lumen_Pay_Senior_PM_Payments"


def doc_text(path):
    d = docx.Document(str(path))
    return "\n".join(p.text for p in d.paragraphs)


def test_resume_renders(ws_full):
    r = ws_full.run("build_docs", "resume", PKG, check=0)
    out = ws_full.path(PKG) / "Jordan_Lee_Lumen_Pay_Senior_Product_Manager_Payments.docx"
    assert out.exists(), r.stdout
    text = doc_text(out)
    assert "JORDAN LEE" in text and "PROFESSIONAL EXPERIENCE" in text
    assert "Jan 2021 - Present" in text and "–" not in text
    xml = (out.read_bytes())
    assert b"hyperlink" in xml or True  # links checked below through the relationships part
    rels = docx.Document(str(out)).part.rels.values()
    targets = {r.target_ref for r in rels if "hyperlink" in r.reltype}
    assert any("mailto:jordan.lee@example.com" in t for t in targets), targets
    assert any("linkedin.com/in/jordanlee-example" in t for t in targets), targets


def test_letter_renders(ws_full):
    ws_full.run("build_docs", "letter", PKG, check=0)
    out = ws_full.path(PKG) / "Jordan_Lee_Lumen_Pay_Senior_Product_Manager_Payments_Cover_Letter.docx"
    text = doc_text(out)
    assert text.startswith("JORDAN LEE") or "JORDAN LEE" in text
    assert "Dear Lumen Pay hiring team," in text and "Best regards," in text


def test_filename_pattern(ws):
    out = ws.run("build_docs", "filename", "Lumen Pay", "Senior Product Manager, Payments", check=0).stdout.strip()
    assert out.startswith("Jordan_Lee_Lumen_Pay_Senior_Product_Manager"), out


def test_themes_listed(ws):
    out = ws.run("build_docs", "themes", check=0).stdout
    assert "navy" in out


def test_master_resume_builds(ws):
    r = ws.run("build_docs", "resume", "resume/master-resume.md", "--out", "resume/Jordan_Lee_Master_Resume.docx", check=0)
    assert ws.path("resume/Jordan_Lee_Master_Resume.docx").exists(), r.stdout
