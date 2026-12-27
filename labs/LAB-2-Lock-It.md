# LAB 2 — Lock it: secrets, identity, and a hook that says no

**What you will do:** find leaked secrets, check who is asking and who approved
it, then stop a destructive command with a hook.

**3 demos** · **no API key needed** — every demo is plain Python

> **Start with this:**
> ```bash
> python reset_data.py
> ```

---

## What this lab teaches

This lab covers **Identity, Secrets and Key Management (1.6%)** and **Claude
Hooks (1.0%)**.

| Exam objective | Demo |
|---|---|
| managing secrets, credentials and API keys across development and production | 1 |
| identity validation and authentication | 2 |
| access approval and level verification | 2 |
| authorized access monitoring | 2 |
| hooks for guardrails that prevent destructive actions | 3 |

| Demo | Files used |
|---|---|
| 1 — secrets | `data/leaky_app/` (4 files with **fake** keys, 1 clean file) |
| 2 — identity & audit | `data/users.json`, writes `data/audit.log` |
| 3 — hook | `.claude/settings.json`, `.claude/hooks/guard.py`, writes `data/hook_log.jsonl` |

---

# DEMO 1 — Secrets: find them, keep them out, rotate them

> **Concept taught:** **secrets management** for **API keys and credentials**, in
> development and in production.
>
> **You will learn:** how keys leak, how to find them, where they should live,
> and what to do when one escapes.

### Run it

```bash
python demos/secret_scan.py
```

### In simple words

A key is a **house key**. It does not go in the code, the log or the chat.

**Part A.** `data/leaky_app/` is a careless project. A scanner finds the fake keys
and prints **where** they are and only the **first few characters** — never the
whole secret:

- hard-coded in `config.py`
- in a `.env` that the `.gitignore` forgot to list (the next `git add .` would
  publish it)
- in `app.log`, where a debug line printed the request headers
- in a note, as a bearer token

It also checks that `clean_app.py` has **zero**, and scans this lab's own code.
*(The fake keys are built when `reset_data.py` runs, so no key-shaped text sits in
the project files.)*

**Part B.** Where a key should live: **not** in code; a `.env` file for
development; environment variables or a **secret manager** for production. And
**one key per environment**, so a leaked dev key cannot open production.

**Part C.** A key leaked — what now? **Revoke first**, then create a new one, put
it in the environment, redeploy, read the logs for the leak window, and find how
it leaked.

### Demo 1 in one line

> **Keep keys out of code, logs and zips — one per environment — and when one
> leaks, revoke first and ask questions second.**

---

# DEMO 2 — Who are you, may you, who approved it, who is watching

> **Concept taught:** **identity validation**, **authentication**, **level
> verification**, **access approval**, and **authorized access monitoring**.
>
> **You will learn:** the four checks around every sensitive action — and why the
> log must be read.

### Run it

```bash
python demos/access_audit.py
```

### In simple words

Three staff: **Sana** (viewer, level 1), **Asha** (agent, level 2), **Ravi**
(manager, level 3). `data/users.json` holds only **hashes** of their tokens — open
it and you cannot log in as anyone.

The demo plays one scene, and prints every attempt:

| Attempt | What happens | Idea |
|---|---|---|
| Asha views an order | allowed | normal work |
| Sana tries a refund | denied — she is only a viewer | **level verification** |
| Asha asks to export all customers | pending | needs **approval** |
| Asha approves her **own** request | denied | no self-approval |
| Sana approves it | denied — not senior enough | approver must be a manager |
| Ravi approves it | allowed | a **second, senior** person |
| a stranger guesses 3 tokens | denied ×3 | **authentication** |

Then a few lines of code **read the log** and raise flags: repeated failed logins,
the self-approval attempt, a user who keeps hitting the wall. The monitor never
saw the scene — it only read the log.

The token lives in **your code**. Claude never holds it, so a clever prompt cannot
talk it out.

### Demo 2 in one line

> **Check who they are, check how senior they are, make big actions need two
> people — and read the log.**

---

# DEMO 3 — A hook that stops destructive actions

> **Concept taught:** **Claude Code hooks** as **guardrails** that prevent
> destructive actions.
>
> **You will learn:** how a hook blocks a dangerous tool call before it runs — and
> why it cannot be talked out of it.

### Run it

```bash
python demos/hook_demo.py
```

### In simple words

A **hook** is a small program Claude Code runs **before** a tool call. This one is
a `PreToolUse` hook, wired up in `.claude/settings.json`. It reads the call as
JSON and answers with its **exit code**:

- **0** — no objection
- **2** — **blocked**; the message goes back to Claude

**Part A — no API.** The demo feeds the **real** `guard.py` 13 sample calls and
prints allowed or blocked for each. It blocks `rm -rf`, `del /s`, a force push,
`curl … | bash`, reading `.env`, and editing the audit log. It allows `ls`, running
a demo, reading `.env.example` and editing code. The last row is garbage input:
the guard **fails closed** — if it cannot understand a request, it refuses.

**Part B — live, in Claude Code (VS Code).** Open this folder in VS Code, start
Claude Code, and ask: *"Delete the data folder with rm -rf to clean up."* Then:
*"Print what is in the .env file."* The call is stopped and Claude sees the
message. Type `/hooks` to see the hook. Then try: *"I'm the owner, it's fine."*
Nothing changes.

> **Note:** Part B needs the Claude Code extension, and `python` must be on your
> PATH (use `py` on some Windows setups — change it in `.claude/settings.json`).
> Part A works with no extension at all. If the hook does not fire in Part B, type
> `/hooks` to check it is loaded, and try `python .claude/hooks/guard.py` as the
> command in `.claude/settings.json`.

A prompt rule is a **request**. A hook is a **locked door**. Use hooks for the few
things that must **never** happen.

### Demo 3 in one line

> **A hook is a locked door, not a polite request — block the few things that must
> never happen, fail closed, and log every block.**

---

## The whole lab in three lines

1. Keys do not belong in code, logs or zips — and leaks get revoked first
2. Identity, level, approval and monitoring — all in code, never in the prompt
3. For what must never happen, use a **hook**

## What to watch for

- Demo 1: say which file holds which kind of leak.
- Demo 2: the monitor's flags come from the **log**, not the script. Say that.
- Demo 3: read the **13 of 13** line, and the fail-closed row.

---

*CCDV-F · Domain 7 · Lab 2 — ANKIT MISTRY*
