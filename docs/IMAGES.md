# Container Images

## 1. Amaç ve kapsam

Bu çalışma, Vodafone Platform Engineering case
kapsamında uygulamaların güvenli, taşınabilir,
tekrarlanabilir ve CI/CD uyumlu container image'ları
haline getirilmesini amaçlamaktadır.

Uygulamalar:

- orders-api: Java 21 / Spring Boot
- web-portal: Next.js / Node.js

Bu dokümanın mevcut bölümü orders-api için tamamlanan
implementasyonu, teknik kararları ve gerçek test
sonuçlarını içermektedir.

Web-portal bölümü kendi doğrulama deneyleri
tamamlandığında eklenecektir.

## 2. orders-api image mimarisi

### 2.1 Multi-stage build

Build stage:

- eclipse-temurin:21-jdk-jammy
- Java 21 JDK
- Maven Wrapper 3.9.16
- Dependency resolution
- Java compilation
- Maven verify
- Spring Boot executable JAR

Runtime stage:

- eclipse-temurin:21-jre-jammy
- Hedefli işletim sistemi güvenlik güncellemesi
- Yalnızca çalıştırılabilir uygulama JAR'ı
- Non-root runtime user
- Port 8080

Build araçları ve kaynak kod runtime katmanına
doğrudan kopyalanmamaktadır.

### 2.2 Base image seçiminin gerekçesi

Eclipse Temurin Java 21 LTS tercih edilmiştir.

Build aşamasında JDK kullanılırken runtime aşamasında
JRE kullanılarak build araçlarının final image'a
taşınması engellenmiştir.

Ubuntu Jammy tabanının tercih edilme nedenleri:

- Java ve glibc uyumluluğu.
- Bilinen paket yönetimi ve güvenlik güncelleme süreci.
- Operasyonel troubleshooting kolaylığı.
- Trivy ile OS ve Java bağımlılıklarının taranabilmesi.
- Arbitrary UID kullanımının doğrulanabilmesi.

Distroless veya Alpine tabanlı alternatifler
karşılaştırmalı olarak ölçülmemiştir.

Bu nedenle mevcut seçimin mümkün olan en küçük image
olduğu iddia edilmemektedir.

### 2.3 Build context kontrolü

.dockerignore kullanılarak aşağıdaki dosyaların
build context'e dahil edilmesi önlenmiştir:

- Git metadata
- Maven target çıktıları
- Yerel cache dosyaları
- IDE dosyaları
- Environment dosyaları
- Log dosyaları
- Gereksiz build dosyaları

Bu yaklaşım build context boyutunu ve hassas
dosyaların image'a taşınma riskini azaltmaktadır.

## 3. Build cache stratejisi

Dockerfile içerisinde Maven Wrapper ve pom.xml,
uygulama kaynak kodundan önce kopyalanmaktadır.

Dependency resolution ve Maven verify aşamalarında
aynı BuildKit cache mount kullanılmaktadır:

    --mount=type=cache,id=vf-orders-maven,target=/root/.m2,sharing=locked

Bu sayede Maven Wrapper dağıtımı, Maven bağımlılıkları
ve dinamik olarak çözümlenen test bağımlılıkları
aynı yerel builder üzerinde yeniden kullanılabilir.

sharing=locked seçeneği aynı cache alanına eşzamanlı
yazan build işlemlerini seri hale getirir.

Maven artifact resolver için bağlantı timeout,
request timeout ve retry ayarları yapılandırılmıştır.

Bu ayarlar Maven Wrapper bootstrap indirmesini
doğrudan kontrol etmez.

Cache mount final runtime image'a dahil edilmez.

Cache mount'un yeni bir GitHub Actions runner'ına
otomatik olarak taşındığı varsayılmamaktadır.
Runner ve remote cache stratejisi CI/CD bölümünde
ayrıca ele alınacaktır.

## 4. Build performans deneyleri

### 4.1 Test ortamı

