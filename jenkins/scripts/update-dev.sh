#!/usr/bin/env bash
set -euo pipefail

test "${JENKINS_URL:-}" != ""
test "${BUILD_NUMBER:-}" != ""

APP="$1"
REPO="$2"
TAG="$3"
DIGEST="$4"
SOURCE_SHA="$5"

[[ "$APP" =~ ^[a-z][a-z0-9]*(-[a-z0-9]+)*$ ]]
[[ "$DIGEST" =~ ^sha256:[a-f0-9]{64}$ ]]
[[ "$SOURCE_SHA" =~ ^[a-f0-9]{40}$ ]]

FILE="gitops/applications/$APP/dev-values.yaml"

git config user.name "jenkins-platform[bot]"
git config user.email "jenkins-platform@users.noreply.github.com"

for ATTEMPT in 1 2 3 4 5; do
    git fetch origin main
    git checkout -B main origin/main

    if ! git diff --quiet "$SOURCE_SHA" origin/main -- \
        "apps/$APP" jenkins scripts/ci perf \
        charts/platform-app platform scripts/platform
    then
        echo "Stale build: GitOps update skipped"
        exit 0
    fi

    if [[ ! -f "$FILE" ]]; then
        python3 scripts/platform/platformctl.py generate \
          "apps/$APP/platform.yaml" --digest "$DIGEST"
    fi

    export REPO TAG DIGEST

    yq -i '
      .image.repository = strenv(REPO) |
      .image.tag = strenv(TAG) |
      .image.digest = strenv(DIGEST)
    ' "$FILE"

    git add "gitops/applications/$APP/"
    git diff --cached --quiet && exit 0

    git commit -m "deploy(dev): update $APP to $TAG"

    if git push origin HEAD:main; then
        exit 0
    fi

    git reset --hard origin/main
    git clean -fd -- "gitops/applications/$APP/"
    sleep 5
done

echo "GitOps update failed after five attempts"
exit 1
