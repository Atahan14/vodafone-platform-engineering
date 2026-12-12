import json
import difflib
from pathlib import Path

def generate_proposal():
    evidence = Path(
        "docs/demo/evidence/bonus-08/end-to-end-incident.json"
    )
    report = json.loads(evidence.read_text())

    advice = report["ai_advice"]
    if advice["status"] != "REVIEW_REQUIRED":
        raise ValueError("No approved review category")

    if advice["recommendation"]["action"] != "REVIEW_MEMORY":
        raise ValueError("Unsupported proposal action")

    path = Path("gitops/applications/orders-api/dev-values.yaml")
    original = path.read_text()

    if "JAVA_TOOL_OPTIONS" in original:
        raise ValueError("Existing JVM options require manual review")

    if original.count("\nenv:\n") != 1:
        raise ValueError("Unexpected YAML structure")

    proposed = original.replace(
        "\nenv:\n",
        '\nenv:\n  - name: JAVA_TOOL_OPTIONS\n'
        '    value: "-XX:MaxRAMPercentage=60.0"\n',
        1
    )

    return "".join(difflib.unified_diff(
        original.splitlines(keepends=True),
        proposed.splitlines(keepends=True),
        fromfile="a/" + str(path),
        tofile="b/" + str(path)
    ))

if __name__ == "__main__":
    print(generate_proposal(), end="")
