# Task 04 - CI/CD and DevSecOps

## Architecture

Both applications use a shared reusable GitHub Actions workflow.

- Application-specific caller workflows
- Shared build, validation, publish and deployment jobs
- SHA-pinned external GitHub Actions
- Java and Node.js unit tests
- Hadolint Dockerfile validation
- Semgrep static application security testing
- Trivy HIGH and CRITICAL vulnerability gate
- Helm rendering and strict Kubeconform validation
- GHCR container registry
- ArgoCD pull-based GitOps deployment

CI does not require Kubernetes credentials or direct cluster access.

## Pipeline execution

1. Checkout and execute application unit tests.
2. Validate Dockerfile with Hadolint.
3. Execute Semgrep SAST.
4. Build the container image using Buildx.
5. Scan the image with Trivy.
6. Validate DEV and PROD Helm manifests.
7. Export the validated image as a pipeline artifact.
8. Publish the same image to GHCR.
9. Update the DEV GitOps image digest.
10. ArgoCD reconciles the desired state.

Publish and deployment jobs depend on successful validation.
Pull request pipelines cannot publish or deploy.

## Promotion and rollback

The image is built once and promoted using its immutable digest.
Production promotion is performed through a Git pull request.

Orders API promotion: PR #1.
Web Portal promotion: PR #2.
Web Portal rollback: PR #3.

Rollback commit: f0d9027.
Re-promotion commit: 4396ffc.

The rollback restored the previous local image.
Re-promotion restored the validated GHCR digest.
The final cluster state contained five Synced and Healthy applications.

No application rebuild was required during promotion or rollback.

## Pipeline evidence

| Application | Run ID | Result |
|---|---|---|
| Orders API | 48798029517 | Success |
| Web Portal | 48798029645 | Success |
| Security gate test | 48801158807 | Expected failure |

Repository:
https://github.com/Atahan14/vodafone-platform-engineering

Run URLs use the repository URL followed by /actions/runs/RUN_ID.

The negative test introduced a deliberate sudo instruction.
Hadolint rejected the Dockerfile with DL3004.
Build validation failed and publish/deploy jobs were skipped.
The workflow completed in 38 seconds.
Test PR #4 was closed without merging.

Evidence: docs/demo/evidence/task-04/

## Jenkins portability

The same pipeline can be implemented using a Jenkins Shared Library.
Application Jenkinsfiles would supply application-specific parameters.

Unit tests, Hadolint, Semgrep, Docker Buildx, Trivy,
Helm and Kubeconform remain independent CLI stages.

Jenkins credentials would replace GitHub registry credentials.
The deployment stage would update Git rather than execute kubectl.
ArgoCD remains responsible for cluster reconciliation.

## Limitations and production improvements

- GHCR pull credentials require manual bootstrap and rotation.
- Independent mandatory PR approval is not enforced in this lab.
- ArgoCD hard refresh was required during the demonstration.
- Rollback temporarily reported Degraded before final recovery.
- Rollback used a local image rather than an older GHCR digest.
- A separate negative Trivy CVE test was not performed.
- Semgrep and Helm tooling require stronger version pinning.
- Production should add image signing, SBOM and provenance checks.
- SHA tags identify builds; digests provide immutable deployment identity.
