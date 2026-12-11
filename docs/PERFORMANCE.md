# Task 03 - Performance Engineering

## 1. Executive Summary

The highest passing tested throughput increased from
5 RPS to 30 RPS, representing a 6x improvement.

Production resource budget:
- CPU limits: 2 vCPU
- Memory limits: 4 GiB

The optimized static configuration achieved:
- Throughput: approximately 30 RPS
- P95 latency: 283.60 ms
- Business success: 100%
- Dropped iterations: 0

This is the highest passing tested throughput,
not a proven absolute or long-term capacity limit.

## 2. Test Methodology

Load generation runs inside Kubernetes in the
dedicated loadtest namespace using k6.

Target:
http://web-portal.prod.svc.cluster.local:8080/

This isolates the application performance test
from external network and ingress variability.

Constant arrival rate is preferred over fixed VUs
for capacity testing because the offered request
rate remains independent of response latency.

Success criteria:
- P95 latency below 500 ms
- Business success at least 99%
- No dropped iterations
- Zero failed requests during rollout experiments

Business success validates the rendered order table,
rather than relying only on HTTP status codes.

Smoke, load, stress and spike scenarios are
available under perf/.

## 3. Experiment Results

All CPU changes were applied through GitOps.
Memory limits remained 512 MiB per application pod.

| ID | Hypothesis / Change | Target RPS | P95 ms | Business success | Result |
|---|---|---:|---:|---:|---|
| E01 | Baseline 250m/250m | 5 | 210.84 | 100% | PASS |
| E02 | Baseline capacity boundary | 6 | 501.49 | 100% | FAIL |
| E03 | Baseline higher load | 7 | 558.10 | 100% | FAIL |
| E04 | API CPU increased to 750m | 6 | 477.73 | 100% | PASS |
| E05 | API 750m / Web 250m | 10 | 992.53 | 100% | FAIL |
| E06 | Web CPU increased to 500m | 10 | 57.78 | 100% | PASS |
| E07 | Increased offered load | 15 | 93.35 | 100% | PASS |
| E08 | Increased offered load | 20 | 167.42 | 100% | PASS |
| E09 | Increased offered load | 25 | 437.85 | 100% | PASS |
| E10 | Capacity boundary | 30 | 1500.00 | 100% | FAIL |
| E11 | Web CPU increased to 750m | 30 | 283.60 | 100% | PASS |

E10 also recorded five dropped iterations.

The initial exploratory 10 RPS baseline failed
with approximately 3.71 seconds P95 latency,
170 dropped iterations and an API restart.

Early exploratory tests used weaker content checks.
Later experiments used rendered HTML table validation.

## 4. Bottleneck Analysis

At 10 RPS with API 750m and Web 250m:

- API throttled CPU periods: 1.40%
- Web throttled CPU periods: 38.39%

Increasing Web CPU to 500m reduced P95 latency
from 992.53 ms to 57.78 ms, a 94.18% reduction.

At 30 RPS with API 750m and Web 500m:

- API throttled CPU periods: 12.99%
- Web throttled CPU periods: 35.01%
- P95 latency: 1500 ms
- Dropped iterations: 5

Increasing Web CPU to 750m reduced P95 to
283.60 ms, an 81.09% reduction.

Node-level CPU utilization remained below
saturation during the sampled experiments.

These observations support container CPU quota
throttling as a major performance bottleneck.

The initial API restart was triggered by failed
liveness probes. CPU saturation is a plausible
contributing cause, not a conclusively isolated cause.

## 5. Horizontal Pod Autoscaling

Metrics Server was installed with insecure kubelet
TLS enabled for the local kind environment.

Production Web Portal HPA:
- Minimum replicas: 1
- Maximum replicas: 2
- CPU request and limit: 500m
- Final CPU utilization target: 35%

Orders API CPU request and limit: 750m.

Maximum steady-state production CPU: 1750m.
Maximum steady-state memory limits: 1536 MiB.

| HPA experiment | CPU target | P95 ms | Business success | Dropped |
|---|---:|---:|---:|---:|
| V1 | 60% | 821.06 | 100% | 0 |
| V2 | 35% | 764.97 | 100% | 0 |

Both experiments successfully scaled from one
to two replicas and preserved business success.

The observed interval between the first sampled
threshold violation and scale-out was approximately
16 seconds in both experiments.

P95 improved by approximately 6.83%, but both
spike experiments failed the latency SLO.

The lower CPU target did not conclusively prove
faster scale-out. No identical HPA-disabled spike
comparison was performed.

## 6. Rolling Updates Under Load

Both applications were updated through GitOps
while receiving approximately 18 RPS for 8 minutes.

The HPA maximum was temporarily restricted to one
replica to reserve CPU quota for rolling updates.

Updates were sequential because simultaneous surge
pods would exceed the production CPU quota.

| Metric | Initial rollout | Improved rollout |
|---|---:|---:|
| HTTP failures | 4 | 0 |
| Business failures | 18 corrected | 144 |
| Business success | 99.79% corrected | 98.33% |
| P95 latency | 716.53 ms | 494.70 ms |
| Dropped iterations | 0 | 3 |

