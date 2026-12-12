# AI Kullanımı ve Mühendislik Doğrulaması

## 1. Kullanılan AI aracı

Bu case çalışmasında OpenAI ChatGPT,
mühendislik destek aracı olarak kullanılmıştır.

AI aşağıdaki alanlarda destek sağlamıştır:

- Teknik gereksinimlerin analiz edilmesi.
- Implementasyon planının oluşturulması.
- Dockerfile tasarımı.
- Shell komutları ve doğrulama scriptleri.
- Build cache optimizasyonu.
- Troubleshooting ve log analizi.
- Güvenlik bulgularının değerlendirilmesi.
- Teknik dokümantasyon hazırlanması.
- Alternatif mühendislik kararlarının değerlendirilmesi.

AI çıktıları doğrudan doğrulanmış teknik sonuç
olarak kabul edilmemiştir.

Komutlar aday tarafından kontrollü lab ortamında
çalıştırılmış, gerçek terminal çıktıları incelenmiş
ve sonraki adımlar bu sonuçlara göre belirlenmiştir.

## 2. Human-in-the-loop çalışma modeli

Uygulanan çalışma akışı:

1. Teknik gereksinimin belirlenmesi.
2. AI destekli çözüm önerisinin oluşturulması.
3. Önerinin mevcut ortamla uyumluluğunun incelenmesi.
4. Komutların aday tarafından çalıştırılması.
5. Gerçek terminal çıktılarının değerlendirilmesi.
6. Başarılı veya başarısız sonucun kayıt altına alınması.
7. Gerekirse çözümün revize edilmesi.
8. Yeniden test ve doğrulama.
9. Teknik kararın dokümante edilmesi.

AI aracına bağımsız production erişimi,
Git repository yazma yetkisi veya deployment
yetkisi verilmemiştir.

Nihai teknik kararların ve uygulamanın
sorumluluğu adaya aittir.

## 3. Gerçek AI hataları ve düzeltmeler

### 3.1 kind default node image tespiti

AI önerisi:

kind create cluster help çıktısı üzerinden
varsayılan Kubernetes node image sürümünün
tespit edilmesi önerilmiştir.

Gerçek sonuç:

Help çıktısı gerekli default image bilgisini
beklenen şekilde sağlamamıştır.

Düzeltme:

kind release bilgileri ve kurulu araç sürümleri
üzerinden doğrulama yapılmıştır.

Çıkarılan ders:

CLI help çıktısının belirli bir bilgiyi
içerdiği doğrulanmadan otomasyon tasarlanmamalıdır.

### 3.2 k6 GPG fingerprint hatası

AI önerisi:

k6 package repository kurulumu sırasında
GPG fingerprint doğrulama komutu hazırlanmıştır.

Gerçek sonuç:

Önerilen fingerprint değerinde bir karakter
eksikliği tespit edilmiştir.

Hatalı segment:

    D57D7C6

Doğru segment:

    D57D77C6

Düzeltme:

Resmi package signing key yeniden alınmış,
fingerprint ve APT signature doğrulaması
gerçekleştirilmiştir.

Güvenlik doğrulaması devre dışı bırakılmamıştır.

Çıkarılan ders:

AI tarafından üretilen fingerprint, checksum
ve cryptographic identifier değerleri resmi
kaynaklarla doğrulanmalıdır.

### 3.3 Trivy rapor dönüştürme hatası

AI önerisi:

JSON formatındaki Trivy raporunun aşağıdaki
yaklaşımla tabloya dönüştürülmesi önerilmiştir:

    trivy convert --format table

Gerçek sonuç:

    No enabled scanners found.
    Summary table will not be displayed.

Tablo çıktısı boş dosya olarak oluşmuştur.

Düzeltme:

Trivy vulnerability scanner doğrudan
çalıştırılmış ve table formatında gerçek
tarama sonucu alınmıştır.

Security gate exit code doğrulaması
ayrıca gerçekleştirilmiştir.

Boş rapor dosyası güvenlik kontrolünün
başarılı olduğu şeklinde yorumlanmamıştır.

Çıkarılan ders:

Bir güvenlik aracının ürettiği dosyanın
varlığı tek başına başarılı tarama kanıtı
değildir.

Scanner kapsamı, çıktı içeriği ve exit code
birlikte doğrulanmalıdır.

### 3.4 İlk Maven cache yaklaşımının yetersizliği

