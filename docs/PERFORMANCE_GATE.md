# Otomatik Performans Kontrolü - Bonus 02

## 1. Amaç

CI/CD sürecine otomatik performans kontrolü eklenerek
belirlenen performans kriterlerini karşılamayan container
image'larının yayınlanması ve DEV ortamına gönderilmesi
engellenmiştir.

Performans kontrolü reusable GitHub Actions workflow
içerisinde merkezi olarak uygulanmaktadır.

## 2. Mimari

- GitHub Actions
- Docker
- k6
- Reusable CI/CD Workflow
- GHCR
- ArgoCD ve GitOps

Testler GitHub Actions runner üzerinde oluşturulan
izole Docker network içerisinde gerçekleştirilmektedir.

CI/CD pipeline'ına Kubernetes erişim yetkisi verilmemiştir.
DEV ve PROD ortamlarına test trafiği gönderilmemektedir.

Test tamamlandığında geçici container ve network
kaynakları otomatik olarak temizlenmektedir.

## 3. CI/CD Akışı

1. Unit Tests
2. Hadolint
3. Semgrep SAST
4. Docker Build
5. Trivy Security Gate
6. k6 Performance Smoke Gate
7. Helm ve Kubeconform Validation
8. GHCR Publish
9. GitOps DEV Update
10. ArgoCD Synchronization

Performance Gate başarısız olduğunda pipeline durur.
Publish ve deployment aşamaları çalıştırılmaz.

## 4. Performans Kriterleri

| Parametre | Değer |
|---|---|
| Trafik modeli | Constant Arrival Rate |
| Hedef trafik | 5 RPS |
| Test süresi | 30 saniye |
| P95 latency | 500 ms altı |
| Business success | En az %99 |
| HTTP hata oranı | %1 altı |
| Failed order pages | 0 |
| Dropped iterations | 0 |

Test yalnızca HTTP 200 kontrolü yapmamaktadır.
HTML içerisindeki gerçek sipariş tablosunu ve
beklenen sipariş içeriğini de doğrulamaktadır.

Orders API: 750m CPU, 512 MiB bellek.
Web Portal: 500m CPU, 512 MiB bellek.

Kaynak değerleri Task 03 deneylerinden elde edilen
mevcut production profillerine göre belirlenmiştir.

## 5. Pozitif Test Sonuçları

| Metrik | Orders API CI | Web Portal CI |
|---|---|---|
| Pipeline süresi | 4 dk 22 sn | 5 dk 11 sn |
| Toplam istek | 151 | 151 |
| Business success | %100 | %100 |
| Ortalama latency | 50.70 ms | 52.01 ms |
| P95 latency | 90.18 ms | 71 ms |
| Failed order pages | 0 | 0 |
| Dropped iterations | 0 | 0 |
| Performance Gate | PASS | PASS |
| GHCR Publish | PASS | PASS |
| Deploy DEV | PASS | PASS |

Her iki uygulama için performans kontrolü başarıyla
tamamlanmış ve pipeline sonraki aşamalara geçmiştir.

GitHub Actions kanıtları:

- Orders API: actions/runs/48849884386
- Web Portal: actions/runs/48849884415

Entegrasyon commit: 9881677

Detaylı loglar:
docs/demo/evidence/bonus-02/

## 6. Negatif Test Sonuçları

Performance Gate mekanizmasının doğrulanması için
ayrı bir test branch üzerinde P95 threshold değeri
500 ms yerine kasıtlı olarak 1 ms yapılmıştır.

| Test | P95 | Exit Code | Sonuç |
|---|---|---|---|
| Orders API PR | 27.32 ms | 99 | FAIL |
| Web Portal PR | 47.78 ms | 99 | FAIL |
| Web Portal Main | 34.66 ms | 99 | FAIL |

Tüm negatif testlerde business success %100 olmasına
rağmen latency threshold ihlali pipeline'ı durdurmuştur.

Bu durum fonksiyonel başarının tek başına deployment
için yeterli olmadığını göstermektedir.

GitHub Actions kanıtları:

- Orders API PR: actions/runs/48851092514
- Web Portal PR: actions/runs/48851092594
- Web Portal Main: actions/runs/48851152631

Negatif test commit: 36736fa

## 7. Operasyonel Olay ve Recovery

Negatif test amacıyla oluşturulan PR #5 yanlışlıkla
main branch üzerine merge edilmiştir.

Merge commit: ba686b5

Main branch üzerinde tetiklenen Web Portal pipeline
performans kontrolünde başarısız olmuştur.

GHCR Publish ve GitOps Deploy DEV aşamaları
çalıştırılmamıştır.

Olay sonrasında Kubernetes kontrollerinde:

