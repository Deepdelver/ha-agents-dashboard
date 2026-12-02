#!/usr/bin/with-contenv bashio
set -euo pipefail

bashio::log.info "Preparing AionUi add-on..."

LOG_LEVEL="$(bashio::config 'log_level' || echo info)"
# Fixed by config.yaml (ingress_port) so the Supervisor can always reach nginx.
PORT=3000

mkdir -p /data/aionui /run/aionui
echo "${LOG_LEVEL}" > /run/aionui/log_level
echo "${PORT}" > /run/aionui/ingress_port

# Render the ingress reverse-proxy config for the port the Supervisor assigned.
sed "s/__PORT__/${PORT}/g" /etc/nginx.conf.template > /run/aionui/nginx.conf

nginx -t -c /run/aionui/nginx.conf

bashio::log.info "AionUi configured: ingress port ${PORT}, log level ${LOG_LEVEL}, data in /data/aionui"
