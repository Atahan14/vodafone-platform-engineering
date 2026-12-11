import json
from pathlib import Path

panels = []

def panel(title, query, unit, legend=""):
    i = len(panels)
    panels.append({
        "id": i + 1,
        "title": title,
        "type": "timeseries",
        "datasource": {"type": "prometheus"},
        "gridPos": {
            "h": 8, "w": 12,
            "x": (i % 2) * 12,
            "y": (i // 2) * 8
        },
        "targets": [{
            "refId": "A",
            "expr": query,
            "legendFormat": legend
        }],
        "fieldConfig": {
            "defaults": {"unit": unit},
            "overrides": []
        }
    })

ns = 'namespace=~"$namespace"'
app = ns + ',service="orders-api"'
ctr = ns + ',container=~"orders-api|web-portal|demo-app"'
http = app + ',uri=~"/api/.*"'

panel("Application Availability",
      'up{' + app + '}', "none", "{{namespace}}")

panel("API Request Rate",
      'sum by(namespace)(rate(http_server_requests_seconds_count{' + http + '}[2m]))',
      "reqps", "{{namespace}}")

panel("API P95 Latency",
      'histogram_quantile(0.95,sum by(le,namespace)(rate(http_server_requests_seconds_bucket{' + http + '}[2m])))*1000',
      "ms", "{{namespace}}")

panel("API HTTP 5xx Rate",
      'sum by(namespace)(rate(http_server_requests_seconds_count{' + http + ',status=~"5.."}[2m])) or 0*sum by(namespace)(rate(http_server_requests_seconds_count{' + http + '}[2m]))',
      "reqps", "{{namespace}}")

panel("CPU Usage",
      'sum by(namespace,pod)(rate(container_cpu_usage_seconds_total{' + ctr + '}[2m]))*1000',
      "none", "{{pod}} (mCPU)")

panel("CPU Throttling",
      '100*sum by(namespace,pod)(rate(container_cpu_cfs_throttled_periods_total{' + ctr + '}[2m]))/sum by(namespace,pod)(rate(container_cpu_cfs_periods_total{' + ctr + '}[2m]))',
      "percent", "{{pod}}")

panel("Container Memory",
      'sum by(namespace,pod)(container_memory_working_set_bytes{' + ctr + '})',
      "bytes", "{{pod}}")

panel("JVM Heap",
      'sum by(namespace,pod)(jvm_memory_used_bytes{' + app + ',area="heap"})',
      "bytes", "{{pod}}")

panel("HPA Current Replicas",
      'kube_horizontalpodautoscaler_status_current_replicas{' + ns + '}',
      "none", "{{horizontalpodautoscaler}}")

panel("Container Restarts",
      'kube_pod_container_status_restarts_total{' + ctr + '}',
      "none", "{{pod}}")

dashboard = {
    "uid": "vf-platform-observability",
    "title": "Vodafone - Platform Engineering",
    "tags": ["vodafone", "platform", "sre"],
    "schemaVersion": 39,
    "refresh": "15s",
    "time": {"from": "now-15m", "to": "now"},
    "templating": {"list": [{
        "name": "namespace",
        "type": "custom",
        "query": "dev,prod",
        "current": {"text": "prod", "value": "prod"}
    }]},
    "panels": panels
}

output = Path(__file__).parent / "dashboards/platform.json"
output.write_text(json.dumps(dashboard, indent=2) + "\n")
print(f"Generated {len(panels)} panels: {output}")
