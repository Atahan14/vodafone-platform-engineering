REVIEWS = {
    "REVIEW_MEMORY": "Review JVM heap and memory limits",
    "REVIEW_STARTUP": "Review startup configuration",
    "REVIEW_IMAGE": "Review image digest and registry",
    "REVIEW_RESOURCES": "Review requests, limits and quota",
    "REVIEW_PROBES": "Review health probe configuration",
    "REVIEW_RESTARTS": "Review termination history",
    "REVIEW_ENDPOINTS": "Review service and network policy",
    "REVIEW_PERFORMANCE": "Review CPU throttling and latency"
}

def propose(advice):
    if advice.get("status") != "REVIEW_REQUIRED":
        return None

    action = advice["recommendation"]["action"]

    if action not in REVIEWS:
        raise ValueError("Remediation not allowed")

    return {
        "title": "SRE review: " + action,
        "type": "GITOPS_PR_PROPOSAL",
        "review": REVIEWS[action],
        "repository_path": "gitops/applications/",
        "required_checks": [
            "Verify incident evidence",
            "Validate resource quota",
            "Validate Kyverno policies",
            "Render Helm manifests",
            "Run performance regression tests"
        ],
        "approval_required": True,
        "auto_apply": False,
        "auto_merge": False,
        "repository_modified": False
    }
