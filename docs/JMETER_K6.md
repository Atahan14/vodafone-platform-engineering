# B7 - JMeter ve k6 Performans Karşılaştırması

## 1. Amaç

JMeter ve k6 araçlarının aynı uygulama,
kaynak bütçesi ve business assertion
kriterleri altında karşılaştırılması.

## 2. Test Ortamı

- Kubernetes: kind, single-node
- Node: 4 vCPU, 8 GB RAM
- Namespace: loadtest
- Hedef: PROD web-portal, HTTP 8080
- Süre: 120 saniye
- Yük seviyeleri: 5 ve 15 RPS
- Generator CPU limit: 500m
- Generator memory limit: 512Mi
- JMeter: 5.6.3
- k6: 2.4.0
- HPA: min 1, max 2, CPU target %35

## 3. Kabul Kriterleri

- p95 latency < 500 ms
- Business success >= %99
- Strict business gate: sıfır hatalı sayfa
- k6: sıfır dropped iteration
- HTTP 200 ve gerçek sipariş tablosu
- 10 sipariş satırı ve ilk ID ORD-1001

## 4. Ölçüm Sonuçları

| Araç | RPS | İstek | Başarı | Avg ms | p95 ms | Gate |
|---|---:|---:|---:|---:|---:|---|
| JMeter | 5 | 600 | %100 | 52.48 | 106 | PASS |
| k6 | 5 | 601 | %100 | 81.98 | 422.8 | PASS |
| JMeter | 15 | 1800 | %100 | 238.83 | 1850 | FAIL |
| k6 | 15 | 1780 | %99.94 | 252.03 | 1750 | FAIL |

k6 15 RPS testinde 21 dropped iteration
ve bir business assertion hatası oluştu.

HTTP hata oranı sıfır olmasına rağmen
bir sipariş sayfası doğrulanamadı.

## 5. Araç Karşılaştırması

| Özellik | JMeter | k6 |
|---|---|---|
| Test tanımı | XML/JMX | JavaScript |
| Runtime | JVM | Go tabanlı |
| Load model | Random arrivals | Constant arrival rate |
| CI/CD gate | Ek analiz gerekli | Native thresholds |
| Business assertion | Groovy ve jsoup | HTML parser |
| Sonuç formatı | CSV/JTL | Summary ve metrics |
| Bakım | Daha karmaşık | Daha sade |
| Kullanım | GUI ve CLI | CLI |

## 6. Platform Kararı

300 uygulamalı platform için k6 tercih edilir.

Gerekçeler:

- Testlerin Git üzerinden yönetilmesi.
- Native threshold ve pipeline exit code.
- Reusable CI/CD entegrasyonu.
- JavaScript ile ortak test kütüphanesi.
- Prometheus ve Grafana entegrasyonu.
- Merkezi performans standartları.

JMeter mevcut kurumsal test senaryoları
ve protokol ihtiyaçları için alternatif
olarak kullanılabilir.

Bu karar yalnızca latency ölçümüne dayanmaz.

## 7. Güvenlik

JMeter image taramasında 24 HIGH ve
5 CRITICAL bulgu tespit edilmiştir.

Image production kullanımına uygun değildir.
Yalnızca kontrollü lab benchmark kapsamında
kullanılmış ve registry'ye yayınlanmamıştır.

Non-root, read-only filesystem, seccomp,
capability drop ve NetworkPolicy uygulanmıştır.

Service ClusterIP /32 kuralı lab ortamına
özgüdür. Service yeniden oluşturulursa
kural güncellenmelidir.

## 8. Sınırlamalar

- Single-node lab, production kapasitesi değildir.
- Her yük seviyesi bir kez ölçülmüştür.
- Arrival dağılımları birebir aynı değildir.
- Percentile hesaplama yöntemleri farklıdır.
- Generator CPU zaman serileri kaydedilmemiştir.
- HPA test sırasında replica sayısını artırmıştır.
- JMeter dropped iteration eşdeğeri ölçülmemiştir.
- Latency farkının kesin kök nedeni bilinmemektedir.
- JMeter exit code tek başına gate sonucu değildir.

## 9. Evidence

Ham test sonuçları:

docs/demo/evidence/bonus-07/

Test planları ve Kubernetes manifestleri:

perf/jmeter/

Başarısız testler değiştirilmeden korunmuştur.