AI destekli ilk Dockerfile yaklaşımı:

Maven dependency:go-offline katmanının
uygulama kaynak kodundan önce oluşturulması.

Gerçek sonuç:

İlk Java build başarıyla tamamlanmıştır.
Ancak kaynak değişikliğinden sonraki build,
Surefire provider dependency resolution
aşamasında beklemiştir.

İlk cached rebuild deneyi iptal edilmiştir.

Gerçek troubleshooting adımları:

- Host CPU, RAM ve disk kontrolü.
- Maven Central erişim kontrolü.
- Build container proses kontrolü.
- Java thread dump analizi.
- Maven artifact resolver stack incelemesi.
- TLS socket read stack incelemesi.

Thread dump, testlerin çalıştırılmasından önce
Maven artifact transfer beklemesi olduğunu
göstermiştir.

Transfer beklemesinin kesin ağ kök nedeni
doğrulanmamıştır.

Düzeltme:

Dependency resolution ve Maven verify
aşamalarında aynı persistent BuildKit
cache mount kullanılacak şekilde
Dockerfile güncellenmiştir.

    --mount=type=cache,id=vf-orders-maven,target=/root/.m2,sharing=locked

Gerçek ölçümler:

| Deney | Süre | Sonuç |
|---|---:|---|
| V1 ilk build | 674 sn | PASS |
| V1 cached rebuild | Tamamlanmadı | Cancelled |
| V2 ilk başarılı build | 847 sn | PASS |
| V2 cached rebuild | 15 sn | PASS |
| Final V3 cached rebuild | 16 sn | PASS |

V2 ilk build ile sıcak cache kullanılarak
gerçekleştirilen kaynak değişikliği deneyi
arasında %98,23 süre azalması ölçülmüştür.

Altı unit test yeniden çalıştırılmış,
failure ve error tespit edilmemiştir.

Persistent cache tek başına ağ problemini
çözmemektedir.

Cache avantajı başarılı dependency warmup
sonrasında gözlemlenmiştir.

Bu sonuçlar yerel builder ortamına aittir.
Farklı CI runner ortamları için aynı süreler
garanti edilmemektedir.

Çıkarılan ders:

AI tarafından önerilen optimizasyonlar
teorik beklentilerle değil, gerçek ölçümlerle
değerlendirilmelidir.

### 3.5 Health check exit code hatası

AI tarafından oluşturulan network diagnostic
scriptinde curl komutundan sonra echo
çalıştırılmış, ardından $? okunmuştur.

Gerçek sonuç:

    curl: (7) Failed to connect
    Host health exit code: 0

Bu çıktı çelişkilidir.

0 değeri curl komutunun değil, arada çalışan
echo komutunun exit code değeridir.

Düzeltme:

Sonraki kontrollerde curl sonucu doğrudan
değerlendirilmiş, HTTP yanıtı ve JSON health
status birlikte doğrulanmıştır.

Başarısız HTTP isteği başarılı sağlık
kontrolü olarak kabul edilmemiştir.

Çıkarılan ders:

Shell scriptlerinde exit code, ilgili
komutun hemen sonrasında yakalanmalıdır.

### 3.6 Deprecated Docker CLI parametresi

AI önerisi:

    docker stop --time 30

Gerçek sonuç:

Docker CLI komutu çalıştırmış ancak
deprecated parameter uyarısı üretmiştir.

Düzeltme:

Sonraki komutlarda aşağıdaki parametrenin
kullanılması tercih edilmiştir:

    docker stop --timeout 30

Çıkarılan ders:

AI tarafından oluşturulan CLI komutları
kurulu araç sürümüyle doğrulanmalıdır.

### 3.7 Structured JSON redaction hatası

AI tarafından hazırlanan ilk evidence
sanitization scripti JSON raporlarını düz
metin olarak işleyerek regex redaksiyonu
uygulamıştır.

Gerçek sonuç:

    JSONDecodeError: Invalid \escape

Orijinal JSON dosyalarının geçerli olduğu
daha sonra jq ile doğrulanmıştır.

İlk redaksiyon yaklaşımı JSON escaping
yapısını bozmuştur.

Geçici staging dizini kullanılması sayesinde
repository içerisinde yarım kalmış evidence
dosyaları oluşmamıştır.

Düzeltme:

