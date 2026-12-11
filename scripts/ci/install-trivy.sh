#!/usr/bin/env bash
set -euo pipefail

VERSION=0.77.0
ARCHIVE="trivy_${VERSION}_Linux-64bit.tar.gz"
BASE="https://github.com/aquasecurity/trivy/releases/download/v${VERSION}"

TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT
cd "$TMP"

curl -fSL --retry 3 -O "$BASE/$ARCHIVE"
curl -fSL --retry 3 -O "$BASE/trivy_${VERSION}_checksums.txt"

grep -F "$ARCHIVE" "trivy_${VERSION}_checksums.txt" |
  sha256sum -c -

tar -xzf "$ARCHIVE" trivy
sudo install -m 0755 trivy /usr/local/bin/trivy
trivy --version
