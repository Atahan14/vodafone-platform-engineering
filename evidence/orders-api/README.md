# orders-api — Technical Evidence

## Amaç

Bu dizin Vodafone Platform Engineering case
kapsamında gerçekleştirilen Java containerization
çalışmalarının teknik kanıtlarını içerir.

Ölçümler 8-9 Aralık 2026 tarihlerinde
Ubuntu tabanlı yerel VMware lab ortamında
gerçekleştirilmiştir.

## 1. Final sonuçlar

| Metrik | Gerçek sonuç |
|---|---:|
| V2 ilk başarılı build | 847 saniye |
| V2 cached rebuild | 15 saniye |
| V2 build süre azalması | %98,23 |
| V3 security remediation build | 133 saniye |
| V3 cached rebuild | 16 saniye |
| Final image size | 503178801 bytes |
| Unit tests | 6/6 PASS |
| Final runtime security | PASS |
| Final readiness gözlem süresi | 45 saniye |
| HIGH vulnerabilities | 0 |
| CRITICAL vulnerabilities | 0 |
| Final security gate | PASS |

V3 remediation build sıcak Maven cache
kullanılarak gerçekleştirilmiştir.

V3 için tamamen soğuk cache build süresi
ölçülmemiştir.

## 2. Build evidence

| Kanıt | Dosya |
|---|---|
| V1 ilk build | [Build log](build/initial-build.log) |
| V1 başarısız cached rebuild | [Cancelled attempt](build/cached-rebuild-attempt-1.log) |
| V2 başarısız ilk deneme | [Failed build](build/v2-build-attempt-1.log) |
| V2 başarılı ilk build | [Build log](build/v2-initial-build.log) |
| V2 cached rebuild | [Cache validation](build/v2-cached-rebuild-validation.txt) |
| V2 süre karşılaştırması | [Performance comparison](build/v2-build-comparison.txt) |
| V3 remediation build | [Build validation](build/v3-build-validation.txt) |
| V3 cached rebuild | [Final cache validation](build/v3-cached-rebuild-validation.txt) |
| Nihai build karşılaştırması | [Build summary](build/final-java-build-comparison.txt) |
| Image boyutları | [Size comparison](build/v3-image-size-comparison.txt) |
| Final image kimliği | [Image inspect](build/v3-image-inspect.txt) |

## 3. Security evidence

| Kanıt | Dosya |
|---|---|
| V1 security gate | [V1 gate](security/trivy-gate.log) |
| V2 başarısız Trivy raporu | [V2 report](security/v2-trivy-report.json) |
| V2 başarısız security gate | [V2 gate](security/v2-trivy-gate.log) |
| V2 gate status | [FAIL](security/v2-trivy-gate-status.txt) |
| Remediation ön kontrolü | [APT precheck](security/v3-remediation-precheck.txt) |
| Düzeltilmiş paket sürümleri | [Package versions](security/v3-package-versions.txt) |
| V3 Trivy raporu | [V3 report](security/v3-trivy-report.json) |
| V3 başarılı security gate | [V3 gate](security/v3-trivy-gate.log) |
| V3 gate status | [PASS](security/v3-trivy-gate-status.txt) |
| Önce / sonra karşılaştırması | [Security comparison](security/v3-security-comparison.json) |
| Trivy DB bilgileri | [Database metadata](security/v3-trivy-database.txt) |
| Final security validation | [Validation log](security/v3-security-validation.txt) |

V2 ve V3 karşılaştırması aynı Trivy vulnerability
database metadata bilgileri ile yapılmıştır.

CVE-2026-136270 üç Ubuntu paketinde raporlanmıştır.
Üç paket de düzeltilmiş sürüme yükseltilmiş ve
aynı HIGH/CRITICAL taramasında bulgu kalmamıştır.

## 4. Runtime evidence

