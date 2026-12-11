#!/usr/bin/env bash
set -euo pipefail

APP="$1"
REPO="$2"
TAG="$3"
DIGEST="$4"
FILE="gitops/applications/$APP/dev-values.yaml"

git config user.name "github-actions[bot]"
git config user.email "41898282+github-actions[bot]@users.noreply.github.com"

for ATTEMPT in 1 2 3 4 5; do
    git fetch origin main
    git checkout -B main origin/main

    if ! git diff --quiet "$GITHUB_SHA" origin/main -- "apps/$APP" .github/workflows scripts/ci charts/platform-app; then
        echo "Source or build configuration changed; skipping stale deployment"
        exit 0
    fi

    export REPO TAG DIGEST
    yq -i '
      .image.repository = strenv(REPO) |
      .image.tag = strenv(TAG) |
      .image.digest = strenv(DIGEST)
    ' "$FILE"

    git add "$FILE"
    git diff --cached --quiet && exit 0

    git commit -m "deploy(dev): update $APP to $TAG"

    if git push origin HEAD:main; then
        exit 0
    fi

    sleep 5
done

echo "GitOps update failed after five attempts"
exit 1
