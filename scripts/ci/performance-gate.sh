#!/usr/bin/env bash
set -euo pipefail

APP="${1:?Application required}"
IMAGE="${2:?Candidate image required}"

case "$APP" in
  orders-api|web-portal) ;;
  *)
    echo "No orders performance contract for $APP"
    exit 0
    ;;
esac

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
NET="perf-gate-$$"
API="perf-api-$$"
WEB="perf-web-$$"

cleanup() {
  docker rm -f "$WEB" "$API" >/dev/null 2>&1 || true
  docker network rm "$NET" >/dev/null 2>&1 || true
}

trap cleanup EXIT
docker network create "$NET"

if [[ "$APP" == "orders-api" ]]; then
  API_IMAGE="$IMAGE"
  WEB_IMAGE="perf-dependency-web:local"
  docker build -t "$WEB_IMAGE" "$ROOT/apps/web-portal"
else
  WEB_IMAGE="$IMAGE"
  API_IMAGE="perf-dependency-api:local"
  docker build -t "$API_IMAGE" "$ROOT/apps/orders-api"
fi

docker run -d --name "$API" \
  --network "$NET" --network-alias orders-api \
  --user 1000750000:0 \
  --read-only --cap-drop ALL \
  --security-opt no-new-privileges \
  --cpus 0.75 --memory 512m \
  --tmpfs /tmp:rw,size=64m,mode=1777 \
  --tmpfs /app/cache:rw,size=32m,mode=1777 \
  -e APP_ENV=ci \
  -e CACHE_DIR=/app/cache \
  -e ORDERS_DB_PASSWORD=ci-placeholder \
  -p 127.0.0.1::8080 \
  "$API_IMAGE"

docker run -d --name "$WEB" \
  --network "$NET" --network-alias web-portal \
  --user 1000750000:0 \
  --read-only --cap-drop ALL \
  --security-opt no-new-privileges \
  --cpus 0.5 --memory 512m \
  --tmpfs /tmp:rw,size=64m,mode=1777 \
  --tmpfs /app/.next/cache:rw,size=64m,mode=1777 \
  -e APP_ENV=ci \
  -e ORDERS_API_URL=http://orders-api:8080 \
  -p 127.0.0.1::8080 \
  "$WEB_IMAGE"

wait_ready() {
  local name="$1" path="$2" address
  address=$(docker port "$name" 8080/tcp | head -1)
  for i in $(seq 1 90); do
    if curl -fsS --max-time 2 "http://$address$path" >/dev/null; then
      return 0
    fi
    sleep 2
  done
  docker logs "$name"
  return 1
}

wait_ready "$API" /actuator/health/readiness
wait_ready "$WEB" /api/health

docker run --rm --network "$NET" \
  -v "$ROOT/perf:/scripts:ro" \
  -e BASE_URL=http://web-portal:8080 \
  -e RPS=5 -e DURATION=30s \
  grafana/k6@sha256:3d8e5c7f1d53ec59408c2ffbd9943602a0985ffcbd4a2430ec00f3ffca89796e \
  run /scripts/load.js
