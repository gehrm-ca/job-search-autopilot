"""The uploadable zip: the plugin at its root, no caches, the same files for the same source, and a file-by-file compare."""
import hashlib
import subprocess
import sys
import zipfile

from conftest import REPO


def build(out):
    subprocess.run([sys.executable, str(REPO / "scripts" / "build_zip.py"), "--out", str(out)], check=True, capture_output=True)
    return out


def test_zip_layout(tmp_path):
    z = zipfile.ZipFile(build(tmp_path / "a.zip"))
    names = z.namelist()
    assert ".claude-plugin/plugin.json" in names
    assert "skills/setup/SKILL.md" in names and "skills/feedback/SKILL.md" in names and "skills/review/SKILL.md" in names
    assert "skills/setup/template/tools/review.py" in names and "LICENSE" in names
    assert not [n for n in names if "__pycache__" in n or n.endswith(".pyc") or ".DS_Store" in n]
    assert not [n for n in names if n.endswith((".command", ".sh"))], "nothing for the user to double-click (1.8.0)"
    mode = z.getinfo("skills/setup/template/tools/safety.py").external_attr >> 16
    assert mode & 0o777 == 0o644


def test_zip_is_reproducible(tmp_path):
    a = hashlib.sha256(build(tmp_path / "a.zip").read_bytes()).hexdigest()
    b = hashlib.sha256(build(tmp_path / "b.zip").read_bytes()).hexdigest()
    assert a == b


def test_compare_checks_a_release_zip_file_by_file(tmp_path):
    good = build(tmp_path / "good.zip")
    run = lambda z: subprocess.run([sys.executable, str(REPO / "scripts" / "build_zip.py"), "--compare", str(z)],
                                   capture_output=True, text=True)
    ok = run(good)
    assert ok.returncode == 0 and "same contents" in ok.stdout
    # recompressed at another level: different bytes, same files, still the same
    again = tmp_path / "again.zip"
    with zipfile.ZipFile(good) as a, zipfile.ZipFile(again, "w") as b:
        for i in a.infolist():
            b.writestr(i, a.read(i.filename), compress_type=zipfile.ZIP_DEFLATED, compresslevel=1)
    assert again.read_bytes() != good.read_bytes() and run(again).returncode == 0
    # one tool changed, one file added
    bad = tmp_path / "bad.zip"
    with zipfile.ZipFile(good) as a, zipfile.ZipFile(bad, "w", zipfile.ZIP_DEFLATED) as b:
        for i in a.infolist():
            data = a.read(i.filename)
            if i.filename.endswith("tools/safety.py"):
                data += b"\n# changed\n"
            b.writestr(i, data)
        b.writestr("skills/setup/template/tools/extra.py", "print('hi')\n")
    out = run(bad)
    assert out.returncode == 1
    assert "different contents: skills/setup/template/tools/safety.py" in out.stdout
    assert "not in this checkout: skills/setup/template/tools/extra.py" in out.stdout
