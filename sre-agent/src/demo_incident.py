import json
from diagnosis import diagnose
from advisor import advise
from remediation import propose

pods = [{
    "namespace": "prod",
    "name": "synthetic-orders-api",
    "phase": "Running",
    "containers": [{
        "name": "orders-api",
        "ready": False,
        "restarts": 5,
        "reason": "CrashLoopBackOff",
        "last_termination": "OOMKilled"
    }]
}]

findings = diagnose(pods, {})
advice = advise(findings)

print(json.dumps({
    "scenario": "synthetic-java-oom",
    "synthetic": True,
    "findings": findings,
    "ai_advice": advice,
    "remediation": propose(advice),
    "cluster_modified": False
}, indent=2))
