# Progressive Delivery — Argo Rollouts

## 1. Amaç

Platforma Prometheus destekli Canary Deployment,
otomatik promotion ve otomatik abort yetenekleri
kazandırılmıştır.

## 2. Teknoloji ve mimari

- Argo Rollouts: v1.11.0
- Helm Chart: 2.44.0
- ArgoCD: GitOps reconciliation
- Prometheus: Canary availability analizi
- Kyverno: Pod seviyesinde güvenlik politikaları
- Kubernetes: kind, tek node

Ortak platform-app Helm Chart hem Deployment
hem de Rollout kaynaklarını desteklemektedir.
Rollout kullanımı uygulama bazında opsiyoneldir.

## 3. Dosya yapısı

- infrastructure/argo-rollouts/values.yaml
- infrastructure/argo-rollouts/schemas/
- charts/platform-app/templates/deployment.yaml
- charts/platform-app/templates/rollout-migration.yaml
- charts/platform-app/templates/analysis-template.yaml
- gitops/applications/orders-api/dev-values.yaml

## 4. Migration stratejisi

Orders API DEV uygulaması workloadRef kullanılarak
Deployment modelinden Rollout modeline taşınmıştır.

Yeni Rollout sağlıklı hale geldikten sonra bağımsız
Rollout modeline geçilmiş ve eski Deployment
ArgoCD prune mekanizmasıyla kaldırılmıştır.

PruneLast=true ile silme işlemi son aşamaya alınmıştır.
Mevcut Rollout Pod'u migration sırasında korunmuştur.

Migration commit: 08c9c84

## 5. Canary stratejisi

- maxSurge: 1
- maxUnavailable: 0
- Canary weight: 50
- Pause: 30 saniye
- Analysis initial delay: 30 saniye
- Analysis interval: 15 saniye
- Analysis count: 3
- Failure limit: 0
- Final weight: 100

Prometheus sorgusu Canary Pod hash bilgisiyle
filtrelenmektedir. Stable Pod metrikleri analiz
sonucunu maskeleyemez.

Metrik bulunamadığında sorgu sıfır döndürür.
Prometheus sorgu hataları başarı olarak kabul edilmez.

## 6. Automatic Promotion testi

| Kontrol | Sonuç |
|---|---|
| Önceki stable hash | 6cbc786f55 |
| Yeni stable hash | 65b49856b9 |
| Prometheus ölçümleri | 1, 1, 1 |
| Başarılı ölçüm | 3/3 |
| AnalysisRun | Successful |
| Rollout | Healthy |
| Eski ReplicaSet | 0 replica |
| Yeni ReplicaSet | 1/1 Ready |

Manuel promotion yapılmamıştır.

Implementation commit: fc235fa
Evidence commit: 69cab3d

## 7. Automatic Abort testi

Minimum availability threshold geçici olarak
1 yerine 2 olarak tanımlanmıştır.

| Kontrol | Sonuç |
|---|---|
| Canary hash | 5d79b48cdc |
| Prometheus değeri | 1 |
| Minimum threshold | 2 |
| AnalysisRun | Failed |
| Rollout | Degraded |
| Abort | true |
| Başarısız ReplicaSet | 0 replica |
| Korunan stable hash | 65b49856b9 |

Controller otomatik abort gerçekleştirmiştir.
Stable Pod çalışmaya devam etmiştir.

Failure commit: 62c4e02
Evidence commit: aceab44

## 8. GitOps Recovery

Başarısız konfigürasyon git revert ile geri alınmıştır.
ArgoCD reconciliation sonrasında Rollout tekrar
Healthy durumuna dönmüştür.

Recovery commit: 9548ff7

Final durum:

- ArgoCD: 8/8 Synced ve Healthy
- Orders API DEV: 1/1 Ready
- Stable hash: 65b49856b9
- Current hash: 65b49856b9
- DEV Pod restart: 0
- PROD Deployment: 2/2 Ready

Başarısız AnalysisRun denetim kanıtı olarak korunmuştur.

## 9. Teknik kararlar ve sınırlamalar

- Canary testi yalnızca DEV ortamında uygulanmıştır.
- Yeni image yerine environment revision kullanılmıştır.
- Başarısızlık sentetik threshold ihlaliyle oluşturulmuştur.
- Availability analizi uygulama fonksiyonelliğini veya
  performansını tek başına garanti etmez.
- Canary replica tabanlıdır; kesin trafik oranı ölçülmemiştir.
- Sıfır kesinti yük testiyle doğrulanmamıştır.
- Tek node nedeniyle controller HA uygulanmamıştır.
- ArgoCD hard refresh bazı geçişlerde gerekli olmuştur.
- Controller Helm ile bootstrap edilmiştir.

## 10. Production geliştirme önerileri

- Traffic routing ile hassas Canary trafik dağılımı
- HTTP 5xx ve p95 latency tabanlı analiz
- Minimum request volume kontrolü
- Multi-window SLO değerlendirmesi
- Production promotion approval
- Controller HA ve merkezi alerting
- GitOps tabanlı controller lifecycle yönetimi

## 11. Evidence

Tüm migration, promotion, abort ve recovery kayıtları:

docs/demo/evidence/bonus-06/

Git geçmişinde başarılı ve başarısız deneyler
ayrı commit'ler halinde korunmuştur.