| Parametre | Değer |
|---|---|
| İşletim sistemi | Ubuntu Server 24.04 LTS |
| CPU | 4 vCPU |
| RAM | 7.7 GiB |
| Mimari | linux/amd64 |
| Docker | 29.10.1 |
| Buildx | 0.39.1 |
| Maven Wrapper | 3.9.16 |
| Java | 21.0.13.1 |

### 4.2 Gerçek ölçümler

| Deney | Süre | Sonuç |
|---|---:|---|
| V1 ilk build | 674 sn | PASS |
| V1 cached rebuild | Tamamlanmadı | Surefire artifact transfer beklemesi |
| V2 ilk deneme | 16 sn | Docker DNS / Maven Wrapper indirme hatası |
| V2 başarılı ilk build | 847 sn | PASS |
| V2 cached rebuild | 15 sn | PASS |
| V3 security remediation build | 133 sn | PASS |
| V3 final cached rebuild | 16 sn | PASS |

V2 ilk build ve cached rebuild karşılaştırması:

- İlk build: 847 saniye
- Cached rebuild: 15 saniye
- Kazanılan süre: 832 saniye
- Süre azalması: %98,23
- Hızlanma katsayısı: 56,47x

Bu sonuç aynı yerel builder üzerinde ilk bağımlılık
indirme işlemi ile sıcak cache kullanılarak yapılan
kaynak değişikliği deneyinin karşılaştırmasıdır.

Farklı ağ koşulları ve farklı runner ortamları için
aynı hızlanma garanti edilmemektedir.

### 4.3 Final Dockerfile cached rebuild deneyi

Final V3 Dockerfile kullanılarak geçici ve izole
bir build context oluşturulmuştur.

OrdersApplication.java dosyasına yalnızca bir yorum
satırı eklenmiştir.

pom.xml, Dockerfile ve .dockerignore değişmemiştir.

Gerçek sonuçlar:

- Toplam build süresi: 16 saniye
- Maven verify süresi: 7.122 saniye
- Dependency layer: CACHED
- APT security remediation layer: CACHED
- Derlenen Java kaynak dosyası: 6
- Derlenen test kaynak dosyası: 3
- Çalıştırılan test: 6
- Failure: 0
- Error: 0
- Skipped: 0
- Maven artifact download logu: Gözlenmedi

Orijinal uygulama kaynak kodu ve final image
değişmeden korunmuştur.

Benchmark image yalnızca ölçüm amacıyla üretilmiştir.
Dağıtım için kullanılan final image değildir.

V3 için tamamen soğuk cache ile cold build
ölçümü yapılmamıştır.

133 saniyelik V3 ölçümü, sıcak Maven cache ile
gerçekleştirilen runtime güvenlik güncellemesidir.

## 5. Image boyutları

Docker image inspect ve Docker image list
çıktılarından elde edilen gerçek ölçümler:

| Image | Size bytes | Size MB | Content size |
|---|---:|---:|---:|
| V1 | 451602216 | 451.60 | 122 MB |
| V2 | 451602188 | 451.60 | 122 MB |
| V3 | 503178801 | 503.18 | 134 MB |

Final V3 image boyutu:

- 503.18 MB (decimal)
- Yaklaşık 479.87 MiB (binary)

V2 ile karşılaştırıldığında:

- Image boyutu artışı: 51.58 MB
- Oransal artış: yaklaşık %11,42

Runtime güvenlik güncellemesi nedeniyle değişen
işletim sistemi paketleri yeni bir image katmanına
yazılmıştır.

Güvenlik gereksinimleri image boyutuna göre
önceliklendirilmiştir.

Content size ve image inspect size farklı
ölçüm metrikleridir. Content size doğrudan
gerçek registry transfer süresi anlamına gelmez.

## 6. Runtime security

Final image aşağıdaki güvenlik konfigürasyonu ile
Docker ortamında doğrulanmıştır:

