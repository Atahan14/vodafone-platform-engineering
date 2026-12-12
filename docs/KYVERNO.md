# B4 - Kyverno Policy Enforcement

## 1. Amac

Kubernetes Admission Controller seviyesinde guvenlik
standartlarini ve kaynak butcelerini zorunlu kilmak.

## 2. Teknoloji ve mimari

- Kyverno: v1.20.0
- Helm Chart: 3.10.0
- Kubernetes: v1.37.0
- Policy API: policies.kyverno.io/v1
- Policy Engine: CEL
- Enforcement: Audit + Deny
- Namespace: dev ve prod
- GitOps: ArgoCD platform-kyverno

Controller kurulumu Helm ile, policy yonetimi
ArgoCD ile gerceklestirilmektedir.

## 3. Kurulum

    helm repo add kyverno https://kyverno.github.io/kyverno/
    helm repo update
    helm upgrade --install kyverno kyverno/kyverno \
      --version 3.10.0 \
      --namespace kyverno \
      --create-namespace \
      -f infrastructure/kyverno/values.yaml \
      --wait --timeout 15m

    kubectl apply -f gitops/bootstrap/kyverno-application.yaml

Policy Application, Kyverno kurulumu tamamlandiktan
sonra aktive edilmelidir.

## 4. Guvenlik politikalari

| Policy | Kontrol |
|---|---|
| require-runtime-identity | UID 1000750000, GID 0 |
| require-container-security | Read-only root, drop ALL |
| require-seccomp | RuntimeDefault |
| require-resource-budget | CPU ve memory limitleri |
| disallow-latest-tag | Explicit tag veya digest |
| protect-production-quota | PROD kaynak butcesi |
| protect-network-isolation | Default-deny korumasi |
| disallow-ephemeral-containers | Debug container engelleme |

Sekiz policy Audit + Deny modunda calismaktadir.

## 5. Resource Budget

Container maksimum CPU: 750m.
Container maksimum memory: 512Mi.

PROD namespace toplam butcesi:
- limits.cpu: 2
- limits.memory: 4Gi

ResourceQuota toplam butceyi, Kyverno ise container
limitlerini ve quota butunlugunu korumaktadir.

## 6. Admission Control testleri

| Test | Beklenen | Sonuc |
|---|---|---|
| Compliant deployment | ALLOW | PASS |
| Invalid UID | DENY | PASS |
| Writable root | DENY | PASS |
| Excessive CPU | DENY | PASS |
| Excessive memory | DENY | PASS |
| Latest image | DENY | PASS |
| Missing resources | DENY | PASS |
| Invalid seccomp | DENY | PASS |
| UID override | DENY | PASS |
| Quota update | DENY | PASS |
| Quota delete | DENY | PASS |
| NetworkPolicy delete | DENY | PASS |
| NetworkPolicy update | DENY | PASS |
| Ephemeral container | DENY | PASS |

Toplam: 14 PASS, 0 FAIL.

Testler server-side dry-run ile gerceklestirilmistir.
Kalici test workload olusturulmamistir.

Ilk dokuz testi tekrar calistirmak icin:

    bash infrastructure/kyverno/tests/run-tests.sh

## 7. Root Cause Analysis

### RCA-01: Helm pre-install timeout

Job deadline: 120 saniye.
Image pull suresi: 120.424 saniye.

Image pull tamamlanmadan Job deadline dolmustur.
Ikinci kurulum Helm revision 2 ile basarili olmustur.

### RCA-02: Ephemeral policy RBAC

Background reporting izinleri nedeniyle policy
Ready=false durumunda kalmistir.

RBAC yetkileri genisletilmeden background evaluation
kapatilmistir. Admission enforcement aktif kalmistir.

### RCA-03: Git non-fast-forward

CI/CD pipeline remote main branch'i guncellemistir.
Git fetch ve rebase ile degisiklikler korunmustur.
Force push kullanilmamistir.

## 8. GitOps dogrulamasi

- Kyverno controllers: 4/4 Ready
- Kyverno policies: 8/8 Ready
- Admission tests: 14/14 PASS
- ArgoCD applications: 8/8 Synced ve Healthy
- Resource tracking: 8/8 dogrulandi
- Automated sync, prune ve self-heal aktif

Implementation commit:
ba68745e580b343e7f554c80fa23130949df10a0

## 9. Laboratuvar kisitlari

- Controller single replica calismaktadir.
- Controller kurulumu Helm bootstrap gerektirir.
- Image signature ve registry allowlist yoktur.
- Image digest zorunlu degildir.
- NetworkPolicy korumasi tum ingress kurallarini kapsamaz.
- Ephemeral policy background scanning kapalidir.
- Kyverno self-heal drift testi yapilmamistir.

## 10. Production onerileri

- HA admission controller
- PodDisruptionBudget ve topology spread
- Merkezi policy repository
- PR approval ve policy regression testleri
- Kontrollu exception ve break-glass surecleri
- Admission latency monitoring
- Image signature ve provenance kontrolu

## 11. Evidence

docs/demo/evidence/bonus-04/
