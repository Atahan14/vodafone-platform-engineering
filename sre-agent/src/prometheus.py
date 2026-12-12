import json
import urllib.request
import urllib.parse

BASE_URL = "http://127.0.0.1:19090"

QUERIES = {
    "availability":
        'up{namespace=~"dev|prod",service="orders-api"}',
    "cpu":
        'sum by(namespace,pod)(rate(container_cpu_usage_seconds_total{namespace=~"dev|prod",container!="",container!="POD"}[2m]))',
    "memory":
        'sum by(namespace,pod)(container_memory_working_set_bytes{namespace=~"dev|prod",container!="",container!="POD"})',
    "latency_p95":
        'histogram_quantile(0.95,sum by(namespace,le)(rate(http_server_requests_seconds_bucket{namespace=~"dev|prod"}[2m])))',
    "restarts":
        'kube_pod_container_status_restarts_total{namespace=~"dev|prod"}'
}

def query(name):
    if name not in QUERIES:
        raise ValueError("Query not allowed")
    params = urllib.parse.urlencode({
        "query": QUERIES[name]
    })
    url = BASE_URL + "/api/v1/query?" + params
    with urllib.request.urlopen(url, timeout=15) as r:
        data = json.load(r)
    if data["status"] != "success":
        raise RuntimeError("Prometheus query failed")
    return data["data"]["result"]

if __name__ == "__main__":
    for name in QUERIES:
        print(json.dumps({
            "metric": name,
            "result": query(name)
        }))
