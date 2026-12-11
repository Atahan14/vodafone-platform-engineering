# syntax=docker/dockerfile:1

# Stage 1: Install reproducible dependencies.
FROM node:22-alpine@sha256:750acbd93d017727b50aec1285cbc6a2a0321a87163aefc5a4fe8d0b78d35735 AS dependencies

WORKDIR /app

COPY package.json package-lock.json ./

RUN --mount=type=cache,id=vf-web-npm,target=/root/.npm,sharing=locked \
    npm ci --no-audit --no-fund

# Stage 2: Test and compile the application.
FROM node:22-alpine@sha256:750acbd93d017727b50aec1285cbc6a2a0321a87163aefc5a4fe8d0b78d35735 AS builder

WORKDIR /app

ENV NEXT_TELEMETRY_DISABLED=1

COPY --from=dependencies /app/node_modules ./node_modules

COPY package.json package-lock.json ./
COPY next.config.mjs ./
COPY app/ ./app/
COPY lib/ ./lib/

RUN npm test

RUN npm run build

# Stage 3: Minimal standalone application runtime.
FROM node:22-alpine@sha256:750acbd93d017727b50aec1285cbc6a2a0321a87163aefc5a4fe8d0b78d35735 AS runtime

WORKDIR /app

ENV NODE_ENV=production \
    NEXT_TELEMETRY_DISABLED=1 \
    PORT=8080 \
    HOSTNAME=0.0.0.0 \
    APP_ENV=local \
    HOME=/tmp

# Package managers are not needed by the standalone server.
RUN rm -rf /usr/local/lib/node_modules/npm \
        /opt/yarn-* \
    && rm -f /usr/local/bin/npm \
        /usr/local/bin/npx \
        /usr/local/bin/yarn \
        /usr/local/bin/yarnpkg \
        /usr/local/bin/corepack \
    && rm -rf /usr/local/lib/node_modules/corepack \
    && mkdir -p /app/.next/cache \
    && chgrp -R 0 /app \
    && chmod -R g=u /app

# Copy traced runtime dependencies and compiled application.
COPY --from=builder --chown=0:0 /app/.next/standalone ./
COPY --from=builder --chown=0:0 /app/.next/static ./.next/static

USER 1000750000:0

EXPOSE 8080

CMD ["node", "server.js"]

RUN sudo echo "security-gate-test"
