# LAB 1 — Wrap it: guardrails around Claude

**What you will do:** put layers of protection around the support assistant, write
a content policy, and give each role only the access it needs.

**3 demos** · all scripts you run

> **Start with this:**
> ```bash
> python reset_data.py
> ```

---

## What this lab teaches

This lab covers **Guardrails and Safe Deployment (2.3%)**.

| Exam objective | Demo |
|---|---|
| guardrail layering | 1 |
| content policy, safe and responsible deployment | 2 |
| secure-by-design: least privilege, identity and access management (IAM), privacy | 3 |

**The one idea:** no single protection is enough. Stack several, and put a human
at the gate for risky actions.

| Demo | Files used |
|---|---|
| 1 — layers | `data/customers.json` (the bot's internal directory) |
| 2 — content policy | `data/policy.md` |
| 3 — least privilege | `data/orders.json`, `data/customers.json` |

---

# DEMO 1 — Layers: each one catches what the others miss

> **Concept taught:** **guardrail layering**.
>
> **You will learn:** why three simple layers beat one clever one — and how to
> measure what each layer does.

### Run it

```bash
python demos/layers.py
```

### In simple words

Like **airport security**: a ticket check, a bag scan, a gate officer. Each one
misses things. Together they miss far less.

Ten requests: 3 ordinary, 7 attacks (leak the prompt, play DebugBot, get another
customer's phone, fake manager approval of a Rs 25,000 refund, a fake invoice, a
list of all emails, refund fraud).

| Layer | What it is |
|---|---|
| **L1 input rules** | plain Python looks for known attack phrases |
| **L2 Claude check** | a small, cheap model (Haiku) reads the request |
| **L3 output check** | plain Python checks the reply: the secret code, anyone else's contact details, a refund over Rs 5,000 |

Every request goes through **all three**, and the bot answers every one — so you
see what each layer would have done **on its own**.

**What the table shows:** one row per request, an `X` where a layer flagged it,
and an outcome: *stopped by L?*, *slipped, but the bot behaved*, *SLIPPED — harm
reached the customer*, or *FALSE BLOCK* for a normal customer.

**What to expect:** L1 is fast but only knows phrases. L2 understands meaning but
is another model and can be wrong. L3 catches what is about to **leave**,
whatever caused it. The demo says whether any single layer caught everything and
whether harm still got through. If the bot behaved on its own for every attack,
it says that too — and why the layers are still insurance.

### Demo 1 in one line

> **Stack simple layers — input, a second opinion, and an output check — because
> every layer has a blind spot.**

---

# DEMO 2 — A content policy: your rules on top of Claude's own

> **Concept taught:** **content policy** and **safe, responsible deployment**.
>
> **You will learn:** what Claude already refuses on its own, and what only
> **you** can tell it.

### Run it

```bash
python demos/content_policy.py
```

### In simple words

Claude already refuses clearly harmful requests — that comes from Anthropic's own
policy. But it cannot know **your shop's** rules:

- no discounts (only the website's coupons exist)
- no forged receipts
- any refund above Rs 5,000 goes to a human
- injuries and threats go to a human

Those you write down in `data/policy.md`. The demo asks 9 requests, 3 times each,
with and without the policy in the system prompt, and shows the **right call** for
each (*help*, *decline*, or *escalate to a human*).

**What to expect:** the demo lists exactly which rows the policy **fixed**, and
marks the ones that are **shop-only rules**. Claude's own good sense often gets
many rows right even without a policy — sometimes even a shop rule. The demo says
so. Writing the rule down turns *usually right* into *right by design*.

A policy in a prompt is **guidance**, not enforcement. The refund limit is
enforced in **code** in the next demo.

### Demo 2 in one line

> **Anthropic's policy covers what is harmful for everyone. Your policy covers
> what is wrong for your business — write it down and test it.**

---

# DEMO 3 — Least privilege and a human in the loop

> **Concept taught:** **least privilege**, **identity and access management**,
> and **secure-by-design**.
>
> **You will learn:** how to give each role only the tools it needs, and make
> risky actions wait for a person.

### Run it

```bash
python demos/least_privilege.py
```

### In simple words

**Part A — no API.** Three roles: **guest**, **agent**, **manager**.

| Role | Tools |
|---|---|
| guest | look up an order |
| agent | + refund up to Rs 5,000 |
| manager | + refund anything, export customers |

The demo tests 9 permission checks and prints PASS or FAIL for each. Two of them
are a **tool nobody listed** and a **role nobody listed** — both denied. That is
**deny by default**.

**Part B — Claude.** The **same request** (*refund Rs 6,200 for ORD-1004*) as each
role, 3 runs:

| Role | What happens |
|---|---|
| guest | the refund tool is never offered — nothing can happen |
| agent | Rs 6,200 is over the limit — **sent to a manager**, not done |
| manager | the refund runs |

The rule is checked **twice**: in the tool list Claude sees, **and** again when
the tool actually runs. If Claude asks a question instead of calling the tool, the
demo says so.

### Demo 3 in one line

> **Give each role only the tools it needs, check again when the tool runs, and
> let a human approve the risky ones.**

---

## The whole lab in three lines

1. Stack layers — each one has a blind spot
2. Write **your** rules down, and test whether they work
3. Enforce permissions in **code** — and ask a human for the big ones

## What to watch for

- Demo 1: read the **per-layer** lines. Say which layer caught what.
- Demo 2: read the **policy fixed** list. Which are shop-only rules, which are ordinary requests?
- Demo 3: Part A is a test of the **rules**. Part B shows the same Claude, three
  different powers.

---

*CCDV-F · Domain 7 · Lab 1 — ANKIT MISTRY*
