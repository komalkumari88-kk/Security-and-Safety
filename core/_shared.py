"""
Shared plumbing: the .env loader, paths, the API client, and printing helpers.
"""

import os
import shutil
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ENV_FILE = ROOT / ".env"


def load_env(path=ENV_FILE):
    """Read KEY=value lines from .env. Nothing does this for you."""
    if not path.exists():
        return False
    for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key, value = key.strip(), value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value
    return True


ENV_LOADED = load_env()

# Pinned exactly. Checked against platform.claude.com on 24 September 2026.
MODEL = "claude-sonnet-5"
FAST_MODEL = "claude-haiku-4-5-20251001"


# --------------------------------------------------------------------- paths
def project_root() -> Path:
    return ROOT


def data_dir() -> Path:
    return ROOT / "data"


def seed_dir() -> Path:
    return ROOT / "data_seed"


def ensure_data() -> Path:
    if not (data_dir() / "orders.json").exists():
        raise SystemExit(
            "data/ does not exist yet.\n"
            "Run this first, from the project root:\n\n"
            "    python reset_data.py\n"
        )
    return data_dir()


# --------------------------------------------------------------------- client
def get_client():
    """The Anthropic client. There is no offline or simulated mode for the live demos."""
    try:
        import anthropic
    except ImportError:
        raise SystemExit(
            "The 'anthropic' package is not installed.\n"
            "  Activate the environment, then:  uv pip install anthropic"
        )
    if not os.environ.get("ANTHROPIC_API_KEY"):
        found = "found" if ENV_FILE.exists() else "NOT found"
        raise SystemExit(
            "ANTHROPIC_API_KEY is not set.\n"
            f"  looked for a .env at: {ENV_FILE}  ({found})\n"
            "  The line must read exactly:  ANTHROPIC_API_KEY=sk-ant-...\n"
            "  - no spaces around the =, no quotes\n"
            "  - the file must be named .env, not .env.txt"
        )
    return anthropic.Anthropic()


# --------------------------------------------------------------------- printing
def banner(title: str) -> None:
    print()
    print("=" * 70)
    print(f" {title}")
    print("=" * 70)


def step(text: str) -> None:
    print(f"\n--- {text}")


def say(text: str, indent: int = 2, width: int = 74) -> None:
    """Print a paragraph, wrapped on word boundaries."""
    pad = " " * indent
    print(textwrap.fill(" ".join(str(text).split()), width,
                        initial_indent=pad, subsequent_indent=pad))


def shorten(text: str, width: int) -> str:
    """Cut at a WORD boundary, never mid-word."""
    return textwrap.shorten(" ".join(str(text).split()), width=width, placeholder=" ...")


def inr(n) -> str:
    """Indian digit grouping: 340000 -> 3,40,000."""
    n = int(round(n))
    sign, s = ("-" if n < 0 else ""), str(abs(n))
    if len(s) <= 3:
        return sign + s
    head, tail = s[:-3], s[-3:]
    parts = []
    while len(head) > 2:
        parts.insert(0, head[-2:])
        head = head[:-2]
    if head:
        parts.insert(0, head)
    return sign + ",".join(parts + [tail])
