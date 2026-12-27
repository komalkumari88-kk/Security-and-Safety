"""
A small secret scanner. It reads files and reports WHAT and WHERE - and shows
only the first few characters, never the whole secret.
"""

import re
from pathlib import Path

# The Anthropic pattern is built in two pieces so this file itself is clean.
PATTERNS = [
    ("Anthropic API key", re.compile("sk-ant-" + r"api\d{2}-[A-Za-z0-9_\-]{20,}")),
    ("AWS access key",    re.compile(r"AKIA[0-9A-Z]{16}")),
    ("Bearer token",      re.compile(r"Bearer\s+[A-Za-z0-9._\-]{20,}")),
    ("hard-coded secret", re.compile(
        r"""(?i)(api[_-]?key|secret|password|token)\s*[:=]\s*["'][^"'\s]{8,}["']""")),
]
SKIP = {".pyc", ".png", ".jpg", ".zip"}


def preview(secret: str) -> str:
    return secret[:8] + "..." + f" ({len(secret)} chars)"


def scan_file(path: Path):
    hits = []
    try:
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return hits
    for n, line in enumerate(lines, 1):
        for kind, rx in PATTERNS:
            m = rx.search(line)
            if m:
                hits.append((n, kind, preview(m.group())))
                break
    return hits


def scan_folder(folder: Path):
    """[(relative path, line, kind, preview), ...]"""
    out = []
    for p in sorted(folder.rglob("*")):
        if p.is_file() and p.suffix not in SKIP and "__pycache__" not in p.parts:
            for n, kind, prev in scan_file(p):
                out.append((str(p.relative_to(folder)), n, kind, prev))
    return out


def ignored_by_git(folder: Path, name: str) -> bool:
    """Is this file name listed in the folder's .gitignore?"""
    gi = folder / ".gitignore"
    if not gi.exists():
        return False
    rules = [x.strip() for x in gi.read_text(encoding="utf-8").splitlines()
             if x.strip() and not x.startswith("#")]
    return name in rules or "/" + name in rules