- 7/7 ArgoCD Application Synced ve Healthy
- Tüm uygulama podları Running ve Ready
- Uygulama podlarında restart sayısı 0

Hatalı merge işlemi Git revert ile geri alınmıştır.

Recovery commit: cb2c1bf

P95 threshold değeri tekrar 500 ms olarak düzenlenmiş
ve değişiklik main branch üzerine push edilmiştir.

Git geçmişi korunmuş, force push kullanılmamıştır.

Recovery sonrasındaki yeni CI çalışmasının sonucu
doküman hazırlanırken henüz doğrulanmamıştır.

## 8. 300 Uygulamaya Ölçekleme Yaklaşımı

Kurumsal ölçekte performans kontrolleri merkezi
reusable workflow üzerinden yönetilmelidir.

- Uygulama tipine göre performans test profilleri
- Standart k6 test şablonları
- SLO bazlı threshold yönetimi
- Uygulama ekibine ait business success kriterleri
- Paralel ve izole test ortamları
- Merkezi test sonuçlarının saklanması
- Geçmiş sonuçlarla regresyon karşılaştırması
- Zorunlu PR status checks
- Branch protection ve bağımsız onay mekanizması

Her commit için kısa smoke test uygulanabilir.
Uzun load ve stress testleri planlı olarak veya
kritik release öncesinde gerçekleştirilebilir.

## 9. Kısıtlar ve İyileştirme Alanları

- CI runner performansı Kubernetes ortamıyla
  birebir aynı değildir.

- Smoke test maksimum kapasite testi değildir.

- Bağımlı uygulama image'ının yeniden build edilmesi
  pipeline süresini artırmaktadır.

- Mevcut gate Orders API ve Web Portal uygulamalarına
  özeldir. Demo uygulaması kapsam dışındadır.

- Branch protection uygulanmadığı için başarısız
  test içeren PR merge edilebilmiştir.

- PR pipeline'larında publish işlemi branch koşulu
  nedeniyle de engellenmektedir.

- Main branch üzerindeki negatif test, performans
  kontrolünün publish ve deployment işlemlerini
  gerçekten engellediğini göstermiştir.

## 10. Sonuç

Otomatik performans kontrolü CI/CD sürecine
başarıyla entegre edilmiştir.

Pozitif ve negatif testler gerçek pipeline
çalışmalarıyla doğrulanmıştır.

Performans kriterlerini karşılamayan değişikliklerin
image yayınlama ve deployment aşamalarına ulaşması
engellenmiştir.

## DEV PostSync Performance Gate

ArgoCD PostSync Job, DEV deployment sonrasinda
cluster icinden k6 smoke testi calistirir.

- Load generator: loadtest namespace
- Rate: 1 RPS / 30 saniye
- p95: 500 ms altinda
- Business success: en az %99
- HTTP failure: %1 altinda
- Dropped iterations: 0
- Runtime: non-root, read-only filesystem
- NetworkPolicy: sinirli servis erisimi

Pozitif testler:
- orders-api: p95 78.95 ms, 30/30 basarili
- web-portal: p95 85 ms, 31/31 basarili

Negatif test:
- p95 threshold: 1 ms
- Olculen p95: 146.34 ms
- k6 exit code: 99
- ArgoCD operation: Failed

Recovery:
- Benzersiz PostSync Job isimlendirmesi
- p95: 66.32 ms
- Business success: 31/31
- ArgoCD: Synced, Healthy, Succeeded

## GitHub Status ve PROD Promotion Guard

ArgoCD Notifications Controller, PostSync sonucunu
GitOps commit SHA uzerinden GitHub Status API'ye iletir.

Promotion Guard kontrolleri:
- Revision main gecmisinde bulunmalidir.
- DEV PostSync status success olmalidir.
- Test edilen image repository ve digest,
  guncel DEV ve PROD adayi ile eslesmelidir.

GitHub Actions runtime kanitlari:
- Pozitif run: 49020646003 - success
- Negatif run: 49020830116 - failure
- Negatif neden: Image identity mismatch
- Test PR: 6

Evidence: docs/demo/evidence/bonus-02/

## Sinirlamalar

- Main branch protection aktif degildir.
- Guard zorunlu merge bariyeri degildir.
- Negatif GitHub notification aktarimi test edilmemistir.
- Guard tum Helm konfigurasyonunu ve bagimliliklari kapsamaz.
- GitHub commit status, build workflow sonucundan ayridir.
- PROD promotion insan onayi gerektiren bir surectir;
  bu onay repository seviyesinde zorunlu kilinmamistir.
- PostSync recovery sirasindaki eski Job status davranisinin
  kesin kok nedeni dogrulanmamistir.
- Notifications ConfigMap Helm upgrade sonrasinda
  yeniden uygulanabilir veya Helm values ile yonetilebilir.