| Kontrol | Sonuç |
|---|---|
| Runtime UID | 1000750000 |
| Runtime GID | 0 |
| Non-root process | PASS |
| Read-only root filesystem | PASS |
| Privileged | false |
| Linux capabilities | Drop ALL |
| Effective capabilities | 0 |
| Permitted capabilities | 0 |
| Bounding capabilities | 0 |
| NoNewPrivs | 1 |
| Seccomp | Filter mode |
| Writable /tmp | PASS |
| Writable /app/cache | PASS |
| Root filesystem write | Rejected |
| OOMKilled | false |
| javac | Absent |
| Maven | Absent |
| Node.js | Absent |
| npm | Absent |

GID 0 kullanımı prosesin UID 0 olarak çalıştığı
anlamına gelmemektedir.

Runtime cache ve temporary directory ihtiyaçları
ayrı writable mount alanlarıyla karşılanmıştır.

Container içerisindeki uygulama 8080 portunu
dinlemektedir.

Kubernetes securityContext, RuntimeDefault seccomp
profili ve NetworkPolicy kontrolleri GitOps
uygulama aşamasında ayrıca doğrulanacaktır.

### 6.1 Reproducible runtime validation

Repository root dizininden:

    docker build \
      --platform linux/amd64 \
      -t vf-orders-api:local \
      apps/orders-api

Arbitrary UID ve read-only filesystem testi:

    docker run -d \
      --name orders-api-validation \
      --user 1000750000:0 \
      --read-only \
      --cap-drop=ALL \
      --security-opt=no-new-privileges:true \
      --cpus=0.25 \
      --memory=512m \
      --memory-swap=512m \
      --tmpfs /tmp:rw,nosuid,nodev,size=64m,mode=1777 \
      --tmpfs /app/cache:rw,nosuid,nodev,noexec,size=32m,uid=1000750000,gid=0,mode=0770 \
      -e APP_ENV=prod \
      -e CACHE_DIR=/app/cache \
      -e ORDERS_DB_PASSWORD=local-test-only \
      -p 127.0.0.1:8083:8080 \
      vf-orders-api:local

8083 portu mevcut lab container'larıyla
çakışmayı önlemek amacıyla seçilmiştir.

local-test-only yalnızca örnek yerel test değeridir.
Gerçek production secret değildir.

Uygulama hazır olduktan sonra:

    curl -fsS http://127.0.0.1:8083/actuator/health
    curl -fsS http://127.0.0.1:8083/actuator/health/liveness
    curl -fsS http://127.0.0.1:8083/actuator/health/readiness
    curl -fsS http://127.0.0.1:8083/api/info
    curl -fsS http://127.0.0.1:8083/api/orders
    curl -fsS http://127.0.0.1:8083/api/orders/summary

Proses kimliği:

    docker exec orders-api-validation id

Read-only filesystem negatif testi:

    docker exec orders-api-validation \
      touch /app/forbidden-write-test

Son komutun başarısız olması beklenmektedir.

Test sonrası:

    docker stop --timeout 30 orders-api-validation
    docker rm orders-api-validation

## 7. Functional validation

Final V3 container aşağıdaki gerçek sonuçları
üretmiştir:

| Kontrol | Sonuç |
|---|---|
| Health | UP |
| Liveness | UP |
| Readiness | UP |
| Environment | prod |
| Cache writable | true |
| DB password configured | true |
| Orders | 50 |
| Total amount | 53967.25 |
| Delivered | 16 |
| Preparing | 17 |
| Shipped | 17 |
| High-risk orders | 8 |
| Prometheus metrics | Available |

V2 ve V3 sipariş listeleri canonical JSON
karşılaştırmasıyla eşit bulunmuştur.

dbPasswordConfigured yalnızca environment
değişkeninin tanımlandığını doğrulamaktadır.

Uygulamanın gerçek bir veritabanı bağlantısı
kurduğu anlamına gelmemektedir.

## 8. Runtime resource observations

Test limitleri:

- CPU: 250m
- Memory: 512 MiB

