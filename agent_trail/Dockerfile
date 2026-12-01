ARG BUILD_FROM
FROM ${BUILD_FROM}

SHELL ["/bin/bash", "-o", "pipefail", "-c"]

RUN apk add --no-cache nodejs npm

RUN npm install -g @camtrik/agent-trail

COPY rootfs /
RUN chmod +x /etc/services.d/agent-trail/run 2>/dev/null || true
RUN chmod +x /etc/services.d/agent-trail/finish 2>/dev/null || true
RUN chmod +x /etc/cont-init.d/10-setup.sh 2>/dev/null || true
