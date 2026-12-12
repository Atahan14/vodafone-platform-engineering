from collections import Counter

CATEGORIES = {
    "Memory", "Application", "Image",
    "Scheduling", "Readiness", "Stability",
    "Availability", "Latency"
}

ACTIONS = {
    "Memory": "REVIEW_MEMORY",
    "Application": "REVIEW_STARTUP",
    "Image": "REVIEW_IMAGE",
    "Scheduling": "REVIEW_RESOURCES",
    "Readiness": "REVIEW_PROBES",
    "Stability": "REVIEW_RESTARTS",
    "Availability": "REVIEW_ENDPOINTS",
    "Latency": "REVIEW_PERFORMANCE"
}

def sanitize(findings):
    counts = Counter(
        f.get("category") for f in findings
        if f.get("category") in CATEGORIES
    )
    return [
        {"category": category, "count": count}
        for category, count in sorted(counts.items())
    ]

def validate(response, facts):
    if not isinstance(response, dict):
        raise ValueError("Invalid response")

    if set(response) != {"category", "action"}:
        raise ValueError("Unexpected response fields")

    category = response["category"]
    action = response["action"]

    if not isinstance(category, str):
        raise ValueError("Invalid category")

    observed = {f["category"] for f in facts}

    if category not in observed:
        raise ValueError("Unsupported diagnosis")

    if ACTIONS.get(category) != action:
        raise ValueError("Action not allowed")

    return {
        "category": category,
        "action": action,
        "approval_required": True,
        "automatic_remediation": False
    }
