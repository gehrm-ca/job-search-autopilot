"""Shared fixtures: a job-search folder for the made-up test person, built from the plugin's template."""
import json
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
FIX = REPO / "tests" / "fixtures"
PLUGIN = REPO / "plugins" / "job-search-autopilot"
sys.path.insert(0, str(REPO / "scripts"))

import make_sandbox  # noqa: E402


class WS:
    """A sandbox job-search folder plus a helper to run its tools the way Claude does."""

    def __init__(self, root: Path):
        self.root = root

    def run(self, tool, *args, check=None, stdin=None):
        p = subprocess.run([sys.executable, f"tools/{tool}.py", *map(str, args)], cwd=self.root,
                           capture_output=True, text=True, input=stdin, timeout=120)
        if check is not None:
            assert p.returncode == check, f"{tool} {args} exited {p.returncode}\n{p.stdout}\n{p.stderr}"
        return p

    def path(self, rel):
        return self.root / rel

    def config(self):
        return json.loads((self.root / "settings" / "config.json").read_text())

    def set_config(self, **patch):
        cfg = self.config()
        make_sandbox.merge(cfg, patch)
        (self.root / "settings" / "config.json").write_text(json.dumps(cfg, indent=2))


@pytest.fixture
def ws(tmp_path):
    return WS(make_sandbox.make(tmp_path / "Job Search"))


@pytest.fixture
def ws_full(tmp_path):
    return WS(make_sandbox.make(tmp_path / "Job Search", postings=True, packages=True))


@pytest.fixture
def blank_ws(tmp_path):
    """The bare template, as setup copies it before the interview."""
    import shutil
    dest = tmp_path / "Fresh"
    shutil.copytree(PLUGIN / "skills" / "setup" / "template", dest)
    return WS(dest)
