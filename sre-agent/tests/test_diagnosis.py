import unittest
from diagnosis import diagnose

def pod(phase="Running", reason=None,
        termination=None, ready=True, restarts=0):
    return {
        "namespace": "prod",
        "name": "orders-api-test",
        "phase": phase,
        "containers": [{
            "name": "orders-api",
            "ready": ready,
            "restarts": restarts,
            "reason": reason,
            "last_termination": termination
        }]
    }

class DiagnosisTests(unittest.TestCase):
    def test_healthy(self):
        self.assertEqual(diagnose([pod()], {}), [])

    def test_oom(self):
        result = diagnose([pod(termination="OOMKilled")], {})
        self.assertEqual(result[0]["category"], "Memory")

    def test_crashloop(self):
        result = diagnose([pod(reason="CrashLoopBackOff")], {})
        self.assertEqual(result[0]["category"], "Application")

    def test_image_pull(self):
        result = diagnose([pod(reason="ImagePullBackOff")], {})
        self.assertEqual(result[0]["category"], "Image")

    def test_pending(self):
        result = diagnose([pod(phase="Pending")], {})
        self.assertEqual(result[0]["category"], "Scheduling")

    def test_readiness(self):
        result = diagnose([pod(ready=False)], {})
        self.assertEqual(result[0]["category"], "Readiness")

    def test_restarts(self):
        result = diagnose([pod(restarts=5)], {})
        self.assertEqual(result[0]["category"], "Stability")

    def test_availability(self):
        metrics = {"availability": [{
            "metric": {"pod": "orders-api"},
            "value": [0, "0"]
        }]}
        result = diagnose([], metrics)
        self.assertEqual(result[0]["category"], "Availability")

    def test_latency(self):
        metrics = {"latency_p95": [{
            "metric": {"namespace": "prod"},
            "value": [0, "1.75"]
        }]}
        result = diagnose([], metrics)
        self.assertEqual(result[0]["category"], "Latency")

    def test_human_approval(self):
        result = diagnose([pod(
            reason="CrashLoopBackOff",
            termination="OOMKilled",
            ready=False,
            restarts=5
        )], {})
        self.assertTrue(result)
        self.assertTrue(all(
            f["approval_required"] for f in result
        ))

if __name__ == "__main__":
    unittest.main()