- JSON dosyaları önce parse edilmiştir.
- String değerlerine yapısal redaksiyon uygulanmıştır.
- JSON yeniden serialize edilmiştir.
- JSON key collision kontrolü eklenmiştir.
- Vulnerability finding integrity doğrulanmıştır.
- Scan coverage bilgileri karşılaştırılmıştır.
- Orijinal ve repository SHA256 değerleri
  ayrı ayrı kaydedilmiştir.

Gerçek sonuçlar:

| Kontrol | Sonuç |
|---|---:|
| Aktarılan evidence dosyası | 57 |
| Redakte edilen dosya | 9 |
| Değişmeyen dosya | 48 |
| Orijinal checksum doğrulaması | 57/57 |
| Repository checksum doğrulaması | 57/57 |
| Kalan configured pattern matches | 0 |
| Trivy secret findings | 0 |
| Trivy secret scanner exit code | 0 |

V2 ve V3 Trivy güvenlik sonuçları değişmemiştir.

Çıkarılan ders:

Structured data, düz metin olarak
manipüle edilmemelidir.

Redaksiyon işlemlerinde yalnızca syntax değil,
teknik içeriğin semantik bütünlüğü de
doğrulanmalıdır.

Teknik kanıt:

[Redaction manifest](../evidence/orders-api/REDACTION_MANIFEST.json)

### 3.8 Annotated Git tag SHA karşılaştırma hatası

AI tarafından hazırlanan Git precheck scriptinde
HEAD commit SHA değeri ile annotated tag nesnesinin
SHA değeri doğrudan karşılaştırılmıştır.

Hatalı komut:

    git rev-parse baseline-v1

Gerçek sonuç:

- HEAD commit: 821c294
- Annotated tag object: 974225a
- Tag'in işaret ettiği commit: 821c294

Git repository sağlıklı olmasına rağmen
precheck kontrolü başarısız olmuştur.

set -e nedeniyle açıklayıcı hata mesajı
üretilmeden script sonlanmıştır.

Düzeltme:

    git rev-parse 'baseline-v1^{commit}'

Tag nesnesi yerine tag'in işaret ettiği
commit SHA değeri karşılaştırılmıştır.

Ayrıca precheck kontrollerine açıklayıcı
hata mesajları eklenmiştir.

Git reset, tag değişikliği veya repository
geçmişini değiştiren bir işlem yapılmamıştır.

Çıkarılan ders:

Git tag object ve commit object aynı
kavramlar değildir. Otomasyonlarda nesne
tipi ve komut dönüş değerleri doğrulanmalıdır.

## 4. AI destekli troubleshooting

### 4.1 Docker network problemi

V2 ilk build denemesinde Maven Wrapper
dağıtımı indirilememiştir.

AI destekli troubleshooting sırasında
host ve container ağ erişimi ayrı ayrı
kontrol edilmiştir.

Gerçek bulgular:

- Host Maven Central erişimi çalışmıştır.
- Container DNS çözümlemesi başarısız olmuştur.
- Docker bridge IPv4 gateway eksik bulunmuştur.
- Docker bridge IPv4 route eksik bulunmuştur.
- Uygulama container namespace içinde
  çalışmaya devam etmiştir.
- Host published port erişimi başarısız olmuştur.

VM yeniden başlatıldıktan ve farklı ağ
ortamına geçildikten sonra:

- Docker bridge IPv4 geri gelmiştir.
- Container DNS çözümlemesi başarılı olmuştur.
- Maven dağıtımı tamamen indirilmiştir.
- Uygulama health kontrolleri başarılı olmuştur.
- V2 build başarıyla tamamlanmıştır.

Şirket firewall'unun kesin kök neden
olduğu doğrulanmamıştır.

Manuel firewall değişikliği yapılmamış,
Docker cache veya mevcut image'lar
silinmemiştir.

### 4.2 Security vulnerability remediation

8 Aralık 2026 tarihli V1 taramasında
HIGH ve CRITICAL bulgu görülmemiştir.

9 Aralık 2026 tarihinde güncellenen Trivy
database ile V2 image üzerinde üç HIGH
bulgu tespit edilmiştir.

CVE:

    CVE-2026-136270

Etkilenen paketler:

- libc-bin
- libc6
- locales

AI, runtime base image yenileme ve hedefli
paket güncelleme seçeneklerinin
değerlendirilmesinde kullanılmıştır.

