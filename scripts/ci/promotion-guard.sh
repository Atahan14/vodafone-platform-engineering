#!/usr/bin/env bash
set -euo pipefail

APP="${1:?Application required}"
REV="${2:?Tested revision required}"
REPO="Atahan14/vodafone-platform-engineering"

case "$APP" in
  orders-api|web-portal) ;;
  *) echo "DENIED: Unknown application"; exit 1 ;;
esac

[[ "$REV" =~ ^[a-f0-9]{40}$ ]] || exit 1

git fetch origin main --quiet
git merge-base --is-ancestor "$REV" origin/main

CONTEXT="argocd/$APP-dev/post-deploy"

STATUS=$(gh api "repos/$REPO/commits/$REV/status" |
  jq -r --arg ctx "$CONTEXT" \
  '[.statuses[] | select(.context == $ctx)][0].state // "missing"')

if [[ "$STATUS" != "success" ]]; then
  echo "DENIED: PostSync status=$STATUS"
  exit 1
fi

DEV="gitops/applications/$APP/dev-values.yaml"
PROD="gitops/applications/$APP/prod-values.yaml"

TESTED=$(git show "$REV:$DEV" |
  yq '.image.repository + "@" + .image.digest')

CURRENT=$(git show "origin/main:$DEV" |
  yq '.image.repository + "@" + .image.digest')

CANDIDATE=$(yq '.image.repository + "@" + .image.digest' "$PROD")

[[ "$TESTED" =~ @sha256:[a-f0-9]{64}$ ]] || exit 1

if [[ "$TESTED" != "$CURRENT" || "$TESTED" != "$CANDIDATE" ]]; then
  echo "DENIED: Image identity mismatch"
  exit 1
fi

echo "APP: $APP"
echo "REVISION: $REV"
echo "POSTSYNC: $STATUS"
echo "IMAGE: $TESTED"
echo "PASS: Eligible for human promotion approval"
