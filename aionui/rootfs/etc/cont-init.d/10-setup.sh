#!/usr/bin/with-contenv bashio
set -euo pipefail

bashio::log.info "Setting up AionUi add-on..."

PORT=$(bashio::config 'port' || echo "3000")
LOG_LEVEL=$(bashio::config 'log_level' || echo "info")

echo "${PORT}" > /var/run/aionui_port
echo "${LOG_LEVEL}" > /var/run/aionui_loglevel

mkdir -p /data/aionui
bashio::log.info "AionUi initialized on port ${PORT}"
