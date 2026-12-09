# syntax=docker/dockerfile:1

# =========================================================
# Stage 1: Build and test
# =========================================================
FROM eclipse-temurin:21-jdk-jammy AS build

WORKDIR /workspace

COPY .mvn/ .mvn/
COPY --chmod=755 mvnw ./
COPY pom.xml ./

# Cache dependencies independently of application source.
RUN --mount=type=cache,id=vf-orders-maven,target=/root/.m2,sharing=locked \
    ./mvnw -B -Daether.connector.connectTimeout=10000 -Daether.connector.requestTimeout=60000 -Daether.connector.http.retryHandler.count=2 dependency:go-offline

COPY src/ src/

# Compile, execute tests and package the application.
RUN --mount=type=cache,id=vf-orders-maven,target=/root/.m2,sharing=locked \
    ./mvnw -B -Daether.connector.connectTimeout=10000 -Daether.connector.requestTimeout=60000 -Daether.connector.http.retryHandler.count=2 verify

# =========================================================
# Stage 2: Secure runtime
# =========================================================
FROM eclipse-temurin:21-jre-jammy AS runtime

# Security remediation: CVE-2026-136270.
# Remove this workaround when the upstream base image is patched.
# hadolint ignore=DL3008
RUN apt-get update \
    -o Acquire::Retries=2 \
    -o Acquire::http::Timeout=30 \
    -o Acquire::https::Timeout=30 \
    && DEBIAN_FRONTEND=noninteractive apt-get install -y \
        --no-install-recommends \
        --only-upgrade \
        libc-bin \
        libc6 \
        locales \
    && for package in libc-bin libc6 locales; do \
        installed="$(dpkg-query -W -f='${Version}' "$package")"; \
        dpkg --compare-versions "$installed" ge "2.35-0ubuntu3.19" \
            || exit 1; \
    done \
    && rm -rf /var/lib/apt/lists/*


WORKDIR /app

ENV APP_ENV=local \
    CACHE_DIR=/app/cache

RUN mkdir -p /app/cache \
    && chgrp -R 0 /app \
    && chmod -R g=u /app

COPY --from=build --chown=0:0 --chmod=444 \
    /workspace/target/orders-api-1.0.0.jar \
    /app/app.jar

USER 1000750000:0

EXPOSE 8080

ENTRYPOINT ["java", "-jar", "/app/app.jar"]
