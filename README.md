# Vodafone | DevOps Platform Engineering Case

**Atahan Hacoğulları — DevOps Engineer**

## Proje özeti

Bu çalışmada güvenli, ölçülebilir ve ölçeklenebilir
bir Platform Engineering altyapısı geliştirdim.

Amacım yalnızca iki uygulamayı Kubernetes üzerinde
çalıştırmak değil; 300 uygulamaya ölçeklenebilecek
standart bir deployment modeli oluşturmaktı.

Containerization, GitOps, Performance Engineering,
DevSecOps ve self-service platform süreçlerini
uçtan uca uyguladım.

## Öne çıkan sonuçlar

| Metrik | Sonuç |
|---|---|
| En yüksek geçen yük testi | 5 RPS -> 30 RPS |
| Kapasite iyileştirmesi | 6 kat |
| Final image HIGH/CRITICAL | 0 / 0 |
| ArgoCD Applications | 8/8 Synced ve Healthy |
| Kyverno dry-run testleri | 14/14 |
| AI Agent RBAC testleri | 10/10 |
| AI Agent unit testleri | 15/15 |
| Bonus geliştirmeleri | 8/8 |

Sonuçlar laboratuvar ölçümleridir.
Production kapasite garantisi değildir.

## Sistem mimarisi

```mermaid
flowchart LR
    A[Developer] --> B[GitHub]
    B --> C[Reusable CI]
    C --> D[Security Gates]
    D --> E[GHCR]
    C --> F[GitOps]
    F --> G[ArgoCD]
    E --> H[DEV]
    G --> H
    H --> I[Performance Gate]
    I --> J[Promotion PR]
    J --> F
    G --> K[PROD]
    E --> K
    K --> L[Prometheus]
    L --> M[Grafana]
    L --> N[AI SRE Agent]
    N --> O[Human Review]
```

DEV ve PROD ayrı namespace'lerde çalışmaktadır.
CI pipeline cluster'a doğrudan deployment yapmaz.
ArgoCD, Git üzerindeki hedef durumu uygular.

## Ana görevler

| Görev | Uyguladığım çözüm |
|---|---|
| Task 1 | Multi-stage build, non-root, image optimizasyonu |
| Task 2 | Helm, ApplicationSet, GitOps, promotion ve rollback |
| Task 3 | k6, kapasite analizi, HPA ve rollout deneyleri |
| Task 4 | Reusable GitHub Actions, GHCR ve security gates |
| Task 5 | platform.yaml, platformctl ve self-service onboarding |

Ortak Helm chart ile uygulama deployment standartlarını
merkezi olarak yönettim.

DEV ortamında doğrulanan image digest değerini
yeniden build etmeden PROD ortamına taşıdım.

Güvenlik ve kaynak kontrollerini Helm, CI,
Kyverno, ResourceQuota ve NetworkPolicy
katmanlarında uyguladım.

## Performance Engineering

| API CPU | Web CPU | RPS | p95 | Sonuç |
|---|---|---:|---:|---|
| 250m | 250m | 5 | 210.84 ms | PASS |
| 250m | 250m | 6 | 501.49 ms | FAIL |
| 750m | 250m | 10 | 992.53 ms | FAIL |
| 750m | 500m | 10 | 57.78 ms | PASS |
| 750m | 500m | 25 | 437.85 ms | PASS |
| 750m | 500m | 30 | 1500 ms | FAIL |
| 750m | 750m | 30 | 283.60 ms | PASS |

SLO: p95 < 500 ms, business success >= %99.

CPU throttling ve kaynak kullanımını inceleyerek
darboğazları belirledim.

30 RPS testinde 3601/3601 başarılı istek ölçtüm.
Dropped iteration oluşmadı.

HPA spike ve zero-downtime deneylerinde tüm
hedefleri karşılayamadım. Başarısız deneyleri,
ölçümleri ve nedenlerini repository'de korudum.

Detaylar: [Performance Engineering](docs/PERFORMANCE.md)

## Bonus geliştirmeleri

| Bonus | Uygulama |
|---|---|
| B1 | Prometheus, Grafana ve alert rules |
| B2 | CI ve PostSync performance gate |
| B3 | Platformctl CLI ve otomatik onboarding |
| B4 | Kyverno admission policies |
| B5 | Jenkins Shared Library |
| B6 | Argo Rollouts canary ve automated analysis |
| B7 | JMeter ve k6 karşılaştırması |
| B8 | Read-only AI SRE Agent ve GitOps önerisi |

Bonus çalışmalarında pozitif ve negatif senaryoları
mümkün olan yerlerde doğruladım.

Jenkins Shared Library statik olarak doğrulandı.
Jenkins runtime testi gerçekleştirilmedi.

