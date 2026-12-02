ARG BUILD_FROM
FROM ${BUILD_FROM}

SHELL ["/bin/bash", "-o", "pipefail", "-c"]

# Upstream AionUi publishes a headless web bundle (SPA + the aioncore backend
# binary) as a GitHub release asset. v2.1.47-final is the newest tag that still
# ships one: later tags have no release assets at all, and the Dockerfile in the
# upstream repo references build scripts that do not exist (build:renderer:web,
# scripts/build-server.mjs), so building from source is not reproducible.
ARG AIONUI_VERSION="2.1.47"
ARG AIONUI_TAG="v2.1.47-final"

# aioncore is a Rust binary that needs glibc, hence the Debian base image; nginx
# fronts it for Home Assistant ingress. libicu is required by the officecli
# component that aioncore installs at runtime.
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        ca-certificates \
        curl \
        jq \
        nginx \
        python3-minimal \
        libicu72 \
        libstdc++6 \
    && rm -rf /var/lib/apt/lists/*

RUN set -eux; \
    arch="$(dpkg --print-architecture)"; \
    case "${arch}" in \
        amd64) asset_arch="x86_64" ;; \
        arm64) asset_arch="arm64" ;; \
        *) echo "Unsupported architecture: ${arch}" >&2; exit 1 ;; \
    esac; \
    tarball="aionui-web-${AIONUI_VERSION}-linux-${asset_arch}.tar.gz"; \
    url="https://github.com/iOfficeAI/AionUi/releases/download/${AIONUI_TAG}/${tarball}"; \
    curl -fsSL "${url}" -o "/tmp/${tarball}"; \
    curl -fsSL "${url}.sha256" -o /tmp/aionui.sha256; \
    expected="$(awk '{print $1}' /tmp/aionui.sha256)"; \
    actual="$(sha256sum "/tmp/${tarball}" | awk '{print $1}')"; \
    [ "${expected}" = "${actual}" ] || { echo "checksum mismatch for ${tarball}" >&2; exit 1; }; \
    mkdir -p /opt/aionui; \
    tar -xzf "/tmp/${tarball}" -C /opt/aionui --strip-components=1 \
        aionui-web/static aionui-web/bundled-aioncore; \
    rm -f "/tmp/${tarball}" /tmp/aionui.sha256; \
    test -d /opt/aionui/static; \
    test -x /opt/aionui/bundled-aioncore/linux-*/aioncore

# OpenCode CLI — gives AionUi a local ACP agent ("opencode acp") without
# depending on another add-on container. Pinned; update with the AionUi bundle.
ARG OPENCODE_VERSION=1.19.6
RUN set -eux; \
    arch="$(dpkg --print-architecture)"; \
    case "${arch}" in \
        amd64) oc_arch="x64-baseline" ;; \
        arm64) oc_arch="arm64" ;; \
        *) echo "unsupported arch: ${arch}" >&2; exit 1 ;; \
    esac; \
    url="https://github.com/anomalyco/opencode/releases/download/v${OPENCODE_VERSION}/opencode-linux-${oc_arch}.tar.gz"; \
    curl -fsSL "${url}" -o /tmp/opencode.tar.gz; \
    tar -xzf /tmp/opencode.tar.gz -C /usr/local/bin opencode; \
    chmod 755 /usr/local/bin/opencode; \
    rm -f /tmp/opencode.tar.gz; \
    /usr/local/bin/opencode --version

COPY rootfs /
COPY ingress-shim.js /opt/aionui/ingress-shim.js
COPY acp-bridge.py /usr/local/bin/aionui-acp-bridge

RUN chmod +x /etc/cont-init.d/*.sh /etc/services.d/*/run /etc/services.d/*/finish \
        /etc/services.d/aionui-web/configure.sh /usr/local/bin/aionui-acp-bridge \
    && chmod -R a+rX /opt/aionui