Final V3 ölçümleri:

| Metrik | Sonuç |
|---|---:|
| Spring Boot startup | 35.698 sn |
| Gözlemlenen readiness | 45 sn |
| İlk RAM snapshot | 154.4 MiB |
| Son RAM snapshot | 154.7 MiB |
| Son CPU snapshot | %0.17 |

Bu ölçümler kontrollü yük testi sonucu değildir.

CPU request/limit, replica sayısı, HPA davranışı
ve production capacity kararları ayrı performans
deneyleri ile değerlendirilecektir.

## 9. Vulnerability management

### 9.1 Security gate politikası

Trivy vulnerability scanner kullanılmıştır.

- HIGH veya CRITICAL bulgu: Build promotion engellenir.
- Exit code 0: PASS.
- Exit code 10: Security policy violation.
- Diğer non-zero exit code: Scanner execution error.

Scanner execution error da pipeline'ı durdurmalıdır.

CVE ignore veya ignore-unfixed kullanılmamıştır.

### 9.2 Gerçek vulnerability tespiti

8 Aralık 2026 tarihinde V1 image üzerinde yapılan
tarama 0 HIGH ve 0 CRITICAL bulgu üretmiştir.

9 Aralık 2026 tarihinde Trivy vulnerability
database güncellendiğinde V2 image üzerinde
üç HIGH bulgu tespit edilmiştir.

V2 bulguları:

| Package | CVE | Installed | Fixed |
|---|---|---|---|
| libc-bin | CVE-2026-136270 | 2.35-0ubuntu3.18 | 2.35-0ubuntu3.19 |
| libc6 | CVE-2026-136270 | 2.35-0ubuntu3.18 | 2.35-0ubuntu3.19 |
| locales | CVE-2026-136270 | 2.35-0ubuntu3.18 | 2.35-0ubuntu3.19 |

Bu sonuç üç farklı CVE değil, tek CVE'nin üç
işletim sistemi paketinde raporlanmasıdır.

Java JAR taramasında HIGH veya CRITICAL
bulgu tespit edilmemiştir.

Security gate exit code 10 ile V2 image'ını
reddetmiştir.

### 9.3 Remediation yaklaşımı

Güncel Temurin runtime etiketi yeniden çekilmiştir.
Base image digest'inin değişmediği görülmüştür.

Ubuntu package repository kontrolünde düzeltilmiş
paket sürümlerinin mevcut olduğu doğrulanmıştır.

APT upgrade simülasyonu:

- 3 upgraded
- 0 newly installed
- 0 to remove

V3 Dockerfile runtime katmanına hedefli paket
güncellemesi eklenmiştir.

Minimum güvenli paket sürümü dpkg kullanılarak
build sırasında zorunlu kılınmıştır.

APT package list dosyaları temizlenmiştir.

Final image üzerinde üç paketin de sürümü
2.35-0ubuntu3.19 olarak doğrulanmıştır.

### 9.4 Before / after security validation

V2 ve V3 taramaları aynı Trivy DB metadata
bilgileri ile gerçekleştirilmiştir.

Trivy version: 0.77.0

Vulnerability DB UpdatedAt:
2026-12-09 13:20:02 UTC

| Image | HIGH | CRITICAL | Gate exit code |
|---|---:|---:|---:|
| V2 | 3 | 0 | 10 |
| V3 | 0 | 0 | 0 |

Üç bulgunun tamamı giderilmiştir.

Ubuntu OS ve Java JAR tarama kapsamı doğrulanmıştır.

Final V3 vulnerability scan süresi 4 saniyedir.
Bu tarama mevcut DB cache kullanılarak yapılmıştır.

V2 ilk tarama süresi 104 saniyedir ve DB
güncelleme süresini de içermektedir.

Vulnerability scan sonucu yalnızca kullanılan
veritabanı, scanner kapsamı ve severity
filtreleri için geçerlidir.