AI SRE Agent otomatik remediation uygulamaz.
İnsan incelemesi için değişiklik önerisi üretir.

## Teknik dokümantasyon

| Doküman | Bağlantı |
|---|---|
| Orijinal case gereksinimleri | [Case](docs/CASE_REQUIREMENTS.md) |
| Container optimizasyonu | [Images](docs/IMAGES.md) |
| Performans deneyleri | [Performance](docs/PERFORMANCE.md) |
| CI/CD mimarisi | [CI/CD](docs/CI_CD.md) |
| Platform tasarımı | [Platform Design](docs/PLATFORM_DESIGN.md) |
| Monitoring | [Observability](docs/OBSERVABILITY.md) |
| Performance Gate | [Gate](docs/PERFORMANCE_GATE.md) |
| Kyverno | [Policies](docs/KYVERNO.md) |
| Canary deployment | [Rollouts](docs/ARGO_ROLLOUTS.md) |
| JMeter ve k6 | [Comparison](docs/JMETER_K6.md) |
| AI SRE Agent | [Agent](docs/AI_SRE_AGENT.md) |
| AI kullanım raporu | [AI Usage](docs/AI_KULLANIMI.md) |
| Jenkins | [Shared Library](jenkins/README.md) |
| Teknik kanıtlar | [Evidence](docs/demo/evidence/) |
| Image kanıtları | [Image Evidence](evidence/) |

## Canlı demo

Teknik görüşmede kendi laboratuvar ortamım üzerinden
Grafana, Prometheus, ArgoCD ve uygulamaları göstereceğim.

Monitoring servisleri internete açık değildir.

Her komut ayrı terminalde çalıştırılır.

    kubectl port-forward -n monitoring svc/monitoring-grafana 3000:80

    kubectl port-forward -n monitoring svc/monitoring-kube-prometheus-prometheus 9090:9090

    kubectl port-forward -n argocd svc/argocd-server 8080:443

Kontrollü yük testi:

    bash perf/run-load.sh 5

## Sınırlamalar

- Laboratuvar tek node kind cluster üzerinde çalışmaktadır.
- Branch protection ve zorunlu bağımsız PROD onayı yoktur.
- HPA spike SLO hedefi tam karşılanmamıştır.
- Business seviyesinde zero-downtime sağlanamamıştır.
- Jenkins runtime doğrulaması yapılmamıştır.
- Canary trafik dağılımı replica-based çalışmaktadır.
- Monitoring verileri kalıcı disk üzerinde tutulmamaktadır.
- JMeter image güvenlik bulguları lab kapsamında kabul edilmiştir.
- AI Agent otomatik PR açmaz veya remediation uygulamaz.

## Yapsaydım nasıl yapardım?

Production ortamında aşağıdaki geliştirmeleri önceliklendirirdim:

- Highly available Kubernetes ve ArgoCD
- Merkezi secret yönetimi ve otomatik rotation
- Image signing, SBOM ve provenance doğrulaması
- Zorunlu promotion approval ve branch protection
- Kalıcı monitoring ve merkezi log yönetimi
- Traffic-based canary deployment
- Business SLO tabanlı autoscaling
- Merkezi Developer Portal
- İnsan onaylı AI SRE workflow

Platform bileşenlerini versiyonlayarak ekipleri
kontrollü dalgalar halinde yeni mimariye taşırdım.

## Kurulum ve yeniden üretilebilirlik

Laboratuvar ortamı:

- Ubuntu 24.04 LTS
- 4 vCPU, 8 GB RAM
- Docker, kind, kubectl ve Helm
- Kubernetes 1.37
- ArgoCD 3.6.4

Cluster oluşturma:

    kind create cluster --config infrastructure/kind/cluster.yaml

Helm bileşenleri:

- ArgoCD: 10.20.6
- Sealed Secrets: 2.22.0
- Metrics Server: 3.14.0
- Traefik: 43.1.0
- Prometheus Stack: 96.2.1
- Kyverno: 3.10.0
- Argo Rollouts: 2.44.0

Altyapı tanımları infrastructure/ altında,
GitOps tanımları gitops/ altında bulunmaktadır.

Yeni cluster için Sealed Secrets yeniden üretilmeli,
repository ve registry erişimleri yapılandırılmalıdır.
Metrics Server kind uyumlu TLS ayarı gerektirir.

Mevcut ApplicationSet SSH repository erişimi kullanır.
Public HTTPS erişimine uyarlanabilir.

Performance runner mevcut warmup Job ve ConfigMap
tanımlarına bağımlıdır.

Temiz ortamda 30 dakikalık uçtan uca kurulum
süresi doğrulanmamıştır.
