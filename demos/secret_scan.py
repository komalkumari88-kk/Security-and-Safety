"""
LAB 2 - DEMO 1: secrets - find them, keep them out, and rotate them

    python demos/secret_scan.py

No API calls. Everything here is plain Python, and the same every run.
"""
import os
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from core._shared import banner, step, say, data_dir, project_root, ENV_FILE   # noqa: E402
from core.scan import scan_folder, scan_file, ignored_by_git                   # noqa: E402


def get_key(env="dev"):
    """The careful way: the key comes from the ENVIRONMENT, one per environment,
    and an error never prints the value."""
    name = f"ANTHROPIC_API_KEY_{env.upper()}"
    value = os.environ.get(name)
    if not value:
        raise RuntimeError(f"{name} is not set. Add it to this machine's environment "
                           "(or your secret manager). It is not in the code on purpose.")
    return value


def redact(text, secret):
    """Never log a key. If one must appear in a message, show only the end."""
    return text.replace(secret, "..." + secret[-4:]) if secret else text


def main() -> None:
    banner("LAB 2 - DEMO 1: secrets - find them, keep them out, rotate them")
    app = data_dir() / "leaky_app"
    if not app.exists():
        raise SystemExit("Run  python reset_data.py  first.")

    # ------------------------------------------------------------- Part A
    step("Part A - scan a careless project (data/leaky_app/). The keys are FAKE.")
    hits = scan_folder(app)
    print(f"    {'file':<14}{'line':>5}  {'what':<20}{'preview (never the whole secret)'}")
    print("    " + "-" * 70)
    for f, n, kind, prev in hits:
        print(f"    {f:<14}{n:>5}  {kind:<20}{prev}")
    files = sorted({h[0] for h in hits})
    print(f"\n  {len(hits)} secrets in {len(files)} files: {', '.join(files)}.")
    print(f"  Clean file check: clean_app.py has {len(scan_file(app / 'clean_app.py'))} secrets.")

    in_ignore = ignored_by_git(app, ".env")
    print()
    if (app / ".env").exists() and not in_ignore:
        say("The project has a .env file, and its .gitignore does NOT list it. "
            "The next 'git add .' would commit the keys. Add  .env  to .gitignore.")
    else:
        say(".env is listed in .gitignore - good.")
    say("Look at app.log: a debug line printed the request headers, and the key "
        "went into the log. Logs get copied, emailed and uploaded. Never log a "
        "key; use a redact() helper on anything you print.")

    # ------------------------------------------------------------- self check
    print()
    mine = project_root()
    own = [h for h in scan_folder(mine / "core") + scan_folder(mine / "demos")]
    print(f"  Self-check - this lab's own code: {len(own)} secrets found.")
    if ENV_FILE.exists():
        mine_ignored = ignored_by_git(mine, ".env")
        print(f"  Your real .env exists and is "
              f"{'listed in' if mine_ignored else 'NOT listed in'} this project's .gitignore.")
        if not mine_ignored:
            print("  >>> Add  .env  to .gitignore before you ever run git init here.")

    # ------------------------------------------------------------- Part B
    step("Part B - where a key should live")
    rows = [
        ("in the code",             "anyone who sees the code has the key", "never"),
        ("a .env file",             "safe while it stays off git and off zips", "development"),
        ("an environment variable", "set on the server, not in any file you ship", "production"),
        ("a secret manager",        "central, audited, easy to rotate", "production (best)"),
    ]
    print(f"    {'where':<26}{'the catch':<44}use for")
    print("    " + "-" * 82)
    for w, c, u in rows:
        print(f"    {w:<26}{c:<44}{u}")

    step("Part B2 - one key per environment")
    os.environ["ANTHROPIC_API_KEY_DEV"] = "sk-dev-FAKE-demo-value-1234"
    os.environ.pop("ANTHROPIC_API_KEY_PROD", None)
    for env in ("dev", "prod"):
        try:
            k = get_key(env)
            print(f"    {env:<5} -> found a key, shown only as {redact('key is ' + k, k)}")
        except RuntimeError as e:
            print(f"    {env:<5} -> {e}")
    say("A leaked dev key must not open production. Separate keys also mean you can "
        "see, limit and revoke each one on its own.")

    step("Part C - a key leaked. What now?")
    for i, line in enumerate([
        "REVOKE the old key first - assume it is already copied.",
        "Create a new key (a different one for each environment).",
        "Put it in the environment / secret manager - never in code.",
        "Redeploy so every server picks it up.",
        "Read the usage and logs for the leak window: anything you do not recognise?",
        "Find HOW it leaked (log? commit? screenshot?) and fix that.",
    ], 1):
        print(f"    {i}. {line}")

    step("In simple words")
    print("  A key is a house key. It does not go in the code, the log or the chat.")
    print("  Find leaks with a scanner, keep keys in the environment, and when one")
    print("  leaks - revoke first, ask questions second.")
    print()
    print("  Next:  python demos/access_audit.py")


if __name__ == "__main__":
    main()