Image'ın tüm güvenlik risklerinden arındırıldığı
anlamına gelmemektedir.

### 9.5 Reproducible security gate

    trivy image \
      --scanners vuln \
      --severity HIGH,CRITICAL \
      --exit-code 10 \
      --timeout 15m \
      vf-orders-api:local

### 9.6 Ongoing security lifecycle

Güvenlik güncelleme katmanı geçici bir
remediation olarak değerlendirilmiştir.

Upstream base image ilgili düzeltmeyi içerdiğinde
bu katmanın kaldırılması değerlendirilebilir.

Base image tag güncellemesi, registry digest
kontrolü, periyodik tarama ve gerektiğinde
cache bypass ile rebuild uygulanmalıdır.

APT RUN katmanının Docker cache içerisinde
bulunması, gelecekteki güvenlik güncellemelerinin
otomatik olarak alınmasını garanti etmez.

## 10. Hadolint validation

Dockerfile aşağıdaki komut ile doğrulanmıştır:

    hadolint --failure-threshold warning \
      apps/orders-api/Dockerfile

Final V3 sonucu: PASS.

DL3008 kuralı yalnızca güvenlik güncellemesi
RUN instruction için istisna tutulmuştur.

Gerekçe:

- Güncel paket sürümlerinin alınabilmesi.
- Minimum güvenli sürümün zorunlu tutulması.
- Eski sürümlerin repository'den kaldırılması
  durumunda build'in gereksiz yere bozulmaması.

Trade-off:

Paketlerin mutlak sürüme sabitlenmemesi, farklı
tarihlerde farklı image içeriği oluşabilmesine
neden olabilir.

Base image tag'leri de güncellenebilir niteliktedir.

Bit-for-bit reproducibility garanti edilmemektedir.

Production image promotion sırasında immutable
image digest kullanılması planlanmaktadır.

## 11. Troubleshooting and engineering decisions

### 11.1 Maven Surefire dependency stall

V1 cached rebuild sırasında Maven Surefire
provider çözümleme aşamasında bekleme yaşanmıştır.

Host CPU, RAM ve disk kaynakları kontrol edilmiş,
kaynak yetersizliği gözlenmemiştir.

Java thread dump analizi sırasında Maven artifact
resolver ve TLS socket read stack'leri tespit
edilmiştir.

Bu bulgular test çalışmasından önce artifact
transfer beklemesi olduğunu göstermiştir.

Transfer probleminin temel ağ nedeni kesin
olarak doğrulanmamıştır.

İlk deney iptal edilmiş ve hata logu korunmuştur.

V2 Dockerfile'da dependency resolution ve verify
işlemlerinin aynı persistent Maven cache mount
kullanması sağlanmıştır.

Başarılı cache warmup sonrasında kaynak değişikliği
deneyi 15 saniyede tamamlanmıştır.

### 11.2 Docker network troubleshooting

V2 ilk build denemesinde Maven Wrapper indirme
işlemi başarısız olmuştur.

Host üzerinden Maven Central erişimi mevcutken
default bridge container DNS çözümlemesi başarısız
olmuştur.

Docker bridge IPAM konfigürasyonu mevcut olmasına
rağmen docker0 IPv4 gateway ve route eksik
bulunmuştur.

Uygulama container network namespace içerisinde
sağlıklı çalışırken host published port erişiminde
timeout gözlenmiştir.

VM yeniden başlatılıp farklı ağ ortamında yapılan
kontrollerde bridge IPv4, DNS, Maven download ve
uygulama erişimi tekrar başarılı olmuştur.

Şirket firewall'unun problemin kesin kök nedeni
olduğu doğrulanmamıştır.

Manuel firewall değişikliği veya Docker cache
temizliği yapılmamıştır.

### 11.3 Security remediation

Güncel vulnerability database ile daha önceki
güvenlik sonucunun değişebileceği gözlenmiştir.

Güvenlik politikası gevşetilmeden işletim sistemi
paketleri güncellenmiştir.

