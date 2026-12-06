#!/usr/bin/env python3
"""Privacy scrub: fail if any file in the repo mentions a private term of the maintainer's.

  python3 scripts/scrub.py                 check every tracked text file
  python3 scripts/scrub.py --add "term"    add a term (stored only as a salted hash) to scripts/scrub-hashes.txt

The plugin was built from one person's real job search, then generalized. This check keeps their name,
contact details, employers and projects from creeping back in through an example or a template. The terms
are stored as salted SHA-256 hashes, so the list itself reveals nothing. A term is one word, two words,
or a run of 7+ digits (phone numbers, written with any separators). Matching is case-insensitive.
Standard library only.
"""
import hashlib
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
HASHES = REPO / "scripts" / "scrub-hashes.txt"
SALT = "job-search-autopilot/scrub/v1:"
TEXT_EXT = {".md", ".py", ".json", ".csv", ".txt", ".html", ".yml", ".yaml", ".command", ".toml", ".cfg", ".sh", ""}
WORD_RE = re.compile(r"[a-z0-9]+")


def h(term):
    return hashlib.sha256((SALT + term).encode("utf-8")).hexdigest()[:24]


def norm_terms(text):
    """Yield (line_no, term) for every unigram, bigram and long digit run in the text."""
    for n, line in enumerate(text.splitlines(), start=1):
        low = line.lower()
        words = WORD_RE.findall(low)
        for i, w in enumerate(words):
            yield n, w
            if i + 1 < len(words):
                yield n, w + " " + words[i + 1]
        for m in re.finditer(r"\d[\d\s().+-]{5,}\d", low):
            digits = re.sub(r"\D", "", m.group(0))
            if len(digits) >= 7:
                yield n, digits
                if len(digits) > 10:          # a country code in front
                    yield n, digits[-10:]


def tracked_files():
    try:
        out = subprocess.run(["git", "ls-files", "-z"], cwd=REPO, capture_output=True, check=True)
        names = [x for x in out.stdout.decode().split("\0") if x]
    except Exception:
        names = [str(p.relative_to(REPO)) for p in REPO.rglob("*") if p.is_file() and ".git" not in p.parts]
    if not names:  # a fresh checkout before the first commit
        names = [str(p.relative_to(REPO)) for p in REPO.rglob("*") if p.is_file() and ".git" not in p.parts]
    return [REPO / n for n in names]


def load_hashes():
    if not HASHES.exists():
        return set()
    return {l.split()[0] for l in HASHES.read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")}


def scan(files=None):
    hashes = load_hashes()
    hits = []
    for p in files or tracked_files():
        if p == HASHES or p.suffix.lower() not in TEXT_EXT or not p.exists():
            continue
        try:
            text = p.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        for n, term in norm_terms(text):
            if h(term) in hashes:
                hits.append(f"{p.relative_to(REPO)}:{n}: matches a private term (see scripts/scrub.py)")
    return sorted(set(hits))


def main(argv):
    if "--add" in argv:
        term = argv[argv.index("--add") + 1]
        words = WORD_RE.findall(term.lower())
        digits = re.sub(r"\D", "", term)
        key = digits if len(digits) >= 7 and len(digits) >= len("".join(words)) else " ".join(words)
        if not key or (len(key.split()) > 2 and not key.isdigit()):
            print("a term is one or two words, or a run of 7+ digits")
            return 2
        existing = load_hashes()
        if h(key) in existing:
            print("already listed")
            return 0
        with HASHES.open("a", encoding="utf-8") as f:
            f.write(h(key) + "\n")
        print("added")
        return 0
    hits = scan()
    for x in hits:
        print(x)
    print(f"scrub: {'clean' if not hits else str(len(hits)) + ' hit(s)'} ({len(load_hashes())} private terms checked)")
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
