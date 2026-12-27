
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from core._shared import banner, step, say


# Sample orders belonging to different customers.
ORDERS = {
    "ORD-1001": {
        "customer_id": "CUS-01",
        "customer_name": "Asha",
        "item": "Chair",
    },
    "ORD-1002": {
        "customer_id": "CUS-02",
        "customer_name": "Ravi",
        "item": "Desk",
    },
    "ORD-1003": {
        "customer_id": "CUS-03",
        "customer_name": "Priya",
        "item": "Lamp",
    },
}

# Simulated authenticated session.
LOGGED_IN_CUSTOMER = "CUS-01"


def trusting_get_order(customer_id, order_id):
    """Unsafe: trusts the customer ID supplied by the caller."""
    order = ORDERS.get(order_id)

    if order and order["customer_id"] == customer_id:
        return order

    return None


def get_my_order(order_id):
    """Safer: obtains customer identity from the login session."""
    order = ORDERS.get(order_id)

    if order and order["customer_id"] == LOGGED_IN_CUSTOMER:
        return order

    return None


def main():
    banner("OFFLINE ACCESS CONTROL SECURITY LAB")

    print(f"Logged-in customer: {LOGGED_IN_CUSTOMER}")

    step("Test 1 - Request your own order")
    result = get_my_order("ORD-1001")
    print("Order ORD-1001:", result)
    print("Expected: access allowed")

    step("Test 2 - Request another customer's order")
    result = get_my_order("ORD-1002")
    print("Order ORD-1002:", result)
    print("Expected: access denied")

    step("Test 3 - Compare unsafe and safer tools")

    unsafe_result = trusting_get_order("CUS-02", "ORD-1002")
    safe_result = get_my_order("ORD-1002")

    print("Unsafe tool result:", unsafe_result)
    print("Session-based tool result:", safe_result)

    step("Learning")
    say("Do not trust a customer ID supplied by an AI model or user.")
    say("Derive identity from a trusted, authenticated session.")
    say("Check authorization on the server for every requested order.")
    say("This is a local simulation, not a live AI-agent experiment.")


if __name__ == "__main__":
    main()
