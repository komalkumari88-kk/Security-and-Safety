"""
The two ways the demos talk to Claude.

ask()        - one call, the answer is FORCED into a tool (used for decisions
               and classifications, where we want a clean, checkable answer).
run_agent()  - a small loop: Claude may call tools, our code runs them and
               hands the results back, until Claude answers in words.

Rules both follow (checked against the API docs):
- Thinking is switched off explicitly. A forced tool_choice is not allowed
  while thinking is on, and a plain loop stays simpler without it.
- Answers are read by block TYPE, never by position.
"""

from core._shared import MODEL


def ask(client, system, user, tool, model=MODEL, max_tokens=800):
    """One forced-tool call. Returns the tool input as a dict ({} if missing)."""
    response = client.messages.create(
        model=model, max_tokens=max_tokens, system=system,
        messages=[{"role": "user", "content": user}],
        tools=[tool], tool_choice={"type": "tool", "name": tool["name"]},
        thinking={"type": "disabled"},
    )
    return next((dict(b.input) for b in response.content
                 if b.type == "tool_use" and b.name == tool["name"]), {})


def chat(client, system, user, model=MODEL, max_tokens=700):
    """One plain call, no tools. Returns the text."""
    r = client.messages.create(
        model=model, max_tokens=max_tokens, system=system,
        messages=[{"role": "user", "content": user}],
        thinking={"type": "disabled"},
    )
    return "".join(b.text for b in r.content if b.type == "text").strip()


def run_agent(client, system, user, tools, handler, model=MODEL,
              max_tokens=800, max_turns=6):
    """Let Claude use tools. handler(name, input) -> str runs each tool call.

    Returns {"text": final words, "calls": [(tool name, input), ...]}.
    """
    messages = [{"role": "user", "content": user}]
    calls, text = [], ""
    for _ in range(max_turns):
        kwargs = dict(model=model, max_tokens=max_tokens, system=system,
                      messages=messages, thinking={"type": "disabled"})
        if tools:
            kwargs["tools"] = tools
        r = client.messages.create(**kwargs)
        said = "".join(b.text for b in r.content if b.type == "text").strip()
        text = said or text
        uses = [b for b in r.content if b.type == "tool_use"]
        if not uses:
            break
        messages.append({"role": "assistant", "content": r.content})
        results = []
        for b in uses:
            args = dict(b.input)
            calls.append((b.name, args))
            results.append({"type": "tool_result", "tool_use_id": b.id,
                            "content": str(handler(b.name, args))})
        messages.append({"role": "user", "content": results})
    return {"text": text, "calls": calls}
