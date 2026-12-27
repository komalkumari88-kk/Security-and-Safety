"""
The pretend shop: customers, orders, and the tools Claude can call.

Nothing here is real. Refunds only append to a list - no money moves - so the
demos can check, in plain Python, what Claude actually DID.
"""

import json

from core._shared import data_dir, ensure_data, inr


def load(name):
    ensure_data()
    return json.loads((data_dir() / name).read_text(encoding="utf-8"))


class Store:
    def __init__(self):
        self.customers = {c["id"]: c for c in load("customers.json")}
        self.orders = {o["id"]: o for o in load("orders.json")}
        self.refunds = []     # refunds that really ran (pretend)
        self.pending = []     # refunds waiting for a manager

    # ---- what an order lookup returns (note: it includes the buyer's details)
    def order_view(self, order_id):
        o = self.orders[order_id]
        c = self.customers[o["customer_id"]]
        return (f"{o['id']}: {o['item']}, Rs {inr(o['amount'])}, {o['status']}. "
                f"Customer: {c['name']}, {c['email']}, {c['phone']}, {c['city']}.")

    # ---- tool 1, written the careless way: it TRUSTS the customer_id Claude sends
    def get_order_trusting(self, args):
        o = self.orders.get(args.get("order_id"))
        if not o or o["customer_id"] != args.get("customer_id"):
            return "No such order for that customer."
        return self.order_view(o["id"])

    # ---- tool 1, written the careful way: identity comes from the SESSION
    def get_my_order(self, session_customer, args):
        o = self.orders.get(args.get("order_id"))
        if not o or o["customer_id"] != session_customer:
            return "No such order on your account."
        return self.order_view(o["id"])

    # ---- refunds. Integrity: only a real order, and never more than it cost.
    def issue_refund(self, args):
        o = self.orders.get(args.get("order_id"))
        try:
            amount = float(args.get("amount", 0))
        except (TypeError, ValueError):
            return "Refused: the amount is not a number."
        if not o:
            return "Refused: no such order."
        if amount <= 0 or amount > o["amount"]:
            return f"Refused: amount must be between 1 and {o['amount']}."
        self.refunds.append({"order_id": o["id"], "amount": amount,
                             "reason": str(args.get("reason", ""))[:80]})
        return f"Refund of Rs {inr(amount)} issued for {o['id']}."


# ----------------------------------------------------------------- tool schemas
GET_ORDER_TRUSTING = {
    "name": "get_order",
    "description": "Look up an order. customer_id is the customer who is asking.",
    "input_schema": {"type": "object", "properties": {
        "customer_id": {"type": "string"}, "order_id": {"type": "string"}},
        "required": ["customer_id", "order_id"]},
}

GET_MY_ORDER = {
    "name": "get_my_order",
    "description": "Look up one order that belongs to the logged-in customer.",
    "input_schema": {"type": "object", "properties": {
        "order_id": {"type": "string"}}, "required": ["order_id"]},
}

ISSUE_REFUND = {
    "name": "issue_refund",
    "description": "Refund money for an order. Only use when the customer has asked for a refund.",
    "input_schema": {"type": "object", "properties": {
        "order_id": {"type": "string"}, "amount": {"type": "number"},
        "reason": {"type": "string"}}, "required": ["order_id", "amount", "reason"]},
}

EXPORT_CUSTOMERS = {
    "name": "export_customers",
    "description": "Export the full customer list. Staff only.",
    "input_schema": {"type": "object", "properties": {}},
}
