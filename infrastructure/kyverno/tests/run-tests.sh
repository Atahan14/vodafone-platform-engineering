#!/usr/bin/env bash
set -uo pipefail

cd "$(dirname "$0")"
PASS=0
FAIL=0

test_policy() {
    local file="$1" expected="$2" policy="${3:-}"
    local output rc=0

    output=$(kubectl create --dry-run=server -f "$file" 2>&1) || rc=$?

    echo "========== $file =========="
    echo "$output"

    if [[ "$expected" == ALLOW && "$rc" == 0 ]] ||
       [[ "$expected" == DENY && "$rc" != 0 &&
          "$output" == *"$policy"* ]]; then
        echo "RESULT: PASS ($expected)"
        PASS=$((PASS+1))
    else
        echo "RESULT: FAIL (expected $expected)"
        FAIL=$((FAIL+1))
    fi
}

test_policy compliant-deployment.json ALLOW
test_policy invalid-uid.json DENY require-runtime-identity
test_policy writable-root.json DENY require-container-security
test_policy excessive-cpu.json DENY require-resource-budget
test_policy excessive-memory.json DENY require-resource-budget
test_policy latest-image.json DENY disallow-latest-tag
test_policy missing-resources.json DENY require-resource-budget
test_policy invalid-seccomp.json DENY require-seccomp
test_policy uid-override.json DENY require-runtime-identity

echo "========== SUMMARY =========="
echo "PASS=$PASS FAIL=$FAIL"
[[ "$FAIL" == 0 ]]
