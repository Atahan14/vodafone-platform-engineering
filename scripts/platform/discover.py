import json
from pathlib import Path

from platformctl import load_descriptor, load_yaml, PLATFORM

matrix = []

for path in sorted(Path("apps").glob("*/platform.yaml")):
    data = load_descriptor(path)
    name = data["metadata"]["name"]
    spec = data["spec"]

    if name != path.parent.name:
        raise ValueError(f"Directory mismatch: {path}")

    if spec.get("productionEnabled", False):
        raise ValueError("Production onboarding is forbidden")

    runtime = load_yaml(
        PLATFORM / "profiles/runtimes.yaml"
    )[spec["type"]]["ciRuntime"]

    matrix.append({
        "app": name,
        "runtime": runtime,
        "context": str(path.parent),
    })

print(json.dumps({"include": matrix}))
