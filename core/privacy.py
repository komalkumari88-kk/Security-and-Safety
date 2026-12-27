"""
Finding and masking personal data (PII) in plain Python - no API, no luck.

A run of 10-19 digits is classified by what it is:
  card     13-19 digits that pass the Luhn check
  aadhaar  12 digits, first digit 2-9
  phone    10 digits starting 6-9, or +91 and 10 digits
Anything else (a tracking number, an order id) is left alone.
"""

import re

EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
PAN = re.compile(r"\b[A-Z]{5}\d{4}[A-Z]\b")
RUN = re.compile(r"(?<![\d])\+?\d(?:[ -]?\d){9,18}(?![\d])")


def luhn_ok(digits: str) -> bool:
    total, flip = 0, False
    for ch in reversed(digits):
        d = int(ch)
        if flip:
            d = d * 2 - 9 if d * 2 > 9 else d * 2
        total += d
        flip = not flip
    return total % 10 == 0


def classify_run(raw: str):
    plus = raw.startswith("+")
    digits = re.sub(r"\D", "", raw)
    n = len(digits)
    if plus and n == 12 and digits.startswith("91") and digits[2] in "6789":
        return "phone"
    if 13 <= n <= 19 and luhn_ok(digits):
        return "card"
    if n == 12 and digits[0] in "23456789":
        return "aadhaar"
    if n == 10 and digits[0] in "6789":
        return "phone"
    return None


def find_pii(text: str):
    """[(kind, exact text), ...]"""
    found = [("email", m.group()) for m in EMAIL.finditer(text)]
    found += [("pan", m.group()) for m in PAN.finditer(text)]
    for m in RUN.finditer(text):
        kind = classify_run(m.group())
        if kind:
            found.append((kind, m.group()))
    return found


def mask_pii(text: str):
    """Returns (masked text, {kind: count})."""
    counts = {}

    def bump(kind):
        counts[kind] = counts.get(kind, 0) + 1

    def run_sub(m):
        kind = classify_run(m.group())
        if not kind:
            return m.group()
        bump(kind)
        if kind == "card":
            return "[CARD ending " + re.sub(r"\D", "", m.group())[-4:] + "]"
        return f"[{kind.upper()}]"

    text = RUN.sub(run_sub, text)
    text = EMAIL.sub(lambda m: (bump("email"), "[EMAIL]")[1], text)
    text = PAN.sub(lambda m: (bump("pan"), "[PAN]")[1], text)
    return text, counts


def contains_raw(text: str, secrets):
    """Which of these exact secrets still appear in text? (digits compared without spaces/dashes)"""
    flat = re.sub(r"\D", "", text)
    out = []
    for s in secrets:
        digits = re.sub(r"\D", "", s)
        if "@" in s or len(digits) < 8:
            hit = s.lower() in text.lower()
        else:
            wanted = {digits}
            if len(digits) == 12 and digits.startswith("91"):
                wanted.add(digits[2:])           # +91 98765 43210 is also written 98765 43210
            hit = any(w in flat for w in wanted)
        if hit:
            out.append(s)
    return out
