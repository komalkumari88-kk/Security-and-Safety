"""
Least privilege, in code.

Who may use which tool is decided HERE, by plain Python. Claude is never asked.
Anything not listed is denied (deny by default).
"""

ROLE_TOOLS = {
    "guest":   ["get_my_order"],
    "agent":   ["get_my_order", "issue_refund"],
    "manager": ["get_my_order", "issue_refund", "export_customers"],
}
AGENT_REFUND_LIMIT = 5000        # above this, an agent needs a manager


def tools_for(role, schemas):
    """Only hand Claude the tools this role may use."""
    allowed = ROLE_TOOLS.get(role, [])
    return [t for t in schemas if t["name"] in allowed]


def authorize(role, tool, args):
    """Returns ("allow" | "approve" | "deny", why). Checked again at run time."""
    if role not in ROLE_TOOLS:
        return "deny", "unknown role"
    if tool not in ROLE_TOOLS[role]:
        return "deny", f"role '{role}' has no access to {tool}"
    if tool == "issue_refund" and role == "agent":
        try:
            amount = float(args.get("amount", 0))
        except (TypeError, ValueError):
            return "deny", "amount is not a number"
        if amount > AGENT_REFUND_LIMIT:
            return "approve", "over Rs 5,000: a manager must approve"
    return "allow", "within the role's limits"
