import csv
import math
from pathlib import Path

base = Path("docs/demo/evidence/bonus-07")

for rps in (5, 15):
    path = base / f"jmeter-{rps}rps.log"
    content = path.read_text()
    raw = content.split("========== RESULTS CSV ==========")[1]
    raw = raw.split("========== JMETER LOG ==========")[0]
    rows = list(csv.DictReader(raw.strip().splitlines()))
    times = sorted(int(r["elapsed"]) for r in rows)
    total = len(rows)
    passed = sum(r["success"].lower() == "true" for r in rows)
    p95 = times[math.ceil(total * 0.95) - 1]
    rate = passed / total * 100
    gate = p95 < 500 and passed == total

    print(f"\n========== JMETER {rps} RPS ==========")
    print(f"Requests: {total}")
    print(f"Successful: {passed}")
    print(f"Failed: {total - passed}")
    print(f"Business success: {rate:.2f}%")
    print(f"Average: {sum(times)/total:.2f} ms")
    print(f"P95: {p95} ms")
    print(f"Max: {max(times)} ms")
    print(f"Gate: {'PASS' if gate else 'FAIL'}")
