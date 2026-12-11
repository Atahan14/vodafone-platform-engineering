#!/usr/bin/env python3

import argparse
import re
import json
import sys
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[2]
PLATFORM = ROOT / "platform"
APPLICATIONS = ROOT / "gitops/applications"


def load_yaml(path):
    return yaml.safe_load(Path(path).read_text())


def load_descriptor(path):
    data = load_yaml(path)
    schema = json.loads(
        (PLATFORM / "schema/application.schema.json").read_text()
    )
    Draft202012Validator(schema).validate(data)
    return data


def validate(path):
    data = load_descriptor(path)
    print(f"VALID: {data['metadata']['name']}")


def render_values(data):
    name = data["metadata"]["name"]
    spec = data["spec"]

    resources = load_yaml(
        PLATFORM / "profiles/resources.yaml"
    )[spec["size"]]

    runtime = load_yaml(
        PLATFORM / "profiles/runtimes.yaml"
    )[spec["type"]]

    return {
        "replicaCount": 1,
        "image": {
            "repository": f"ghcr.io/atahan14/{name}",
            "tag": "",
            "digest": "",
            "pullPolicy": "IfNotPresent",
        },
        "imagePullSecrets": [{"name": "ghcr-pull"}],
        "app": {
            "type": spec["type"],
            "environment": "dev",
        },
        "containerPort": spec["port"],
        "resources": resources,
        "probes": runtime["probes"],
        "writablePaths": runtime["writablePaths"],
        "networkPolicy": {
            "enabled": True,
            "ingress": [],
        },
    }


def generate(path, digest=None):
    data = load_descriptor(path)
    name = data["metadata"]["name"]
    target = APPLICATIONS / name

    if data["spec"].get("productionEnabled", False):
        raise ValueError("Production requires separate approval")

    if target.exists():
        raise ValueError(f"Application already exists: {name}")

    if not digest or not re.fullmatch(
        r"sha256:[a-f0-9]{64}", digest
    ):
        raise ValueError("Valid immutable image digest required")

    values = render_values(data)
    values["image"]["digest"] = digest
    target.mkdir(parents=True)

    discovery = {
        "name": name,
        "productionEnabled": False,
    }

    (target / "platform.yaml").write_text(
        yaml.safe_dump(discovery, sort_keys=False)
    )

    (target / "dev-values.yaml").write_text(
        yaml.safe_dump(values, sort_keys=False)
    )

    (target / "descriptor.yaml").write_text(
        yaml.safe_dump(data, sort_keys=False)
    )

    print(f"Generated GitOps files: {target}")


def render_workflow(data):
    name = data["metadata"]["name"]
    runtime = load_yaml(
        PLATFORM / "profiles/runtimes.yaml"
    )[data["spec"]["type"]]["ciRuntime"]

    return {
        "name": f"{name} CI",
        "on": {
            "workflow_dispatch": {},
            "push": {
                "branches": ["main"],
                "paths": [
                    f"apps/{name}/**",
                    f".github/workflows/{name}.yml",
                    ".github/workflows/reusable-ci.yml",
                ],
            },
            "pull_request": {
                "paths": [
                    f"apps/{name}/**",
                    ".github/workflows/**",
                ],
            },
        },
        "concurrency": {
            "group": "ci-" + name + "-${{ github.ref }}",
            "cancel-in-progress": True,
        },
        "permissions": {
            "contents": "write",
            "packages": "write",
        },
        "jobs": {
            "ci": {
                "uses": "./.github/workflows/reusable-ci.yml",
                "with": {
                    "app": name,
                    "runtime": runtime,
                    "context": f"apps/{name}",
                },
            },
        },
    }


def list_apps():
    for path in sorted(APPLICATIONS.glob("*/platform.yaml")):
        data = load_yaml(path)
        prod = data.get("productionEnabled", False)
        print(f"{data['name']:25} DEV=yes PROD={prod}")


def main():
    parser = argparse.ArgumentParser(prog="platformctl")
    commands = parser.add_subparsers(dest="command", required=True)

    for command in ("validate", "render", "generate", "workflow"):
        sub = commands.add_parser(command)
        sub.add_argument("descriptor")
        if command == "generate":
            sub.add_argument("--digest", required=True)

    commands.add_parser("list")
    args = parser.parse_args()

    try:
        if args.command == "validate":
            validate(args.descriptor)
        elif args.command == "render":
            print(yaml.safe_dump(
                render_values(load_descriptor(args.descriptor)),
                sort_keys=False
            ))
        elif args.command == "generate":
            generate(args.descriptor, args.digest)
        elif args.command == "workflow":
            print(yaml.safe_dump(
                render_workflow(load_descriptor(args.descriptor)),
                sort_keys=False
            ))
        elif args.command == "list":
            list_apps()
        return 0
    except Exception as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
