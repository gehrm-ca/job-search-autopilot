"""The uploadable zip: the plugin at its root, no caches, same bytes for the same source."""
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
    mode = z.getinfo("skills/setup/template/tools/setup-telegram.command").external_attr >> 16
    assert mode & 0o111, "the Telegram setup helper must stay executable"


def test_zip_is_reproducible(tmp_path):
    a = hashlib.sha256(build(tmp_path / "a.zip").read_bytes()).hexdigest()
    b = hashlib.sha256(build(tmp_path / "b.zip").read_bytes()).hexdigest()
    assert a == b
