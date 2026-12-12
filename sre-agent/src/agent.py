import json
from datetime import datetime, timezone
from collector import pod_summary, NAMESPACES
from prometheus import query, QUERIES
from diagnosis import diagnose
from advisor import advise
from remediation import propose

def main():
    pods = []
    metrics = {}
    errors = []

    for ns in NAMESPACES:
        try:
            pods.extend(pod_summary(ns))
        except Exception:
            errors.append("Kubernetes collection failed: " + ns)

    for name in QUERIES:
        try:
            metrics[name] = query(name)
            if not metrics[name]:
                errors.append("Missing metric: " + name)
        except Exception:
            errors.append("Prometheus collection failed: " + name)

    findings = diagnose(pods, metrics)
    advice = advise(findings)

    report = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "agent": "vf-sre-agent",
        "mode": "read-only",
        "status": "DEGRADED" if findings else
                  "UNKNOWN" if errors or not pods else "HEALTHY",
        "pods_inspected": len(pods),
        "metrics_collected": list(metrics),
        "collection_errors": errors,
        "findings": findings,
        "ai_advice": advice,
        "remediation": propose(advice),
        "automatic_remediation": False,
        "human_approval_required": True
    }

    print(json.dumps(report, indent=2))

if __name__ == "__main__":
    main()
