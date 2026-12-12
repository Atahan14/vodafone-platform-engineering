def call(Map config = [:]) {
    pipeline {
        agent {
            label 'platform-linux'
        }

        options {
            timestamps()
            disableConcurrentBuilds()
            timeout(time: 40, unit: 'MINUTES')
            buildDiscarder(logRotator(numToKeepStr: '20'))
            skipDefaultCheckout(true)
        }

        environment {
            APP = "${config.app}"
            RUNTIME = "${config.runtime}"
            CONTEXT = "${config.context}"
            REGISTRY = 'ghcr.io'
            REGISTRY_OWNER = 'atahan14'
        }

        stages {
            stage('Checkout') {
                steps {
                    checkout scm
                    script {
                        if (!(env.APP ==~ /^[a-z][a-z0-9]*(-[a-z0-9]+)*$/)) {
                            error('Invalid application name')
                        }

                        if (!(env.RUNTIME in ['java', 'node'])) {
                            error('Unsupported runtime')
                        }

                        if (env.CONTEXT != "apps/${env.APP}") {
                            error('Invalid build context')
                        }

                        env.SOURCE_SHA = sh(
                            script: 'git rev-parse HEAD',
                            returnStdout: true
                        ).trim()

                        env.IMAGE_REPO = "${env.REGISTRY}/${env.REGISTRY_OWNER}/${env.APP}"
                        env.IMAGE_TAG = "sha-${env.SOURCE_SHA}"
                        env.IMAGE = "${env.IMAGE_REPO}:${env.IMAGE_TAG}"
                    }
                }
            }
            stage('Unit Tests') {
                steps {
                    dir(env.CONTEXT) {
                        script {
                            if (env.RUNTIME == 'java') {
                                sh 'bash mvnw -B test'
                            } else {
                                sh 'npm ci'
                                sh 'npm test'
                            }
                        }
                    }
                }
            }

            stage('Dockerfile Lint') {
                steps {
                    sh 'hadolint --failure-threshold warning "$CONTEXT/Dockerfile"'
                }
            }

            stage('Semgrep SAST') {
                steps {
                    sh 'semgrep scan --config p/default --error "$CONTEXT"'
                }
            }
            stage('Build Image') {
                steps {
                    sh '''#!/usr/bin/env bash
set -euo pipefail
                        docker buildx build \
                          --load \
                          --tag "$IMAGE" \
                          "$CONTEXT"
                    '''
                }
            }

            stage('Trivy Security Gate') {
                steps {
                    sh '''#!/usr/bin/env bash
set -euo pipefail
                        trivy image \
                          --scanners vuln \
                          --severity HIGH,CRITICAL \
                          --exit-code 1 \
                          --timeout 10m \
                          "$IMAGE"
                    '''
                }
            }

            stage('Performance Smoke Gate') {
                steps {
                    sh 'bash scripts/ci/performance-gate.sh "$APP" "$IMAGE"'
                }
            }

            stage('Helm Validation') {
                steps {
                    sh '''#!/usr/bin/env bash
set -euo pipefail
                        python3 -m venv .platform-venv
                        source .platform-venv/bin/activate
                        pip install -r platform/requirements.txt
                        bash scripts/ci/prepare-values.sh "$APP"

                        for ENV in dev prod; do
                            VALUES="gitops/applications/$APP/$ENV-values.yaml"

                            if [ ! -f "$VALUES" ]; then
                                continue
                            fi

                            helm template "$APP" charts/platform-app \
                              --namespace "$ENV" \
                              -f "$VALUES" \
                              --set-string image.repository="$IMAGE_REPO" \
                              --set-string image.tag="$IMAGE_TAG" \
                              --set-string image.digest="" |
                            kubeconform -strict -summary -schema-location default -schema-location 'infrastructure/argo-rollouts/schemas/{{.ResourceKind}}_{{.ResourceAPIVersion}}.json' -
                        done
                    '''
                }
            }

            stage('Publish Image') {
                when {
                    allOf {
                        branch 'main'
                        not { changeRequest() }
                    }
                }
                steps {
                    withCredentials([
                        usernamePassword(
                            credentialsId: 'ghcr-push',
                            usernameVariable: 'GHCR_USER',
                            passwordVariable: 'GHCR_TOKEN'
                        )
                    ]) {
                        sh '''#!/usr/bin/env bash
set -euo pipefail
                            set +x
                            export DOCKER_CONFIG=$(mktemp -d)
                            trap 'rm -rf "$DOCKER_CONFIG"' EXIT

                            printf '%s' "$GHCR_TOKEN" |
                              docker login ghcr.io \
                                -u "$GHCR_USER" --password-stdin

                            docker push "$IMAGE"
                        '''
                    }
                }
            }

            stage('Resolve Image Digest') {
                when {
                    allOf {
                        branch 'main'
                        not { changeRequest() }
                    }
                }
                steps {
                    script {
                        env.IMAGE_DIGEST = sh(
                            script: '''#!/usr/bin/env bash
set -euo pipefail
                                docker image inspect "$IMAGE" \
                                  --format '{{range .RepoDigests}}{{println .}}{{end}}' |
                                grep -F "$IMAGE_REPO@" |
                                head -1 |
                                cut -d@ -f2
                            ''',
                            returnStdout: true
                        ).trim()

                        if (!(env.IMAGE_DIGEST ==~ /^sha256:[a-f0-9]{64}$/)) {
                            error('Invalid image digest')
                        }
                    }
                }
            }

            stage('GitOps DEV Update') {
                when {
                    allOf {
                        branch 'main'
                        not { changeRequest() }
                    }
                }
                steps {
                    sshagent(credentials: ['gitops-ssh']) {
                        sh '''#!/usr/bin/env bash
set -euo pipefail
                            source .platform-venv/bin/activate
                            bash jenkins/scripts/update-dev.sh \
                              "$APP" \
                              "$IMAGE_REPO" \
                              "$IMAGE_TAG" \
                              "$IMAGE_DIGEST" \
                              "$SOURCE_SHA"
                        '''
                    }
                }
            }
        }

        post {
            success {
                echo 'Platform pipeline completed successfully.'
            }

            failure {
                echo 'Pipeline failed. Subsequent deployment stages blocked.'
            }

            always {
                sh '''#!/usr/bin/env bash
set -euo pipefail
                    if [ -n "${IMAGE:-}" ]; then
                        docker image rm "$IMAGE" || true
                    fi
                '''
            }
        }
    }
}