The initial test exposed connection failures and
a k6 null-response-body parsing defect.

The shared Helm chart was extended with:
- Configurable lifecycle hooks
- PreStop delay of 10 seconds
- MinReadySeconds of 10 seconds
- Termination grace period of 60 seconds

RollingUpdate retained maxSurge 1 and
maxUnavailable 0.

The improved experiment eliminated HTTP failures
and reduced P95 latency by approximately 31%.

However, business success deteriorated and
three iterations were dropped.

Zero-downtime at the business transaction level
was NOT achieved.

The remaining business failures require further
request-level tracing and endpoint correlation.

The k6 failure accounting was corrected between
experiments, which limits direct comparability.

HPA capacity was restored after the experiment.

## 7. Scaling Performance Engineering to 300 Applications

Performance testing should be a shared platform
capability rather than an application-specific script.

Recommended operating model:

- Pull requests: lightweight smoke and regression tests.
- Main branch: automated baseline performance checks.
- Release candidates: representative load tests.
- Scheduled runs: stress, spike and endurance tests.
- Production: continuous SLO and error-budget monitoring.

Application teams own business-level success criteria.
The platform team owns reusable test infrastructure,
resource profiles, telemetry and execution standards.

Test results should be stored with:
- Git commit SHA
- Immutable image digest
- Resource configuration
- Test scenario and offered load
- Latency percentiles and business success
- CPU throttling, memory and restart metrics

Regression gates should compare equivalent workloads
and environments against an approved baseline.

Centralized dashboards should expose latency,
traffic, errors, saturation and scaling behavior.

## 8. Limitations and Next Steps

This environment is a single-node kind cluster
running on a four-vCPU virtual machine.

The measured throughput must not be extrapolated
directly to production infrastructure.

The highest passing static profile used 750m CPU
for both applications. The final HPA profile uses
750m for API and 500m per Web replica.

These are different operating configurations.

Further work would include:
- Longer endurance tests
- Distributed load generation
- JVM and application-level profiling
- OpenTelemetry distributed tracing
- Request-level rollout failure correlation
- Quota-aware deployment orchestration
- Production-like multi-node testing

At maximum HPA capacity, the current quota does
not permit an additional surge pod. A production
platform must explicitly coordinate scaling and
deployment resource reservations.

The local Docker bridge also required repair during
testing. This was a lab infrastructure incident,
not an established application bottleneck.

## 9. Evidence and Git History

Raw evidence:
[Task 03 evidence](demo/evidence/task-03/)

Performance scripts:
[Performance scenarios](../perf/)

| Commit | Description |
|---|---|
| [3d1f196](https://github.com/Atahan14/vodafone-platform-engineering/commit/3d1f196) | Initial k6 scenarios |
| [a34b72a](https://github.com/Atahan14/vodafone-platform-engineering/commit/a34b72a) | Exploratory baseline |
| [2d768d4](https://github.com/Atahan14/vodafone-platform-engineering/commit/2d768d4) | Baseline capacity boundary |
| [8f27100](https://github.com/Atahan14/vodafone-platform-engineering/commit/8f27100) | API CPU optimization |
| [da23a89](https://github.com/Atahan14/vodafone-platform-engineering/commit/da23a89) | Web CPU optimization |
| [53d059b](https://github.com/Atahan14/vodafone-platform-engineering/commit/53d059b) | Capacity experiments |
| [6545c6c](https://github.com/Atahan14/vodafone-platform-engineering/commit/6545c6c) | Successful 30 RPS result |
| [acbca59](https://github.com/Atahan14/vodafone-platform-engineering/commit/acbca59) | HPA implementation |
| [9e0e88e](https://github.com/Atahan14/vodafone-platform-engineering/commit/9e0e88e) | Initial spike results |
| [44b3adf](https://github.com/Atahan14/vodafone-platform-engineering/commit/44b3adf) | HPA target tuning |
| [98ea68b](https://github.com/Atahan14/vodafone-platform-engineering/commit/98ea68b) | Tuned spike evidence |
| [c491257](https://github.com/Atahan14/vodafone-platform-engineering/commit/c491257) | Initial rollout failures |
| [d9a3b6b](https://github.com/Atahan14/vodafone-platform-engineering/commit/d9a3b6b) | Lifecycle template fix |
| [9f60e54](https://github.com/Atahan14/vodafone-platform-engineering/commit/9f60e54) | Web lifecycle configuration |
| [0fd4bf6](https://github.com/Atahan14/vodafone-platform-engineering/commit/0fd4bf6) | Final rollout results |
| [10376f5](https://github.com/Atahan14/vodafone-platform-engineering/commit/10376f5) | HPA restoration |

## 10. Conclusion

The experiments demonstrated a sixfold improvement
in the highest passing tested throughput within
the production resource budget.

Autoscaling preserved business success during spikes,
but did not meet the latency objective.

Graceful termination eliminated observed HTTP
connection failures in the second rollout experiment,
but business-level zero-downtime remained unresolved.

Failed experiments are retained as engineering
evidence rather than excluded from the report.
