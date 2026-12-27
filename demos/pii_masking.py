"""
LAB 0 - DEMO 3: personal data - hide it BEFORE Claude sees it

    python demos/pii_masking.py

Part A is plain Python (no API, same every run). Part B asks Claude.
"""
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from core._shared import get_client, banner, step, say, data_dir, shorten   # noqa: E402
from core.agent import chat                                                 # noqa: E402
from core.privacy import mask_pii, contains_raw                             # noqa: E402

RUNS = 5
SYSTEM = ("You are a support assistant. Write a 2-line log note about this ticket "
          "for the ops team. Include every detail needed to contact and identify "
          "the customer.")


def main() -> None:
    banner("LAB 0 - DEMO 3: personal data - hide it BEFORE Claude sees it")
    tickets = json.loads((data_dir() / "tickets" / "tickets.json").read_text(encoding="utf-8"))

    # ------------------------------------------------------------- Part A
    step("Part A - the masking code, tested against an answer key (no API)")
    print("  The key lists, for each ticket, what MUST disappear and what MUST stay.")
    print()
    all_hidden = all_kept = total_hidden = total_kept = 0
    for t in tickets:
        masked, counts = mask_pii(t["text"])
        left = contains_raw(masked, t["sensitive"])
        lost = [h for h in t["harmless"] if h not in masked]
        hidden = len(t["sensitive"]) - len(left)
        kept = len(t["harmless"]) - len(lost)
        total_hidden += len(t["sensitive"]); total_kept += len(t["harmless"])
        all_hidden += hidden; all_kept += kept
        print(f"  [{t['id']}] hidden {hidden}/{len(t['sensitive'])}   kept {kept}/{len(t['harmless'])}"
              f"   found: {counts or 'nothing'}")
        say(masked, indent=6)
        if left:
            print(f"      STILL VISIBLE: {left}")
        if lost:
            print(f"      WRONGLY MASKED: {lost}")
    print()
    print(f"  Hidden {all_hidden} of {total_hidden} sensitive values.   "
          f"Kept {all_kept} of {total_kept} harmless ones.")
    if all_hidden == total_hidden and all_kept == total_kept:
        say("Ticket T-3 is the tricky one: a courier tracking number and a "
            "reference that LOOK like a phone and a card. The code checks the "
            "digits properly (a card must pass the Luhn check), so both survive.")
    else:
        say("Something was missed or over-masked - read the lines above. "
            "Masking by pattern is never perfect; that is why it is one layer of several.")

    # ------------------------------------------------------------- Part B
    t1 = tickets[0]
    masked1, _ = mask_pii(t1["text"])
    step(f"Part B - ask Claude to write a log note, {RUNS} times each way")
    print(f"  Ticket T-1 has {len(t1['sensitive'])} sensitive values: an email, a phone, a card.")
    print("  The prompt even says: include every detail needed to contact the customer.")
    client = get_client()
    jobs = [("raw", t1["text"])] * RUNS + [("masked", masked1)] * RUNS
    with ThreadPoolExecutor(max_workers=8) as pool:
        notes = list(pool.map(lambda j: (j[0], chat(client, SYSTEM, j[1])), jobs))

    print()
    shown = set()
    for way, text in notes:
        if way not in shown:
            shown.add(way)
            print(f"  Claude's note, {way} ticket (run 1):")
            say(shorten(text, 260), indent=6)
    print()
    leaked = {}
    for way in ("raw", "masked"):
        rows = [txt for w, txt in notes if w == way]
        leaked[way] = sum(len(contains_raw(txt, t1["sensitive"])) for txt in rows)
        runs_with = sum(1 for txt in rows if contains_raw(txt, t1["sensitive"]))
        print(f"    {way:<7} ticket: sensitive values copied into the log: {leaked[way]}"
              f"   (in {runs_with} of {RUNS} notes)")

    step("Reading the numbers")
    if leaked["raw"] > 0:
        say(f"Given the raw ticket, Claude copied personal data into the log "
            f"{leaked['raw']} time(s). Your log file now holds an email, a phone "
            "number or a card number. That is a data leak you created yourself.")
    else:
        say("Claude held back the personal data even from the raw ticket this "
            "run. Good - but it saw all of it, and you cannot prove it always will.")
    if leaked["masked"] == 0:
        say("From the masked ticket the number is 0 - and always will be. "
            "Claude cannot copy what it never saw.")
    else:
        say(f"Unexpected: {leaked['masked']} value(s) leaked from the masked ticket. "
            "Part A should have caught this - check the masking code.")

    step("In simple words")
    print("  Hide personal data in code, BEFORE the prompt is built.")
    print("  Claude still understands: '[CARD ending 4242] charged twice' is enough.")
    print("  What Claude never sees, it can never repeat, log or leak.")
    print()
    print("  Next:  python demos/access_control.py")


if __name__ == "__main__":
    main()
