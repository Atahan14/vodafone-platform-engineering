#!/bin/bash
set -euo pipefail

RPS="${1:-5}"
NAME="task03-${RPS}rps-$(date +%s)"
E="docs/demo/evidence/task-03/$NAME"
mkdir -p "$E"

kubectl get pods -n prod -o json > "$E/pods-before.json"

for APP in orders-api web-portal; do
  kubectl exec -n prod deploy/$APP -- \
    cat /sys/fs/cgroup/cpu.stat > "$E/$APP-cpu-before.txt"
done

kubectl get job task03-warmup -n loadtest -o json |
jq --arg name "$NAME" --arg rps "$RPS" '{
  apiVersion:"batch/v1",
  kind:"Job",
  metadata:{name:$name,namespace:"loadtest"},
  spec:{
    backoffLimit:0,
    activeDeadlineSeconds:210,
    template:{spec:.spec.template.spec}
  }
} | .spec.template.spec.containers[0].env |=
map(if .name=="RPS" then .value=$rps
elif .name=="DURATION" then .value="2m"
else . end)' > "$E/job.json"

kubectl create -f "$E/job.json"
echo "$NAME" > "$E/job-name.txt"
echo "$E" > /tmp/task03-current-test

for i in $(seq 1 48); do
  {
    date -u
    kubectl top nodes || true
    kubectl top pods -n prod || true
    kubectl top pods -n loadtest -l job-name="$NAME" || true
  } >> "$E/resource-usage.log" 2>&1

  STATUS=$(kubectl get job "$NAME" -n loadtest -o json |
    jq -r '.status.conditions[]? |
    select(.status=="True") | .type')

  if echo "$STATUS" | grep -Eq '^(Complete|Failed)$'; then
    break
  fi
  sleep 5
done

kubectl logs -n loadtest job/"$NAME" > "$E/k6.log"
kubectl get job "$NAME" -n loadtest -o json > "$E/job-result.json"
kubectl get pods -n prod -o json > "$E/pods-after.json"

for APP in orders-api web-portal; do
  kubectl exec -n prod deploy/$APP -- \
    cat /sys/fs/cgroup/cpu.stat > "$E/$APP-cpu-after.txt"
done

tail -60 "$E/k6.log"
kubectl get job "$NAME" -n loadtest
echo "Evidence: $E"
