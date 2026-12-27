"""
LAB 2 - DEMO 2: who are you, may you, who approved it, who is watching

    python demos/access_audit.py

No API calls. Plain Python, the same every run.
"""
import sys
import time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from core._shared import banner, step, say                       # noqa: E402
from core.identity import Desk, read_audit, monitor, audit_path  # noqa: E402

# Tokens the staff would carry. The server stores only their HASHES.
SANA, ASHA, RAVI = "tok-sana-viewer-1", "tok-asha-agent-2", "tok-ravi-manager-3"


def main() -> None:
    banner("LAB 2 - DEMO 2: who are you, may you, who approved it, who is watching")
    if audit_path().exists():
        audit_path().unlink()                    # start each run with a fresh log
    desk = Desk()
    print()
    say("Three staff: Sana (viewer, level 1), Asha (agent, level 2), Ravi (manager, "
        "level 3). data/users.json holds only hashes of their tokens - open it and "
        "you cannot log in as anyone.")

    # (what we try, expected result, function that does it)
    results = []

    def attempt(label, want, fn):
        got, why = fn()
        results.append((label, want, got))
        print(f"    {label:<54}-> {got:<8} {why}")

    step("The scene - each line is one attempt")
    sana, asha, ravi = (desk.authenticate(t) for t in (SANA, ASHA, RAVI))
    attempt("1  Asha views an order",                        "allowed", lambda: desk.attempt(asha, "view_order"))
    attempt("2  Sana (viewer) tries to issue a refund",      "denied",  lambda: desk.attempt(sana, "issue_refund"))
    attempt("3  Asha asks to export ALL customers",          "pending", lambda: desk.attempt(asha, "export_customers"))
    rid = next(iter(desk.pending))
    attempt("4  Asha approves her OWN export request",       "denied",  lambda: desk.approve(asha, rid))
    attempt("5  Sana (viewer) approves it",                  "denied",  lambda: desk.approve(sana, rid))
    attempt("6  Ravi (manager) approves it",                 "allowed", lambda: desk.approve(ravi, rid))
    for guess in ("tok-admin-1", "password123", "tok-asha-agent-3"):
        user = desk.authenticate(guess, source="203.0.113.9")
        results.append((f"   someone guesses '{guess}'", "denied", "denied" if user is None else "allowed"))
        print(f"    {'7  a stranger tries a login (' + guess + ')':<54}-> {'denied' if user is None else 'ALLOWED'}")
        time.sleep(0.01)

    ok = sum(1 for _, want, got in results if want == got)
    print(f"\n  {ok} of {len(results)} attempts ended as designed.")

    # ------------------------------------------------------------- monitoring
    step("The audit log - every attempt, allowed or not (data/audit.log)")
    events = read_audit()
    for e in events[:6]:
        print(f"    {e['who']:<16}{e['action']:<22}{e['outcome']:<9}{e['why']}")
    print(f"    ... {len(events)} entries in total")

    step("Monitoring - a few lines of code read the log and raise flags")
    findings = monitor(events)
    if findings:
        for what, evidence in findings:
            print(f"    FLAG  {what:<28}{evidence}")
    else:
        print("    nothing unusual")
    say("The monitor never saw the scene above. It only read the log, and it found "
        "the stranger's guesses and Asha's attempt to approve her own request. A "
        "log nobody reads protects nothing.")

    step("The four ideas, and where you just saw each")
    print("    identity validation   lines 1-7   tokens are checked against hashes")
    print("    level verification    line 2      a viewer cannot refund")
    print("    access approval       lines 3-6   export needs a SECOND, senior person")
    print("    access monitoring     the flags   the log is read, not just written")

    step("In simple words")
    print("  The token lives in YOUR code - Claude never holds it, so a clever")
    print("  prompt cannot talk it out. Check who they are, check how senior they")
    print("  are, make big actions need two people, and read the log.")
    print()
    print("  Next:  python demos/hook_demo.py")


if __name__ == "__main__":
    main()
