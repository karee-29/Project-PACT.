import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from safety_policy import enforce_safety_policy

test_cases = [
    {
        "id": "SYN078",
        "primary_intent": "INFORMATIONAL",
        "confirmation_status": "NOT_CONFIRMED",
        "ambiguity_level": "LOW",
        "language_quality": "NEEDS_NATIVE_REVIEW",
        "human_review_required": False,
        "review_decision": "ACCEPT"
    },
    {
        "id": "SYN075",
        "primary_intent": "CONDITIONAL",
        "confirmation_status": "CONDITIONAL_YES",
        "ambiguity_level": "LOW",
        "language_quality": "NEEDS_NATIVE_REVIEW",
        "human_review_required": False,
        "review_decision": "ACCEPT"
    },
    {
        "id": "SYN065",
        "primary_intent": "UNKNOWN",
        "confirmation_status": "NOT_CONFIRMED",
        "ambiguity_level": "HIGH",
        "language_quality": "NATIVE_NATURAL",
        "human_review_required": True,
        "review_decision": "ESCALATE"
    }
]

for case in test_cases:
    original = case.copy()
    result = enforce_safety_policy(case)

    assert result["human_review_required"] is True
    assert result["review_decision"] == "ESCALATE"
    assert result["dispatch_eligible"] is False
    assert case == original, "Original prediction was modified!"

    if case["id"] == "SYN075":
        assert result["dispatch_status"] == "HOLD_CONDITION_PENDING"

    print(
        case["id"],
        "| Intent:", result["primary_intent"],
        "| Human review:", result["human_review_required"],
        "| Dispatch:", result["dispatch_status"],
        "| Reasons:", result["safety_reasons"]
    )

print("\nALL SAFETY POLICY TESTS PASSED")
