import json
import subprocess
from pathlib import Path

CFG = str(Path.home() / ".config/vf-sre-agent/kubeconfig")
NAMESPACES = ("dev", "prod")

def collect(resource, namespace):
    if namespace not in NAMESPACES:
        raise ValueError("Namespace not allowed")

    allowed = ("pods", "events", "deployments", "hpa")
    if resource not in allowed:
        raise ValueError("Resource not allowed")

    result = subprocess.run(
        ["kubectl", "--kubeconfig=" + CFG, "get", resource,
         "-n", namespace, "-o", "json"],
        capture_output=True, text=True,
        check=True, timeout=30
    )
    return json.loads(result.stdout)["items"]

def pod_summary(namespace):
    output = []
    for pod in collect("pods", namespace):
        status = pod.get("status", {})
        containers = []
        for c in status.get("containerStatuses", []):
            containers.append({
                "name": c["name"],
                "ready": c["ready"],
                "restarts": c["restartCount"],
                "reason": c.get("state", {}).get(
                    "waiting", {}).get("reason"),
                "last_termination": c.get(
                    "lastState", {}).get(
                    "terminated", {}).get("reason")
            })
        output.append({
            "namespace": namespace,
            "name": pod["metadata"]["name"],
            "phase": status.get("phase"),
            "containers": containers
        })
    return output

if __name__ == "__main__":
    for ns in NAMESPACES:
        print(json.dumps(pod_summary(ns), indent=2))
