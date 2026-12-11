#!/usr/bin/env bash
set -euo pipefail

APP="$1"
DIR="gitops/applications/$APP"
DESCRIPTOR="apps/$APP/platform.yaml"

if [[ -f "$DIR/dev-values.yaml" ]]; then
    echo "Using existing GitOps values"
else
    test -f "$DESCRIPTOR"
    test "$(yq '.metadata.name' "$DESCRIPTOR")" = "$APP"
    test "$(yq '.spec.productionEnabled // false' "$DESCRIPTOR")" = "false"
    mkdir -p "$DIR"
    python scripts/platform/platformctl.py render \
        "$DESCRIPTOR" > "$DIR/dev-values.yaml"
fi

# Temporary image tag for manifest validation only.
if [[ -z "$(yq '.image.digest // ""' "$DIR/dev-values.yaml")" ]]; then
    yq -i '.image.tag = "validation-only"' "$DIR/dev-values.yaml"
fi
