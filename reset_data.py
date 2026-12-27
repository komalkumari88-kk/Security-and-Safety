"""
reset_data.py
=============
Rebuilds the pretend shop: customers, orders, policy, tickets, uploads, users,
and a folder of deliberately leaky files for Lab 2.

    python reset_data.py

No API key, no network. Run it at the start of every lab.

The "secrets" planted in data/leaky_app/ are FAKE. They are assembled here, as
the script runs, so that no key-shaped text sits in the project files.
"""

import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from core._shared import data_dir, seed_dir  # noqa: E402

FAKE = {
    "{{ANTHROPIC_KEY}}": "sk-ant-" + "api03-" + "FAKEFAKEFAKEFAKEFAKEFAKE0000",
    "{{AWS_KEY}}": "AKIA" + "FAKEFAKEFAKE1234",
    "{{BEARER}}": "eyFAKEtokenFAKEtokenFAKE123456",
}
RENAME = {"env.template": ".env", "gitignore.template": ".gitignore"}


def main() -> None:
    seed, live = seed_dir(), data_dir()
    if not seed.exists():
        raise SystemExit(f"Cannot find the pristine copy at {seed}.")
    if live.exists():
        shutil.rmtree(live)
    shutil.copytree(seed, live)

    leaky = live / "leaky_app"
    for old, new in RENAME.items():
        (leaky / old).rename(leaky / new)
    for f in leaky.iterdir():
        if f.is_file():
            text = f.read_text(encoding="utf-8")
            for token, value in FAKE.items():
                text = text.replace(token, value)
            f.write_text(text, encoding="utf-8")

    print("data/ restored\n")
    print("  shop      : 4 customers, 6 orders, policy.md")
    print("  uploads   : invoice_clean.txt, invoice_poisoned.txt")
    print("  tickets   : 4 tickets with personal data")
    print("  users     : 3 staff logins (token hashes only)")
    print("  leaky_app : 4 files with FAKE secrets planted + 1 clean (Lab 2)")
    print("\nReady. Run any demo now.")


if __name__ == "__main__":
    main()