Remediation sonrası Trivy, runtime security ve
functional validation tekrar gerçekleştirilmiştir.

## 12. Final validated image

Local image:

    vf-orders-api:1.0.0-v3

Local image ID:

    sha256:8507fe9ae67c07da804bb8cce8082b2a06a184cb9ec0da6af12632c8d4c0c2a6

Dockerfile SHA256:

    af94327b715f192b9c90e2e538c8bd31cac88a6481b432e070a1782b2302f0bc

Runtime user:

    1000750000:0

Validation date:

    2026-12-09

Final status:

- Dockerfile validation: PASS
- Cached rebuild: 16 seconds
- Unit tests: 6/6 in source-change benchmark
- Runtime security: PASS
- Functional validation: PASS
- HIGH/CRITICAL vulnerability gate: PASS

Bu image ID yerel doğrulama ortamına aittir.
GHCR release digest henüz üretilmemiştir.

## 13. Evidence

Teknik kanıtların tamamı aşağıdaki evidence
index üzerinden incelenebilir:

[orders-api Evidence Index](../evidence/orders-api/README.md)

| Sonuç | Teknik kanıt |
|---|---|
| Build performansı | [Build comparison](../evidence/orders-api/build/final-java-build-comparison.txt) |
| Final cached rebuild | [Cache validation](../evidence/orders-api/build/v3-cached-rebuild-validation.txt) |
| Image boyutu | [Image size comparison](../evidence/orders-api/build/v3-image-size-comparison.txt) |
| Runtime security | [Runtime validation](../evidence/orders-api/runtime/v3-runtime-validation.txt) |
| CVE remediation | [Security comparison](../evidence/orders-api/security/v3-security-comparison.json) |
| V2 security gate | [Failed gate](../evidence/orders-api/security/v2-trivy-gate.log) |
| V3 security gate | [Successful gate](../evidence/orders-api/security/v3-trivy-gate.log) |
| Maven troubleshooting | [Thread dump](../evidence/orders-api/troubleshooting/maven-thread-dump.txt) |
| Evidence provenance | [Redaction manifest](../evidence/orders-api/REDACTION_MANIFEST.json) |
| Evidence integrity | [SHA256SUMS](../evidence/orders-api/SHA256SUMS) |

Ham kanıt dosyaları yerel arşivde korunmaktadır.

Repository kopyalarındaki redaksiyonlar ve
dosya bütünlüğü manifest ile belgelenmiştir.

Ölçülmemiş değerler başarılı sonuç olarak
raporlanmamaktadır.

## 14. web-portal

Implementation and validation pending.

Bu bölüm Next.js containerization, runtime
environment configuration, build performance,
runtime security ve vulnerability validation
sonuçları ile tamamlanacaktır.

---

## Web Portal - Final Container Implementation

### Architecture

- Three-stage Dockerfile: dependencies, builder, runtime.
- Node.js 22.24.0, Alpine 3.25.0, Next.js 16.5.0.
- Base image pinned by SHA256 digest.
- Reproducible npm ci with BuildKit dependency cache.
- Standalone production output.
- Runtime APP_ENV instead of build-time NEXT_PUBLIC_ENV_NAME.
- Application business logic and dependency lock preserved.
- Package managers and build tools absent from runtime filesystem.

### Measured results

| Metric | Bookworm V1 | Alpine V2 |
|---|---:|---:|
| Image size | 415.05 MB | 327.93 MB |
| Initial build | 138 sec | 31 sec |
| Unit tests | 3/3 | 3/3 |
| HIGH | 24 | 0 |
| CRITICAL | 1 | 0 |
| Security gate | FAIL | PASS |

Image size reduction: 87.12 MB (20.99%).

### Cached rebuild

- V2 initial build: 31 seconds.
- Source-only cached rebuild: 13 seconds.
- Improvement: 58.06%, 2.38x speedup.
- Dependency layer reused; tests and compilation rerun.
- Original source and final image unchanged.

