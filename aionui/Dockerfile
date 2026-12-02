ARG BUILD_FROM
FROM ${BUILD_FROM}

SHELL ["/bin/bash", "-o", "pipefail", "-c"]

RUN apk add --no-cache nodejs npm curl bash git unzip

RUN curl -fsSL https://bun.sh/install | bash
ENV PATH="/root/.bun/bin:$PATH"

WORKDIR /opt/aionui
RUN npm install -g @iofficeai/aionui || mkdir -p /opt/aionui

COPY rootfs /
RUN chmod +x /etc/services.d/aionui/run 2>/dev/null || true
RUN chmod +x /etc/services.d/aionui/finish 2>/dev/null || true
RUN chmod +x /etc/cont-init.d/10-setup.sh 2>/dev/null || true
