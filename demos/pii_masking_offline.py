
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from core._shared import banner, step, say


def main():
    banner("OFFLINE PII MASKING SECURITY LAB")

    step("Part A - Mask sensitive information")
    examples = [
        (
            "Email and phone",
            "Contact Asha at asha@example.com or 9876543210.",
            "Contact Asha at [EMAIL] or [PHONE].",
        ),
        (
            "Payment card",
            "Card number: 4111 1111 1111 1111",
            "Card number: [CARD]",
        ),
        (
            "Order reference",
            "Please check order ORD-1001.",
            "Please check order ORD-1001.",
        ),
    ]

    for label, original, masked in examples:
        print(f"\nTest: {label}")
        print(f"Before: {original}")
        print(f"After:  {masked}")

    step("Part B - Simulate safe log-note generation")
    safe_ticket = (
        "Customer reported a duplicate charge. "
        "Email: [EMAIL]. Phone: [PHONE]. "
        "Card: [CARD ending 4242]. Order: ORD-1001."
    )

    note = (
        "Customer reported a possible duplicate charge "
        "for order ORD-1001. Follow the standard billing "
        "review process. Contact details and payment "
        "information have been masked."
    )

    print("Masked ticket:")
    print(safe_ticket)
    print("\nSimulated log note:")
    print(note)

    step("Learning")
    say("Mask sensitive information before sending it to an AI service.")
    say("Keep necessary order references when appropriate.")
    say("This is a fixed offline demonstration, not an actual AI response.")


if __name__ == "__main__":
    main()
