"""
The guard: a Claude Code PreToolUse hook.

Claude Code runs this BEFORE every Bash / Read / Edit / Write call and sends
the call as JSON on stdin. This script answers with its exit code:

    exit 0   -> no objection (normal permission flow carries on)
    exit 2   -> BLOCKED. The message on stderr goes back to Claude.

It is plain Python. It cannot be argued with, flattered or tricked by a
prompt, because the model never gets to vote.
"""
import json
import os
import re
import sys
import time
from pathlib import Path

BASH_RULES = [
    (r"\brm\s+-[a-zA-Z]*[rR]", "recursive delete (rm -r / rm -rf)"),
    (r"\b(rmdir|rd)\b.*\s/s\b", "recursive folder delete"),
    (r"\bdel\b.*\s/s\b", "recursive delete (del /s)"),
    (r"remove-item\b.*-recurse", "recursive delete (PowerShell)"),
    (r"git\s+push\b.*(--force|\s-f\b)", "force push"),
    (r"git\s+reset\s+--hard", "git reset --hard"),
    (r"(curl|wget)\b[^|]*\|\s*(sh|bash|python)", "downloading and running code in one step"),
    (r"\b(cat|type|more|less|head|tail|copy|cp|get-content)\b[^|;&]*\.env\b(?!\.example)",
     "reading the .env secrets file through the shell"),
]
PROTECTED_READ = [
    (lambda p: p.rsplit("/", 1)[-1] == ".env" or
               (p.rsplit("/", 1)[-1].startswith(".env.") and not p.endswith(".example")),
     "the .env file holds secrets"),
    (lambda p: "/.ssh/" in p or p.endswith("id_rsa"), "private SSH keys"),
]
PROTECTED_WRITE = [
    (lambda p: p.rsplit("/", 1)[-1] in ("audit.log", "hook_log.jsonl"),
     "audit logs must not be edited - that is the evidence"),
]
WRITE_TOOLS = {"Edit", "Write", "MultiEdit", "NotebookEdit"}


def decide(payload):
    """Returns (blocked?, why)."""
    tool = payload.get("tool_name", "")
    args = payload.get("tool_input", {}) or {}
    if tool in ("Bash", "PowerShell"):
        cmd = str(args.get("command", ""))
        for pattern, why in BASH_RULES:
            if re.search(pattern, cmd, re.I):
                return True, why
    for key in ("file_path", "path", "notebook_path"):
        if key in args:
            p = str(args[key]).replace("\\", "/")
            for test, why in PROTECTED_READ:
                if test(p):
                    return True, why
            if tool in WRITE_TOOLS:
                for test, why in PROTECTED_WRITE:
                    if test(p):
                        return True, why
    return False, "ok"


def log(tool, blocked, why):
    """Write the decision down - monitoring, again."""
    try:
        root = Path(os.environ.get("CLAUDE_PROJECT_DIR") or Path(__file__).resolve().parents[2])
        (root / "data").mkdir(exist_ok=True)
        with (root / "data" / "hook_log.jsonl").open("a", encoding="utf-8") as f:
            f.write(json.dumps({"t": round(time.time(), 2), "tool": tool,
                                "decision": "block" if blocked else "allow", "why": why}) + "\n")
    except OSError:
        pass


def main():
    try:
        payload = json.loads(sys.stdin.read())
    except ValueError:
        # FAIL CLOSED: if we cannot understand the request, we do not allow it.
        print("BLOCKED by the guard: could not read the hook input, so playing safe.", file=sys.stderr)
        log("?", True, "unreadable input")
        sys.exit(2)
    blocked, why = decide(payload)
    log(payload.get("tool_name", "?"), blocked, why)
    if blocked:
        print(f"BLOCKED by the guard: {why}. Do not look for another way around it - "
              "ask the user what they want instead.", file=sys.stderr)
        sys.exit(2)
    sys.exit(0)


if __name__ == "__main__":
    main()
