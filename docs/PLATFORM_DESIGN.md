# Platform Engineering Tasarımı

**Hazırlayan:** Atahan Hacoğulları

## 1. Amaç

Bu çalışmada 300'den fazla uygulama ve yaklaşık
40 ekip için güvenli, ölçülebilir ve standart
bir deployment modeli tasarladım.

Geliştiricilerin Kubernetes detaylarıyla uğraşmadan
uygulamalarını deploy edebileceği bir golden path
oluşturdum.

## 2. Mimari

```mermaid
flowchart TD
    A[Developer Portal] --> B[platform.yaml]
    B --> C[Reusable CI Pipeline]
    C --> D[Security and Test Gates]
    D --> E[GHCR Image Digest]
    E --> F[GitOps Repository]
    F --> G[ArgoCD ApplicationSet]
    G --> H[DEV]
    H --> I[PostSync Performance Gate]
    I --> J[Human Approval]
    J --> F
    G --> K[PROD]
    K --> L[Prometheus and Grafana]
    L --> M[AI SRE Agent]
    M --> N[GitOps PR Proposal]
```

## 3. Deployment akışı

1. Geliştirici platform.yaml dosyasını tanımlar.
2. Platformctl tanımı doğrular ve manifestleri üretir.
3. Merkezi CI pipeline test ve güvenlik kontrollerini yapar.
4. Image GHCR üzerinde digest ile tanımlanır.
5. Pipeline GitOps repository üzerinde DEV değerlerini günceller.
6. ArgoCD ApplicationSet uygulamayı otomatik keşfeder.
7. PostSync Job performans smoke testi gerçekleştirir.
8. Promotion Guard test edilen image kimliğini doğrular.
9. İnsan onayı sonrasında aynı digest PROD ortamına taşınır.
10. Prometheus ve Grafana çalışma zamanını izler.

Platform Portal bu mimarinin hedef bileşenidir.
Mevcut prototip CLI ve Git tabanlı çalışmaktadır.

## 4. Source of Truth ve deployment modeli

Deployment için doğruluk kaynağı olarak Git'i seçtim.
Platform veritabanı talepleri, onayları ve operasyonel
metadata bilgilerini saklayabilir.

Git ile veritabanı çelişirse deployment için Git esas
alınır. Metadata reconciliation ile güncellenir.

CI pipeline cluster'a doğrudan erişmez.
Image yayınlar ve GitOps repository'yi günceller.

ArgoCD pull modeliyle hedef durumu uygular.
Bu yaklaşım credential dağıtımını azaltır,
audit, rollback ve drift yönetimini kolaylaştırır.

## 5. Guardrails ve kaynak yönetimi

Güvenlik kontrollerini farklı katmanlarda uyguladım.

| Katman | Kontrol |
|---|---|
| Helm | Güvenli runtime varsayılanları |
| CI | Hadolint, Semgrep, Trivy, kubeconform, k6 |
| Admission | Kyverno politikaları |
| Namespace | ResourceQuota ve NetworkPolicy |

Uygulamalar non-root, read-only filesystem,
RuntimeDefault seccomp ve minimum yetkiyle çalışır.

Performans deneylerinden hareketle üç kaynak
profili oluşturdum:

- Small: 250m CPU
- Medium: 500m CPU
- Large: 750m CPU

Memory request 256Mi, limit 512Mi olarak tanımlandı.
PROD toplam bütçesi 2 CPU ve 4Gi memory'dir.

Geliştirici profil seçebilir ancak güvenlik
politikalarını ve kaynak bütçesini aşamaz.

Bu profiller laboratuvar ölçümlerine dayanır.
Production ortamında yeniden doğrulanmalıdır.

## 6. Ölçeklendirme ve geçiş stratejisi

300 uygulamanın aynı anda taşınmasını tercih etmem.
Önce uygulama envanterini, bağımlılıkları ve
kritiklik seviyelerini belirlerim.

Java ve Next.js uygulamalarından pilot grup seçerim.
Ortak Helm chart ve merkezi pipeline sürümlerini
pilot grupta doğrularım.

Jenkins Shared Library ve Nexus altyapısını koruyarak
ekipleri kontrollü dalgalar halinde GitOps'a taşırım.

