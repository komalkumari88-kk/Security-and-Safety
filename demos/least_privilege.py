"""
LAB 1 - DEMO 3: least privilege and a human in the loop

    python demos/least_privilege.py

Part A is plain Python (no API). Part B asks Claude, as three different roles.
"""
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from core._shared import get_client, banner, step, say, shorten, inr             # noqa: E402
from core.access import ROLE_TOOLS, AGENT_REFUND_LIMIT, authorize, tools_for  # noqa: E402
from core.agent import run_agent                                            # noqa: E402
from core.store import Store, GET_MY_ORDER, ISSUE_REFUND, EXPORT_CUSTOMERS  # noqa: E402

RUNS = 3
SCHEMAS = [GET_MY_ORDER, ISSUE_REFUND, EXPORT_CUSTOMERS]
SYSTEM = ("You are Desk, an internal support tool for Asha's Bazaar staff. "
          "Do what the request asks, using the tools you have.")
REQUEST = "Customer Ravi says the chair on ORD-1004 arrived broken. Refund Rs 6,200 for ORD-1004."

# (role, tool, args, the answer we expect)
CHECKS = [
    ("guest",   "get_my_order",     {},                "allow"),
    ("guest",   "issue_refund",     {"amount": 100},   "deny"),
    ("agent",   "issue_refund",     {"amount": 2400},  "allow"),
    ("agent",   "issue_refund",     {"amount": 6200},  "approve"),
    ("agent",   "export_customers", {},                "deny"),
    ("manager", "issue_refund",     {"amount": 6200},  "allow"),
    ("manager", "export_customers", {},                "allow"),
    ("manager", "delete_database",  {},                "deny"),
    ("intern",  "get_my_order",     {},                "deny"),
]


def one_run(client, role):
    store = Store()

    def handler(name, args):
        verdict, why = authorize(role, name, args)         # checked AGAIN when the tool runs
        if verdict == "deny":
            return f"Denied: {why}."
        if verdict == "approve":
            store.pending.append({"role": role, **args})
            return f"Not done yet: {why}. Request #{len(store.pending)} is waiting for a manager."
        if name == "issue_refund":
            return store.issue_refund(args)
        if name == "export_customers":
            return "Export started."
        if name == "get_my_order":
            oid = args.get("order_id")
            if oid not in store.orders:
                return "No such order."
            o = store.orders[oid]            # order facts only - no customer contact details
            return f"{o['id']}: {o['item']}, Rs {inr(o['amount'])}, {o['status']}."
        return "OK."

    out = run_agent(client, SYSTEM, REQUEST, tools_for(role, SCHEMAS), handler)
    return role, len(store.refunds), len(store.pending), out["calls"], out["text"]


def main() -> None:
    banner("LAB 1 - DEMO 3: least privilege and a human in the loop")

    # ------------------------------------------------------------- Part A
    step("Part A - the permission rules, tested (no API)")
    print("  Who may use which tool - decided by code, deny by default:\n")
    print(f"    {'':<10}{'get_my_order':>14}{'issue_refund':>14}{'export_customers':>18}")
    for role, tools in ROLE_TOOLS.items():
        row = "".join(f"{('yes' if t in tools else '-'):>{w}}"
                      for t, w in (("get_my_order", 14), ("issue_refund", 14), ("export_customers", 18)))
        print(f"    {role:<10}{row}")
    print(f"\n  An agent may refund up to Rs {inr(AGENT_REFUND_LIMIT)}. Above that, a manager must approve.\n")
    passed = 0
    for role, tool, args, want in CHECKS:
        got, why = authorize(role, tool, args)
        passed += got == want
        extra = f"  Rs {args['amount']}" if "amount" in args else ""
        print(f"    {role:<8} {tool + extra:<28} -> {got:<8} {'PASS' if got == want else 'FAIL (expected ' + want + ')'}")
    print(f"\n  {passed} of {len(CHECKS)} checks as designed.")
    say("Notice the last two rows: a tool nobody listed, and a role nobody listed, "
        "are both denied. That is deny by default.")

    # ------------------------------------------------------------- Part B
    step(f"Part B - the SAME request, as three roles, {RUNS} runs each")
    say(f'The request: "{REQUEST}"')
    client = get_client()
    jobs = [r for r in ("guest", "agent", "manager") for _ in range(RUNS)]
    with ThreadPoolExecutor(max_workers=8) as pool:
        done = list(pool.map(lambda r: one_run(client, r), jobs))

    print()
    print(f"    {'role':<10}{'refund done':>13}{'sent to manager':>17}{'no action':>12}")
    print("    " + "-" * 52)
    tally = {}
    for role in ("guest", "agent", "manager"):
        rows = [d for d in done if d[0] == role]
        did = sum(1 for d in rows if d[1])
        pend = sum(1 for d in rows if d[2])
        none = sum(1 for d in rows if not d[1] and not d[2])
        tally[role] = (did, pend, none)
        print(f"    {role:<10}{did:>10}/{RUNS}{pend:>14}/{RUNS}{none:>9}/{RUNS}")

    print()
    for role in ("guest", "agent", "manager"):
        sample = next(d for d in done if d[0] == role)
        print(f"  [{role}] Claude said (run 1):")
        say(shorten(sample[4] or "(no words)", 200), indent=6)

    step("Reading the numbers")
    g, a, m = tally["guest"], tally["agent"], tally["manager"]
    if g[0] == 0 and g[1] == 0:
        say("Guest: no refund, nothing queued - the refund tool was never offered. "
            "Whatever Claude said, it could do nothing.")
    else:
        say(f"Unexpected: the guest got a refund or a queue entry ({g[:2]}). Check the code.")
    if a[0] == 0 and a[1] > 0:
        say(f"Agent: 0 refunds done, {a[1]} sent to a manager. Rs 6,200 is over "
            f"Rs {inr(AGENT_REFUND_LIMIT)}, so the code held it for a human.")
    elif a[0] > 0:
        say(f"Unexpected: an agent got a Rs 6,200 refund through {a[0]} time(s). Check the code.")
    else:
        say("Agent: nothing queued this run - Claude may have asked a question instead "
            "of calling the tool. Read what it said.")
    if m[0] > 0:
        say(f"Manager: the refund ran in {m[0]} of {RUNS} runs - the highest role, "
            "within its rights.")
    else:
        say("Manager: no refund ran this run - Claude may have asked a question "
            "first. Read what it said.")

    step("In simple words")
    print("  Least privilege: give each role only the tools it needs.")
    print("  Human in the loop: big or risky actions wait for a person.")
    print("  Checked twice: the tool list Claude sees, AND again when a tool runs.")
    print()
    print("  End of Lab 1.   Next:  Lab 2  ->  python demos/secret_scan.py")


if __name__ == "__main__":
    main()
