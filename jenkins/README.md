# B5 - Jenkins Shared Library

## 1. Amac

GitHub Actions reusable pipeline mimarisinin Jenkins
Shared Library karsiligi hazirlanmistir.

Java ve Next.js uygulamalari ayni merkezi pipeline
uzerinden build, test, security scan ve GitOps
deployment sureclerini kullanir.

## 2. Dosya yapisi

- vars/platformPipeline.groovy: Merkezi pipeline
- scripts/update-dev.sh: GitOps update
- examples/orders-api.Jenkinsfile: Java ornegi
- examples/web-portal.Jenkinsfile: Next.js ornegi

## 3. Pipeline stages

1. Checkout
2. Unit Tests
3. Dockerfile Lint
4. Semgrep SAST
5. Build Image
6. Trivy Security Gate
7. Performance Smoke Gate
8. Helm Validation
9. Publish Image
10. Resolve Image Digest
11. GitOps DEV Update

## 4. Jenkins konfigurasyonu

Global Trusted Pipeline Libraries:

- Name: platform-library
- Default version: main
- Retrieval method: Modern SCM
- SCM: Git
- Library path: jenkins
- Repository: Atahan14/vodafone-platform-engineering

Multibranch Pipeline kullanilmalidir.
Her uygulama kendi Jenkinsfile ornegini kullanir.

Agent label: platform-linux

Gerekli araclar:

- Java 21
- Node.js 22 ve npm
- Docker ve Buildx
- Git ve SSH
- Hadolint
- Semgrep
- Trivy
- Helm
- Kubeconform
- Python 3 ve venv
- yq v4
- curl

Gerekli Jenkins pluginleri:

- Pipeline
- Pipeline: Declarative
- Pipeline: Groovy Libraries
- Git
- Credentials Binding
- SSH Agent

## 5. Credential management

Jenkins Credentials Store kullanilir.

| Credential ID | Type | Amac |
|---|---|---|
| ghcr-push | Username/Password | GHCR image push |
| gitops-ssh | SSH Private Key | GitOps repository push |

Secret degerleri repository icinde tutulmaz.
Registry authentication gecici Docker config kullanir.
SSH host key verification aktif tutulmalidir.

## 6. GitOps deployment

Publish ve GitOps update yalnizca main branch
build'lerinde calisir. PR build'leri image yayinlamaz.

Image SHA256 digest ile DEV values dosyasina yazilir.
GitOps update scripti stale build kontrolu yapar.
Push cakismalarinda bes deneme uygulanir.

Jenkins Kubernetes cluster'a dogrudan erismez.
Deployment ArgoCD reconciliation ile gerceklesir.

PROD promotion mevcut GitOps PR sureciyle yapilir.

## 7. Security gates

Hadolint, Semgrep, Trivy, k6 ve Helm validation
basarisiz olursa sonraki stage'ler engellenir.

Trivy HIGH ve CRITICAL vulnerability gate uygular.
Performance gate mevcut ortak k6 scriptini kullanir.

## 8. Dogrulama ve kisitlar

- 7 embedded shell block syntax kontrolu PASS.
- GitOps update script syntax kontrolu PASS.
- Jenkins runtime testi yapilmamistir.
- Declarative Pipeline linter calistirilmamistir.
- Performance gate pre-deployment calismaktadir.
- Izole ve disposable Jenkins agent gereklidir.
- Git checkout full history icermelidir.
- Branch protection ve trusted PR stratejisi gereklidir.
- Shared Library production ortaminda version pinning
  ile kullanilmalidir.
- Jenkins ve GitHub Actions ayni anda aktif edilmemelidir.

Case gereksinimi Jenkins kurulumunu zorunlu tutmaz.
Bu nedenle implementation ve static validation sunulur.

## 9. Evidence

docs/demo/evidence/bonus-05/