The initial V2 build benefited from an existing npm cache.
V1 and V2 timings are not controlled cold-cache comparisons.

### Base image evaluation

| Candidate | Scope | HIGH | CRITICAL |
|---|---|---:|---:|
| Bookworm | Application | 24 | 1 |
| Trixie | Base | 83 | 1 |
| Distroless | Base | 1 | 0 |
| Alpine | Base | 34 | 1 |
| Alpine V2 | Application | 0 | 0 |

Alpine had zero reported OS findings. Its bundled npm dependencies
accounted for 35 findings. The final runtime excludes package managers.
All stages use Alpine to preserve native dependency compatibility.

Sharp 0.35.6 and libvips 8.18.8 successfully generated a 97-byte PNG.

No vulnerabilities were ignored. Trivy scanned 19 OS packages
and 21 Node.js packages. Alpine EOL metadata warning and build-stage
npm vulnerabilities remain documented limitations.
Deleted files may remain in lower image layers.

Hadolint: zero errors/warnings, one informational DL3059 finding.
Separate test and build RUN instructions are retained for diagnostics.

### Runtime security

All three final containers passed:

- Arbitrary UID 1000750000, GID 0.
- Read-only root filesystem.
- All capabilities dropped.
- NoNewPrivs and default Docker seccomp.
- EROFS negative write tests.
- Writable /tmp and /app/.next/cache mounts.
- CPU limit 250m, memory limit 512 MiB.

Example run command after starting orders-api on vf-case-network:

    docker run --rm --network vf-case-network \
      --user 1000750000:0 --read-only --cap-drop=ALL \
      --security-opt=no-new-privileges:true \
      --cpus=0.25 --memory=512m \
      --tmpfs /tmp:rw,nosuid,nodev,size=64m,mode=1777 \
      --tmpfs /app/.next/cache:rw,nosuid,nodev,noexec,size=64m,uid=1000750000,gid=0,mode=0770 \
      -e APP_ENV=prod \
      -e ORDERS_API_URL=http://orders-api:8080 \
      -p 127.0.0.1:8080:8080 \
      vf-web-portal:1.0.0-v2

### Build once, deploy anywhere

| Environment | Banner | Backend orders | Rendered rows | Result |
|---|---|---:|---:|---|
| DEV | DEV | 50 | 10 | PASS |
| TEST | TEST | 50 | 10 | PASS |
| PROD | PROD | 50 | 10 | PASS |

All environments used the identical image ID with zero rebuilds.
Semantic HTML validation compared rendered order IDs with backend data.

Final image ID:
sha256:acec1b3ddf0b4f6491c28820aabe221cb487d8ac51edeca45b3f613205714983

### Final Task 1 results

| Metric | Orders API V3 | Web Portal V2 |
|---|---:|---:|
| Image size | 503.18 MB | 327.93 MB |
| Unit tests | 6/6 | 3/3 |
| HIGH / CRITICAL | 0 / 0 | 0 / 0 |
| Cached rebuild | 16 sec | 13 sec |
| Runtime security | PASS | PASS |
| Hadolint gate | PASS | PASS |

Image sizes are Docker inspect values, not compressed transfer sizes.
Runtime memory snapshots are not production sizing evidence.

### Evidence

- [Build comparison](../evidence/web-portal/build/v2-build-comparison.txt)
- [Image size comparison](../evidence/web-portal/build/v2-image-size-comparison.txt)
- [Candidate benchmark](../evidence/web-portal/security/all-candidates-comparison.json)
- [Trivy report](../evidence/web-portal/security/v2-trivy-report.json)
- [Security gate](../evidence/web-portal/security/v2-trivy-gate.log)
- [Runtime validation](../evidence/web-portal/runtime/v2-final-validation.txt)
- [Environment results](../evidence/web-portal/runtime/v2-multi-environment-results.json)
- [Cached build](../evidence/web-portal/build/v2-cached-rebuild.log)
