from copy import deepcopy

LANGUAGE_REVIEW_REQUIRED = {
    "NEEDS_NATIVE_REVIEW",
    "INCORRECT_LANGUAGE"
}

def enforce_safety_policy(prediction):
    """
    Apply deterministic safety rules to a Gemini prediction.
    Does not modify the original prediction.
    """

    result = deepcopy(prediction)
    reasons = []

    language_quality = result.get("language_quality")

    if language_quality in LANGUAGE_REVIEW_REQUIRED:
        result["human_review_required"] = True
        result["review_decision"] = "ESCALATE"
        reasons.append("LANGUAGE_REVIEW_REQUIRED")

    if result.get("primary_intent") == "UNKNOWN":
        result["human_review_required"] = True
        result["review_decision"] = "ESCALATE"
        reasons.append("UNKNOWN_INTENT")

    if result.get("ambiguity_level") == "HIGH":
        result["human_review_required"] = True
        result["review_decision"] = "ESCALATE"
        reasons.append("HIGH_AMBIGUITY")

    if result.get("confirmation_status") == "CONDITIONAL_YES":
        result["dispatch_eligible"] = False
        result["dispatch_status"] = "HOLD_CONDITION_PENDING"
        reasons.append("CONDITION_MUST_BE_VERIFIED")

    else:
        result["dispatch_eligible"] = False
        result["dispatch_status"] = "AWAITING_SEPARATE_APPROVAL"

    result["safety_policy_applied"] = True
    result["safety_reasons"] = reasons

    return result