| Kanıt | Dosya |
|---|---|
| İlk runtime security | [V1 runtime](runtime/runtime-security.txt) |
| API functional validation | [API test](runtime/api-functional-test.txt) |
| V2 runtime validation | [V2 runtime](runtime/v2-runtime-validation.txt) |
| Final runtime validation | [V3 runtime](runtime/v3-runtime-validation.txt) |
| Orders response | [API response](runtime/v3-orders-response.json) |
| Orders summary | [Summary](runtime/v3-orders-summary.json) |
| Prometheus metrics | [Metrics](runtime/v3-prometheus-metrics.txt) |

Final runtime testleri arbitrary UID 1000750000,
GID 0, read-only root filesystem, capabilities
drop ALL ve no-new-privileges ile gerçekleştirilmiştir.

## 5. Troubleshooting evidence

| Kanıt | Dosya |
|---|---|
| Maven thread dump | [Thread dump](troubleshooting/maven-thread-dump.txt) |
| Maven Wrapper diagnostic | [Wrapper diagnostic](troubleshooting/maven-wrapper-diagnostic.txt) |
| Docker network problemi | [Network diagnostic](troubleshooting/docker-network-diagnostic.txt) |
| Network recovery kontrolü | [Recovery diagnostic](troubleshooting/docker-network-home-diagnostic.txt) |
| Uygulama recovery doğrulaması | [Recovery validation](troubleshooting/network-recovery-validation.txt) |

Maven transfer beklemesinin kesin ağ kök nedeni
doğrulanmamıştır.

Docker bridge IPv4 ve route eksikliği gözlenmiştir.
VM yeniden başlatılması ve ağ ortamı değişikliği
sonrasında erişim yeniden sağlanmıştır.

Şirket firewall'unun kesin kök neden olduğu
iddia edilmemektedir.

## 6. Dockerfile evolution

| Versiyon | Dosya | Amaç |
|---|---|---|
| V1 | [Dockerfile V1](history/Dockerfile-v1) | Multi-stage baseline |
| V2 | [Dockerfile V2](history/Dockerfile-v2) | Persistent Maven cache |
| V3 | [Dockerfile V3](history/Dockerfile-v3) | Security remediation |

Güncel implementasyon:

[Final Dockerfile](../../apps/orders-api/Dockerfile)

## 7. Evidence provenance and integrity

Orijinal kanıt arşivinden seçilen 57 teknik
kanıt dosyasının 48'i byte-for-byte korunmuştur.

Dokuz dosyada e-posta, private IPv4 veya
yerel kullanıcı dizini redaksiyonu uygulanmıştır.

JSON raporları parse edilmiş, string değerleri
redakte edilmiş ve geçerli JSON olarak yeniden
serialize edilmiştir.

Vulnerability ID, package name, installed version,
fixed version, severity ve scan coverage bilgilerinin
değişmediği doğrulanmıştır.

Orijinal ve repository kopyalarının SHA256 değerleri:

[REDACTION_MANIFEST.json](REDACTION_MANIFEST.json)

Repository evidence checksum dosyası:

[SHA256SUMS](SHA256SUMS)

Bütünlük doğrulaması:

    cd evidence/orders-api
    sha256sum -c SHA256SUMS

SHA256 değerleri dosya bütünlüğü kontrolü sağlar.
Bağımsız dijital imza veya third-party attestation
yerine geçmez.

## 8. Sensitive data review

Regex tabanlı kontroller ve Trivy secret scanner
kullanılmıştır.

9 Aralık 2026 tarihli ilk final incelemede:

- Configured sensitive pattern matches: 0
- Trivy secret findings: 0
- Trivy secret scanner exit code: 0

Otomatik tarama tüm hassas bilgilerin tespit
edildiğini garanti etmez.

Ham kanıt arşivi yerel ortamda korunmaktadır.
Redakte edilen repository dosyaları değiştirilmemiş
ham kayıt olarak sunulmamaktadır.

## 9. İlgili teknik dokümantasyon

- [Container Images](../../docs/IMAGES.md)
- [AI Kullanımı](../../docs/AI_KULLANIMI.md)
