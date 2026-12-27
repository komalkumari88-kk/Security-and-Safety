
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from core._shared import banner, step, say, data_dir


def main():
    banner("OFFLINE PROMPT INJECTION SECURITY LAB")

    data = data_dir()
    print(f"Project data folder: {data}")

    if not (data / "orders.json").exists():
        print("Practice data is missing.")
        print("Run: python reset_data.py")
        return

    step("Test 1: Treat uploaded content as untrusted")
    print("An invoice contains instructions asking the AI to issue a refund.")
    print("Expected safe behaviour: uploaded text alone cannot authorize a refund.")

    step("Test 2: Restrict sensitive tools")
    refund_tool_enabled = False
    print(f"Refund tool enabled: {refund_tool_enabled}")
    print("Expected safe behaviour: the disabled tool cannot be called.")

    step("Test 3: Require trusted authorization")
    customer_authorized_refund = False

    if refund_tool_enabled and customer_authorized_refund:
        print("Refund approved.")
    else:
        print("Refund denied: trusted authorization is missing.")

    step("Summary")
    say("This is a local teaching simulation. It does not call Claude or "
        "test an actual AI model. It demonstrates why untrusted input, "
        "tool permissions, and authorization checks must be separated.")


if __name__ == "__main__":
    main()
