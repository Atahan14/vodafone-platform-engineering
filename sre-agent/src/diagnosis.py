def diagnose(pods, metrics):
    findings = []

    def add(severity, category, target, evidence, action):
        findings.append({
            "severity": severity,
            "category": category,
            "target": target,
            "evidence": evidence,
            "recommended_action": action,
            "approval_required": True
        })

    for pod in pods:
        target = pod["namespace"] + "/" + pod["name"]

        if pod["phase"] == "Pending":
            add("WARNING", "Scheduling", target,
                "Pod Pending",
                "Inspect scheduling events and resource requests")

        for c in pod["containers"]:
            if c["last_termination"] == "OOMKilled":
                add("CRITICAL", "Memory", target,
                    "Previous termination: OOMKilled",
                    "Inspect memory limits and application heap")

            if c["reason"] == "CrashLoopBackOff":
                add("CRITICAL", "Application", target,
                    "CrashLoopBackOff",
                    "Inspect startup failure and configuration")

            if c["reason"] in ("ImagePullBackOff", "ErrImagePull"):
                add("CRITICAL", "Image", target,
                    c["reason"],
                    "Verify registry access and image digest")

            if not c["ready"]:
                add("WARNING", "Readiness", target,
                    "Container not ready",
                    "Inspect readiness probe and events")

            if c["restarts"] > 3:
                add("WARNING", "Stability", target,
                    "Restart count: " + str(c["restarts"]),
                    "Investigate termination history")

    for item in metrics.get("availability", []):
        if float(item["value"][1]) == 0:
            add("CRITICAL", "Availability",
                item["metric"].get("pod", "unknown"),
                "Prometheus scrape target down",
                "Inspect service endpoints and application health")

    for item in metrics.get("latency_p95", []):
        if float(item["value"][1]) > 0.5:
            add("WARNING", "Latency",
                item["metric"].get("namespace", "unknown"),
                "API p95 exceeds 500ms",
                "Inspect CPU throttling and request latency")

    return findings
