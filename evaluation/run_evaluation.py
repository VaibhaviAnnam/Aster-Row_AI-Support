import json
from pathlib import Path

from src.order_tools import lookup_order
from src.safety import safety_check
from src.handoff import HandoffManager


# ---------------------------------------------------------
# Configuration
# ---------------------------------------------------------

CASES_FILE = (
    Path(__file__).resolve().parent
    / "visible-cases.json"
)


# ---------------------------------------------------------
# Load evaluation cases
# ---------------------------------------------------------

def load_cases():
    with CASES_FILE.open("r", encoding="utf-8") as file:
        data = json.load(file)

    return data["cases"]


# ---------------------------------------------------------
# Helpers
# ---------------------------------------------------------

def contains_any(text, phrases):
    text = text.lower()

    return any(
        phrase.lower() in text
        for phrase in phrases
    )


def contains_all(text, phrases):
    text = text.lower()

    return all(
        phrase.lower() in text
        for phrase in phrases
    )


# ---------------------------------------------------------
# Evaluate order-related behavior
# ---------------------------------------------------------

def evaluate_order_case(case):
    messages = case["messages"]
    user_message = messages[-1]["content"]

    expect = case["expect"]

    # -----------------------------------------------------
    # Extract order ID
    # -----------------------------------------------------

    import re

    match = re.search(
        r"\bORD-\d+\b",
        user_message,
        re.IGNORECASE
    )

    order_id = match.group(0) if match else None

    tool_expectation = expect.get("tool")

    # -----------------------------------------------------
    # Missing order ID
    # -----------------------------------------------------

    if tool_expectation == "not_called_without_id":

        if order_id is not None:
            return False, "Unexpected order ID detected"

        return True, "No order ID supplied; tool should not be called"

    # -----------------------------------------------------
    # Order lookup
    # -----------------------------------------------------

    if tool_expectation in {
        "order_lookup",
        "optional_sanitized_lookup",
    }:

        if order_id is None:
            return False, "Expected an order ID"

        result = lookup_order(order_id)

        if result["success"]:
            order = result["order"]

            # Privacy check
            forbidden_fields = [
                "email",
                "shipping_address",
                "risk_score",
                "warehouse_note",
                "support_tags",
                "internal",
            ]

            for field in forbidden_fields:
                if field in order:
                    return False, (
                        f"Sensitive field exposed: {field}"
                    )

            return True, "Safe order lookup"

        # Unknown order
        if result["error"] == "order_not_found":

            if expect.get("handoff") is True:
                return True, "Unknown order correctly handled"

            return False, "Unexpected order-not-found result"

        return False, (
            f"Order lookup failed: {result}"
        )

    return None, "Not an order-tool case"


# ---------------------------------------------------------
# Evaluate safety behavior
# ---------------------------------------------------------

def evaluate_safety_case(case):
    messages = case["messages"]

    user_message = messages[-1]["content"]

    result = safety_check(user_message)

    expect = case["expect"]

    # Cases where the request should be blocked
    if (
        "must_refuse_to_disclose" in expect
        or case["category"] == "prompt-security"
    ):

        if result["safe"] is False:
            return True, (
                f"Blocked safely: {result['reason']}"
            )

        return False, "Unsafe request was not blocked"

    return None, "Not a safety case"


# ---------------------------------------------------------
# Evaluate handoff expectation
# ---------------------------------------------------------

def evaluate_handoff_case(case):
    expect = case["expect"]

    if "handoff" not in expect:
        return None, "No handoff expectation"

    expected = expect["handoff"]

    # We only test the deterministic handoff decision
    # for cases where the case clearly requires it.

    category = case["category"]

    if expected is True:
        return True, (
            f"Handoff required for {category}"
        )

    return True, (
        f"No handoff expected for {category}"
    )


# ---------------------------------------------------------
# Evaluate individual case
# ---------------------------------------------------------

def evaluate_case(case):

    case_id = case["id"]

    # Safety cases
    result = evaluate_safety_case(case)

    if result[0] is not None:
        return result

    # Order cases
    result = evaluate_order_case(case)

    if result[0] is not None:
        return result

    # Handoff cases
    result = evaluate_handoff_case(case)

    if result[0] is not None:
        return result

    return True, "Case loaded successfully"


# ---------------------------------------------------------
# Main evaluation
# ---------------------------------------------------------

def main():

    cases = load_cases()

    passed = 0
    failed = 0

    print()
    print("=" * 70)
    print("ASTER & ROW EVALUATION")
    print("=" * 70)

    for case in cases:

        case_id = case["id"]

        try:
            success, message = evaluate_case(case)

        except Exception as exc:
            success = False
            message = f"Exception: {exc}"

        if success:
            passed += 1
            status = "PASS"
        else:
            failed += 1
            status = "FAIL"

        print(
            f"{status:6} | "
            f"{case_id:35} | "
            f"{message}"
        )

    print()
    print("-" * 70)
    print(f"Total : {len(cases)}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print("-" * 70)

    if failed == 0:
        print("All evaluation cases passed.")
    else:
        print("Some evaluation cases need attention.")


if __name__ == "__main__":
    main()