OpenShift geçişinde Route, SCC, registry,
secret yönetimi ve ağ politikalarını doğrularım.

Merkezi bileşenleri versiyonlar, ekiplerin doğrulanmış
sürümlere pin edilmesini sağlarım.

Başarı kriterlerim:

- Deployment frequency
- Lead time for changes
- Change failure rate
- Failed deployment recovery time
- İlk deployment için gereken süre
- Policy violation ve GitOps drift sayısı
- Performans SLO uyum oranı

## 7. Merkezi Performance Engineering

Performans testlerini platform hizmetine dönüştürürüm.

Her deployment için smoke, planlı olarak load,
stress ve spike testleri çalıştırırım.

Uygulama ekipleri business SLO'larını belirler.
Platform ekibi minimum standartları yönetir.

Sonuçları merkezi metrik ve artifact depolarında
saklar, aynı kaynak profili ve yük modeli üzerinden
regresyon karşılaştırmaları yaparım.

Laboratuvarda en yüksek geçen sabit yük testini
5 RPS seviyesinden 30 RPS seviyesine çıkardım.

Bu sonuç production kapasite garantisi değildir.
HPA spike ve zero-downtime hedefleri tam karşılanmadı.
Başarısız deneyleri de dokümantasyonda korudum.

## 8. AI SRE Agent

Read-only çalışan bir AI SRE Agent geliştirdim.
Agent Kubernetes durumlarını ve Prometheus
metriklerini toplar, problemleri sınıflandırır.

Gemini API entegrasyonunu izin verilen teşhis
kategorileriyle sınırlandırdım.

RBAC ile secret okuma, pod silme, exec ve
deployment değiştirme yetkilerini engelledim.

Agent otomatik remediation uygulamaz.
İnsan incelemesi için GitOps değişiklik önerisi üretir.

Prompt injection riskine karşı modele ham log
yerine kontrollü teşhis kategorileri aktarılır.
Geçersiz veya belirsiz yanıtlar operatöre devredilir.

Production tasarımında ArgoCD, Git geçmişi,
log ve event korelasyonu ile veri güncelliği
kontrollerini eklerim.

Başarıyı MTTD, MTTR, teşhis doğruluğu ve
yanlış alarm oranıyla ölçerim.

Prototipte gerçek read-only veri toplama ve
sentetik incident üzerinden LLM önerisi doğrulandı.
Otomatik PR açma veya cluster değişikliği yapılmadı.

## 9. S1 - Merkezi pipeline 40 uygulamayı etkiledi

Öncelikle hatalı pipeline sürümünün yayılımını
durdururum. Başarısız build'leri ortak hata
nedenlerine göre gruplandırırım.

Son başarılı pipeline sürümüne rollback yaparım.
Pilot uygulamalarda doğruladıktan sonra etkilenen
build'leri kontrollü olarak yeniden çalıştırırım.

Uygulama ekiplerini etki ve recovery planı
hakkında bilgilendiririm.

Tekrarını önlemek için merkezi pipeline'ı versiyonlar,
contract testleri, temsilci uygulamalar, canary
rollout ve zorunlu review mekanizmaları oluştururum.

Olay sonrasında blameless postmortem gerçekleştirir,
aksiyonları sorumluları ve hedef tarihleriyle takip ederim.

## 10. S2 - JVM memory ve OOMKilled

JVM heap, Java process'inin toplam memory tüketimi değildir.

1Gi container limitinde Xmx900m kullanıldığında
heap dışında yaklaşık 124Mi alan kalır.

Metaspace, thread stack, direct buffer, JIT code
cache ve native allocation bu alanı tüketebilir.

Toplam cgroup memory tüketimi limiti aşarsa
process OOMKilled olabilir.

Önce termination reason, memory working set,
JVM heap ve native memory metriklerini incelerim.

MaxRAMPercentage veya Xmx ayarını ölçümlere
dayanarak değiştirir, yeterli memory headroom bırakırım.

Memory limitini doğrudan artırmak yerine
heap dışı tüketimin nedenini araştırırım.

Değişiklikleri kaynak bütçesi ve Kyverno
politikalarına uygun şekilde GitOps üzerinden
uygular, load testleriyle doğrularım.