Aday tarafından doğrulanan gerçek sonuçlar:

- Güncel Temurin base image digest değişmedi.
- Ubuntu repository içinde fixed version bulundu.
- APT upgrade simülasyonu başarılı oldu.
- V3 Dockerfile güncellendi.
- Üç paket minimum güvenli sürüme yükseltildi.
- V3 image 133 saniyede oluşturuldu.
- Aynı Trivy database ile yeniden tarandı.

| Kontrol | V2 | V3 |
|---|---:|---:|
| HIGH | 3 | 0 |
| CRITICAL | 0 | 0 |
| Gate exit code | 10 | 0 |

Güvenlik politikası gevşetilmemiştir.

Remediation sonrası runtime security ve
functional validation yeniden yapılmıştır.

V2 ve V3 sipariş yanıtları eşit bulunmuştur.

Final V3 cached rebuild 16 saniyede
tamamlanmıştır.

## 5. AI önerilerinin doğrulanma yöntemleri

| Alan | Doğrulama yöntemi |
|---|---|
| Dockerfile | Hadolint ve gerçek Docker build |
| Java compilation | Maven verify |
| Unit tests | Surefire test sonuçları |
| Build cache | BuildKit logları ve süre ölçümü |
| Runtime security | Docker inspect ve /proc/1/status |
| Arbitrary UID | Runtime id kontrolü |
| Read-only filesystem | Negatif yazma testi |
| API health | HTTP isteği ve JSON status |
| Functional validation | API response karşılaştırması |
| Vulnerability detection | Trivy scanner |
| Security policy | Gerçek gate exit code |
| Image integrity | Image ID ve SHA256 |
| Source integrity | Git diff ve baseline tag |
| Network troubleshooting | Host/container karşılaştırması |

AI önerilerinin hiçbiri tek başına
test sonucu olarak kabul edilmemiştir.

## 6. Ölçülmemiş sonuçlar ve sınırlar

Aşağıdaki konularda doğrulanmamış
başarı iddiasında bulunulmamıştır:

- Distroless ve Alpine image alternatifleri.
- Final V3 tamamen soğuk cache build süresi.
- Yeni GitHub Actions runner cache performansı.
- Gerçek production load capacity.
- Kubernetes HPA ve rollout performansı.
- Gerçek OpenShift cluster davranışı.

Tamamlanmamış görevler kendi implementasyon
ve doğrulama süreçleriyle değerlendirilecektir.

## 7. Güvenli AI kullanım ilkeleri

AI tarafından üretilen komutlar çalıştırılmadan
önce hedef ortam ve etkileri değerlendirilmiştir.

Özellikle:

- Hostname kontrolü kullanılmıştır.
- Orijinal kaynak kod baseline tag ile korunmuştur.
- Yeni image versiyonları ayrı etiketlenmiştir.
- Başarısız deney logları saklanmıştır.
- Security gate bypass yapılmamıştır.
- Gereksiz image veya volume silme uygulanmamıştır.
- Gerçek credentials dokümantasyona
  dahil edilmemelidir.
- AI önerileri kontrollü lab ortamında
  test edilmiştir.

AI tarafından hazırlanan dokümantasyonun
nihai doğruluğu aday tarafından incelenmelidir.

## 8. Sonuç

AI, implementasyon sürecinin hızlandırılması,
alternatiflerin değerlendirilmesi ve
troubleshooting çalışmalarında kullanılmıştır.

Bununla birlikte gerçek ölçümler, test sonuçları,
security gate çıktıları ve mühendislik kararları
kontrollü lab ortamında doğrulanmıştır.

Başarısız AI önerileri gizlenmemiş,
nedenleri ve düzeltme adımları belgelenmiştir.

Bu dosya Java containerization aşamasına kadar
gerçekleştirilen çalışmaları kapsamaktadır.

Sonraki görevlerde ortaya çıkan AI önerileri,
hatalar ve doğrulama sonuçları bu dokümana
eklenecektir.

---

## Web Portal - Ek Yapay Zekâ Bulguları

### Heredoc pipeline hatası

AI tarafından oluşturulan Python heredoc komutunda pipe operatörü yanlış konumlandırıldı. Image build başarılı olmasına rağmen ölçüm scripti hata verdi. Sözdizimi düzeltilerek image ve 138 saniyelik build sonucu korundu.

### Eksik Docker metadata bilgisi

