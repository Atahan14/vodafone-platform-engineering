# Platform Gözlemlenebilirliği - Bonus 01

## 1. Mimari ve Kullanılan Teknolojiler

- kube-prometheus-stack Helm Chart: 96.2.1
- Prometheus: Metrik toplama ve sorgulama
- Grafana: Görselleştirme ve dashboard yönetimi
- Alertmanager: Alarm yönetimi
- kube-state-metrics: Kubernetes nesne metrikleri
- node-exporter: Node seviyesinde sistem metrikleri
- Spring Boot Actuator ve Micrometer
- Metrik toplama aralığı: 15 saniye
- Veri saklama sınırı: 3 gün / 2 GB

Monitoring altyapısı versiyon kontrollü Helm values
dosyası üzerinden kurulmuştur.

ServiceMonitor, NetworkPolicy, Dashboard ve PrometheusRule
kaynakları platform-monitoring isimli ArgoCD Application
tarafından yönetilmektedir.

DEV ve PROD ortamlarının ağ izolasyonu korunmuş,
Prometheus için kontrollü erişim tanımlanmıştır.

## 2. Grafana Dashboard

Dashboard: Vodafone - Platform Engineering
UID: vf-platform-observability

Dashboard aşağıdaki 10 panelden oluşmaktadır:

1. Application Availability
2. API Request Rate
3. API P95 Latency
4. API HTTP 5xx Rate
5. CPU Usage
6. CPU Throttling
7. Container Memory
8. JVM Heap
9. HPA Current Replicas
10. Container Restarts

Namespace filtresi sayesinde DEV ve PROD ortamları
ayrı ayrı izlenebilmektedir.

Dashboard konfigürasyonu Git üzerinde saklanmakta
ve ArgoCD tarafından senkronize edilmektedir.

## 3. Performans ve Metrik Doğrulaması

Monitoring entegrasyonunun doğrulanması amacıyla
PROD Web Portal üzerinde k6 trafik testi yapılmıştır.

| Metrik | Ölçülen Sonuç |
|---|---|
| Hedef trafik | 5 RPS |
| Test süresi | 60 saniye |
| Toplam istek | 301 |
| Başarılı istek | 301 |
| Business success | %100 |
| HTTP hata oranı | %0 |
| Ortalama latency | 60.23 ms |
| P95 latency | 72.42 ms |
| Maksimum latency | 1.31 saniye |
| Gerçek throughput | 5.01 RPS |
| Dropped iterations | 0 |
| HTTP histogram series | 276 |
| ArgoCD Application | 7/7 Synced ve Healthy |

Tüm k6 threshold kontrolleri başarılı olmuştur.

Prometheus üzerinden geçmiş trafik ve histogram
verileri başarıyla sorgulanmış ve kaydedilmiştir.

Backend API latency ile k6 uçtan uca kullanıcı
latency değerleri farklı katmanları ölçmektedir.

Kanıt dosyaları: docs/demo/evidence/bonus-01/

## 4. Operasyonel Problem ve Kök Neden Analizi

Monitoring kurulumu sonrasında PROD Orders API
rollout işlemi Insufficient CPU hatasıyla karşılaşmıştır.

Node CPU kapasitesi: 4000m
Rezerve edilen CPU: 3400m
Kullanılabilir CPU rezervasyonu: 600m
Yeni pod CPU request: 750m
Eksik CPU rezervasyonu: 150m

Anlık CPU kullanımı düşük olmasına rağmen Kubernetes
Scheduler, CPU request rezervasyonlarına göre karar
verdiğinden yeni pod Pending durumunda kalmıştır.

Sorunun çözümü için monitoring kaynakları optimize edilmiştir.

| Bileşen | Önceki Request | Yeni Request |
|---|---|---|
| Prometheus | 200m | 50m |
| Grafana | 100m | 50m |
| Alertmanager | 50m | 25m |
| Toplam | 350m | 125m |

Toplam 225m CPU rezervasyonu serbest bırakılmıştır.

Helm upgrade sonrasında Orders API rollout işlemi
başarıyla tamamlanmıştır.

PROD ResourceQuota, uygulama kaynak profilleri,
HPA ve RollingUpdate stratejisi korunmuştur.

Bu deneyim, platform servislerinin kaynak ihtiyaçlarının
kapasite planlamasına dahil edilmesi gerektiğini göstermiştir.

## 5. Alarm Yönetimi

| Alarm | Koşul | Süre | Severity |
|---|---|---|---|
| OrdersApiDown | Scrape başarısız | 1 dakika | Critical |
| OrdersApiHighLatency | P95 > 500 ms | 2 dakika | Warning |
| OrdersApiCPUThrottling | Throttling > %20 | 2 dakika | Warning |

Üç alarm kuralı da Prometheus tarafından başarıyla
yüklenmiş ve değerlendirilmiştir.

Doğrulama sırasında tüm kuralların health değeri ok,
state değeri inactive olarak gözlemlenmiştir.

Alarm kuralları GitOps yaklaşımıyla yönetilmektedir.

## 6. Kurumsal Ölçekleme Yaklaşımı

300 uygulamalı bir platformda gözlemlenebilirlik
standartları merkezi olarak yönetilmelidir.

- Ortak ServiceMonitor ve PodMonitor şablonları
- Otomatik metrik keşfi
- Standart uygulama ve altyapı dashboard'ları
- Takım ve namespace bazlı filtreleme
- SLI ve SLO tabanlı alarm kuralları
- Merkezi Alertmanager yönlendirme politikaları
- Takım bazlı alarm sahipliği
- Metric cardinality kontrolü
- Uzun süreli metrik depolama
- Monitoring bileşenleri için kapasite planlaması
- RBAC ve kontrollü metrik erişimi

Yeni uygulamalar platform standartlarına uygun
metrik endpoint ve etiketlerle otomatik olarak
monitoring sistemine dahil edilmelidir.

Bu yaklaşım manuel operasyon yükünü azaltırken
uygulamalar arasında tutarlı izleme sağlar.

## 7. Kısıtlar ve Production İyileştirmeleri

- Monitoring CPU request değerleri laboratuvar
  kapasitesine göre optimize edilmiştir.

- Prometheus ve Grafana için kalıcı depolama
  yapılandırılmamıştır.

- Production ortamında persistent volume,
  yüksek erişilebilirlik ve yedekleme gereklidir.

- Alarm tetiklenmesi ve harici bildirim teslimi
  uçtan uca test edilmemiştir.

- OrdersApiDown kuralı mevcut scrape hedefinin
  başarısızlığını izlemektedir. Tamamen kaybolan
  hedefler için ek absent metrik kontrolü gerekir.

- Monitoring kurulumu sonrasında maksimum
  sürdürülebilir uygulama kapasitesi tekrar ölçülmemiştir.

- Dashboard uygulama filtresi mevcut uygulama
  isimlerini içermektedir. Kurumsal kullanımda
  dinamik label tabanlı keşif tercih edilmelidir.

- Monitoring Helm kurulumu manuel bootstrap
  gerektirmektedir. Alt monitoring kaynakları
  ArgoCD tarafından yönetilmektedir.

- Grafana erişim bilgilerinin güvenli yönetimi
  ve parola rotasyonu production için gereklidir.

## 8. Sonuç

Prometheus ve Grafana entegrasyonu gerçekleştirilmiş,
uygulama ve Kubernetes metrikleri merkezi olarak
izlenebilir hale getirilmiştir.

Gerçek trafik altında metrik toplama doğrulanmış,
operasyonel kaynak problemi analiz edilerek çözülmüş
ve monitoring kaynakları GitOps yönetimine alınmıştır.
