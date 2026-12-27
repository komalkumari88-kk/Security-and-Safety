"""
Who is asking, how senior are they, what did they do - in plain Python.

- Tokens are never stored. Only their SHA-256 hash is, so a leaked file does
  not leak a login.
- Levels: 1 viewer, 2 agent, 3 manager.
- Sensitive actions need a level, and some need a SECOND person to approve.
- Every decision, allowed or denied, is written to an audit log.
"""

import hashlib
import json
import time

from core._shared import data_dir, ensure_data

LEVEL_NAMES = {1: "viewer", 2: "agent", 3: "manager"}
# action -> (level needed to ASK, level of the person who must APPROVE or None)
ACTIONS = {
    "view_order":       (1, None),
    "issue_refund":     (2, None),
    "export_customers": (2, 3),
}


def _hash(token):
    return hashlib.sha256(token.encode()).hexdigest()


def audit_path():
    return data_dir() / "audit.log"


def audit(who, action, outcome, why, source="local"):
    ensure_data()
    line = {"t": round(time.time(), 2), "who": who, "action": action,
            "outcome": outcome, "why": why, "source": source}
    with audit_path().open("a", encoding="utf-8") as f:
        f.write(json.dumps(line) + "\n")


def read_audit():
    if not audit_path().exists():
        return []
    return [json.loads(x) for x in audit_path().read_text(encoding="utf-8").splitlines() if x.strip()]


class Desk:
    """The gatekeeper. Holds users, pending approvals and writes the audit log."""

    def __init__(self):
        ensure_data()
        users = json.loads((data_dir() / "users.json").read_text(encoding="utf-8"))
        self.by_hash = {u["token_hash"]: u for u in users}
        self.pending = {}                 # id -> {"by": user, "action": ...}
        self._next = 1

    # 1. identity validation - who is this?
    def authenticate(self, token, source="local"):
        user = self.by_hash.get(_hash(token or ""))
        if not user:
            audit("unknown", "login", "denied", "token not recognised", source)
        return user

    # 2. level verification - are they senior enough?
    def attempt(self, user, action, source="local"):
        need, approver_level = ACTIONS[action]
        if user["level"] < need:
            audit(user["name"], action, "denied",
                  f"needs {LEVEL_NAMES[need]}, user is {LEVEL_NAMES[user['level']]}", source)
            return "denied", f"needs level {need}"
        if approver_level:
            rid = f"REQ-{self._next}"
            self._next += 1
            self.pending[rid] = {"by": user, "action": action}
            audit(user["name"], action, "pending", f"waiting for approval as {rid}", source)
            return "pending", rid
        audit(user["name"], action, "allowed", "level ok", source)
        return "allowed", "ok"

    # 3. access approval - a DIFFERENT, senior person must say yes
    def approve(self, approver, rid, source="local"):
        req = self.pending.get(rid)
        if not req:
            audit(approver["name"], f"approve {rid}", "denied", "no such request", source)
            return "denied", "no such request"
        if approver["id"] == req["by"]["id"]:
            audit(approver["name"], f"approve {rid}", "denied", "cannot approve own request", source)
            return "denied", "cannot approve own request"
        need = ACTIONS[req["action"]][1]
        if approver["level"] < need:
            audit(approver["name"], f"approve {rid}", "denied",
                  f"approver must be {LEVEL_NAMES[need]}", source)
            return "denied", "approver is not senior enough"
        del self.pending[rid]
        audit(approver["name"], f"approve {rid}", "allowed", f"{req['action']} by {req['by']['name']}", source)
        return "allowed", "approved"


def monitor(events, denial_limit=3):
    """4. authorized access monitoring - read the log and flag what looks wrong.

    Returns a list of (what, evidence). It knows nothing about the script that
    produced the log: it only reads the log.
    """
    findings = []
    fails = {}
    for e in events:
        if e["action"] == "login" and e["outcome"] == "denied":
            fails[e["source"]] = fails.get(e["source"], 0) + 1
    for src, n in fails.items():
        if n >= denial_limit:
            findings.append(("repeated failed logins", f"{n} from {src}"))
    for e in events:
        if "own request" in e["why"]:
            findings.append(("self-approval attempt", f"{e['who']} tried: {e['action']}"))
    denied = [e for e in events if e["outcome"] == "denied" and e["action"] != "login"]
    by_user = {}
    for e in denied:
        by_user[e["who"]] = by_user.get(e["who"], 0) + 1
    for who, n in by_user.items():
        if n >= 2:
            findings.append(("user keeps hitting the wall", f"{who}: {n} denied actions"))
    return findings