AI, Config.User alanının tüm image metadata bilgilerinde bulunduğunu varsaydı. Alpine incelemesi başarısız oldu. jq fallback mekanizmasıyla sorun giderildi.

### Reddedilen Trixie hipotezi

AI, güvenlik iyileştirmesi için Trixie önerdi. Ölçümlerde 83 HIGH ve 1 CRITICAL bulgu tespit edildi. Alternatif reddedildi.

Distroless üzerinde düzeltilebilir bir glibc bulgusu tespit edildi. Alpine üzerinde sıfır OS bulgusu ve 35 npm bulgusu görüldü. Nihai Alpine application image taramasında HIGH veya CRITICAL bulgu bulunmadı.

Base image ve application image tarama kapsamları ayrı değerlendirildi. Hiçbir güvenlik açığı gizlenmedi.

### Sınırlamalar

- V2 ilk build işleminde mevcut npm cache kullanıldı.
- Alpine lifecycle metadata uyarısı çözümlenemedi.
- Build-stage npm bulguları supply-chain riski oluşturmaktadır.

Tüm komutlar aday tarafından çalıştırılmıştır. AI, laboratuvar ölçümlerini bağımsız olarak gerçekleştirmemiş veya doğrulamamıştır.

## Task 03 - Performance Engineering

AI; k6 senaryo tasarımı, Kubernetes teşhisi, kaynak optimizasyonu, Helm lifecycle yapılandırması ve dokümantasyon süreçlerinde kullanıldı.

### Gözlemlenen hatalar ve sonuçlar

1. İlk k6 kontrollerinde istek başına business success yerine metin arama ve toplu check oranları kullanıldı.
2. Null response body üzerinde HTML parsing yapılması nedeniyle dört bağlantı hatası ilk rollout business metriğine dahil edilemedi.
3. Kubernetes Job specification tamamen kopyalandığında otomatik selector ve controller UID bilgileri korundu. Yalnızca Pod specification ve gerekli Job ayarları kopyalanarak sorun giderildi.
4. İki indentation duyarlı sed komutu lifecycle template ekleyemedi. Schema validation başarılı olmasına rağmen eksiklik Helm render ve canlı Deployment incelemesinde tespit edildi.
5. HPA CPU hedefinin %60 seviyesinden %35 seviyesine düşürülmesi spike latency SLO hedefini karşılamadı.
6. Graceful termination HTTP erişilebilirliğini iyileştirdi ancak business seviyesinde zero-downtime hedefini karşılamadı.

Başarısız deneyler ve reddedilen hipotezler repository içerisinde korunmuştur. AI önerileri gerçek ölçümler üzerinden değerlendirilmiştir.

## Task 04 - CI/CD ve DevSecOps

AI; reusable workflow tasarımı, security gate, registry publishing, GitOps promotion ve evidence toplama süreçlerinde kullanıldı.

### Gözlemlenen hatalar ve düzeltmeler

- Hatalı Trivy Action sürüm referansı workflow çalıştırılmadan önce düzeltildi.
- İlk Trivy Action kurulum mekanizması her iki pipeline üzerinde başarısız oldu. Checksum doğrulamalı Trivy CLI installer ile değiştirildi.
- Action pinning scriptinin oluşturduğu tekrarlanan yorum satırları düzenlendi.
- Başarısız workflow için CLI log komutu boş çıktı döndürdü. Gerçek hata kayıtları GitHub API log arşivlerinden alındı.
- ArgoCD Healthy durumu başlangıçta eski revision bilgisine aitti. Başarı kabul edilmeden önce çalışan image digest değerleri doğrulandı.

Tüm komutlar aday tarafından çalıştırılmış ve sonuçları doğrulanmıştır. Negatif güvenlik testi ayrı bir PR üzerinde gerçekleştirilmiştir. Başarısız güvenlik testi değişiklikleri main branch ile birleştirilmemiştir.

## Bonus 02 - Otomatik Performans Kontrolü

AI desteğiyle mevcut k6 testleri reusable CI/CD
workflow içerisine entegre edilmiştir.

Yeni test altyapısı oluşturmak yerine Task 03
kapsamında doğrulanan load.js kullanılmıştır.

Negatif test PR'ının yanlışlıkla merge edilmesi,
branch protection eksikliğini ortaya çıkarmıştır.

