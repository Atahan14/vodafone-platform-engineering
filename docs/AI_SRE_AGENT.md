# Bonus 08 - AI SRE Agent

## Amaç

Kubernetes ve Prometheus verilerini analiz eden,
incident tespiti yapan ve insan onaylı GitOps
remediation önerileri üreten AI destekli SRE prototipi.

## Teknoloji

- Python 3.12 ve standard library
- Kubernetes API
- Prometheus / PromQL
- Gemini 3.1 Flash-Lite
- Kubernetes RBAC
- GitOps ve Kyverno
- unittest

## Mimari

Kubernetes + Prometheus
  -> Read-only Collector
  -> Deterministic Diagnosis Engine
  -> Data Sanitization
  -> Gemini LLM
  -> Output Validation
  -> GitOps Remediation Proposal
  -> Human Approval

LLM doğrudan Kubernetes veya GitHub erişimine sahip değildir.

## Güvenlik

- ServiceAccount erişimi dev ve prod ile sınırlıdır.
- Secret, pod silme, deployment patch ve exec yasaktır.
- Collector admin kubeconfig kullanmaz.
- Kısa ömürlü ServiceAccount token Git dışında tutulur.
- LLM yalnızca incident kategorilerini ve sayılarını alır.
- Ham loglar, IP adresleri ve pod isimleri gönderilmez.
- Model çıktısı allowlist ile doğrulanır.
- Yetkisiz komutlar ve ek JSON alanları reddedilir.
- Otomatik apply, push ve merge yapılmaz.
- API hatasında HUMAN_HANDOVER üretilir.

## Doğrulama sonuçları

| Test | Sonuç |
|---|---|
| RBAC | 10/10 PASS |
| Diagnosis unit tests | 10/10 PASS |
| Guardrails unit tests | 5/5 PASS |
| Restricted ServiceAccount | PASS |
| Kubernetes collector | 5 pod |
| Prometheus collector | 5 metric categories |
| Healthy cluster report | HEALTHY |
| Gemini generation | PASS |
| End-to-end synthetic incident | PASS |
| GitOps patch validation | PASS |
| GitOps configuration unchanged | PASS |

Evidence: docs/demo/evidence/bonus-08/

## Çalıştırma

Ön koşullar:

- Aktif Kubernetes cluster ve Prometheus.
- sre-agent/manifests/rbac.yaml uygulanmış olmalı.
- Kısıtlı kubeconfig:
  ~/.config/vf-sre-agent/kubeconfig
- Prometheus localhost port-forward: 19090.
- LLM analizi için GEMINI_API_KEY environment variable.

Komutlar:

    python3 sre-agent/src/agent.py

    python3 sre-agent/src/demo_incident.py

    python3 sre-agent/src/proposal.py

    PYTHONPATH=sre-agent/src python3 -m unittest discover -s sre-agent/tests -v

## Sınırlamalar

- Host üzerinde çalışan CLI prototipidir.
- In-cluster deployment ve process izolasyonu yoktur.
- Prometheus erişimi port-forward üzerinden sağlanır.
- Incident testleri sentetik verilerle gerçekleştirilmiştir.
- Gerçek cluster üzerinde incident oluşturulmamıştır.
- Ham log analizi ve event korelasyonu uygulanmamıştır.
- Metrik güncellik ve kapsam kontrolleri sınırlıdır.
- LLM kategori seçimi yapar; kesin kök neden kanıtlamaz.
- GitOps patch örneği yalnızca DEV orders-api içindir.
- Gerçek GitHub PR oluşturulmaz.
- Patch uygulanabilirliği doğrulanmıştır.
- Önerilen JVM ayarının runtime etkisi ölçülmemiştir.

## Production yaklaşımı

Dedicated agent workload, NetworkPolicy, workload identity,
token rotation, scoped metrics access, audit logging,
human-approved pull requests ve incident feedback
mekanizması ile geliştirilmelidir.