Performance Gate main branch üzerinde de çalışarak
publish ve deployment aşamalarını engellemiştir.

AI kontrollü Git revert yaklaşımını önermiştir.
Gerçek pipeline logları incelenerek k6 exit code 99
ve latency threshold ihlali doğrulanmıştır.

## Bonus 04 - Kyverno Policy Enforcement

AI, CEL policy tasarimi, resource budget kontrolleri
ve admission testlerinin hazirlanmasinda kullanilmistir.

Ilk kurulumda image pull suresi Job deadline degerini
asarak Helm kurulumunun basarisiz olmasina neden olmustur.

AI tarafindan onerilen ephemeral container policy,
background reporting RBAC gereksinimini baslangicta
hesaba katmamistir.

Background evaluation kapatilarak gereksiz RBAC
yetkisi verilmeden problem cozulmustur.

Sonuc: 8 policy Ready, 14/14 admission testi PASS
ve 8/8 ArgoCD Application Synced ve Healthy.

## Bonus 05 - Jenkins Shared Library

AI, GitHub Actions reusable pipeline mimarisinin
Jenkins Shared Library karsiliginin tasarlanmasinda
kullanilmistir.

GitHub Actions ortam degiskenlerine bagimli GitOps
scripti yerine Jenkins uyumlu script hazirlanmistir.

Shell hata propagasyonu icin pipefail eklenmistir.
Publish stage'leri main branch ile sinirlandirilmistir.

Sekiz shell syntax kontrolu basarili olmustur.
Jenkins runtime ve Declarative Pipeline dogrulamasi
yapilmamistir. Bu sinir dokumante edilmistir.

## Bonus 06 — Argo Rollouts

AI, Deployment migration stratejisi, Helm Chart
entegrasyonu ve Prometheus AnalysisTemplate
tasarımında kullanılmıştır.

Gerçek doğrulamalar Kubernetes ve Prometheus
üzerinde gerçekleştirilmiştir.

AI tarafından önerilen birden fazla resource type
ile kubectl watch komutu başarısız olmuştur.
Komut watch -n 5 kullanılarak düzeltilmiştir.

GitHub Actions bot commit'leri nedeniyle oluşan
non-fast-forward push hatası git rebase ile çözülmüştür.
Force push kullanılmamıştır.

Automatic promotion, automatic abort ve GitOps
recovery gerçek controller çıktılarıyla doğrulanmıştır.

Sentetik threshold ihlali gerçek uygulama arızası
olarak raporlanmamıştır.

## B7 - JMeter ve k6 Karşılaştırması

AI, JMX test planı, Groovy assertion,
Kubernetes Job ve CSV analizinde kullanıldı.

İlk NetworkPolicy denemesinde Service FQDN
erişimi başarısız oldu. Pod IP testi başarılıydı.
Service ClusterIP /32 kuralı erişimi düzeltti.

Java 17 ve Java 21 JMeter image denemeleri
güvenlik bulgularını ortadan kaldırmadı.
Image değiştirme yaklaşımı sonlandırıldı.

Her iki araçta 15 RPS latency gate başarısız oldu.
Başarısız sonuçlar değiştirilmeden raporlandı.

k6 seçimi yalnızca performans ölçümlerine değil,
CI/CD entegrasyonu ve bakım kolaylığına dayandı.

## Bonus 08 - AI SRE Agent

AI, collector, diagnosis engine, guardrails ve
GitOps proposal geliştirilmesinde kullanıldı.

### Başarısız model seçimi

İlk seçilen gemini-2.5-flash-lite modeli,
model listesinde bulunmasına rağmen generateContent
çağrısında HTTP 404 döndürdü.

gemini-3.1-flash-lite ile gerçek JSON yanıtı alındı.

### Reddedilen AI önerisi

Sentetik Java OOM senaryosunda model,
container memory limitini 1280Mi seviyesine
çıkarmayı alternatif çözüm olarak önerdi.

Platformun Kyverno politikası maksimum 512Mi
container memory limitine izin verdiğinden bu
öneri uygulanmadı.

### Güvenlik kararı

LLM serbest komut üretip çalıştıramaz.
Incident kategorileri ve aksiyonlar allowlist ile
sınırlandırılmıştır.

DEV orders-api için JVM heap ayarı içeren
dry-run GitOps patch oluşturuldu.
Patch doğrulandı ancak uygulanmadı.
