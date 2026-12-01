#!/usr/bin/with-contenv bashio
set -euo pipefail

bashio::log.info "Setting up Agent Trail add-on..."

PORT=$(bashio::config 'port' || echo "3030")
LOG_LEVEL=$(bashio::config 'log_level' || echo "info")

echo "${PORT}" > /var/run/agenttrail_port
echo "${LOG_LEVEL}" > /var/run/agenttrail_loglevel

# Create common data dirs (agent-trail looks in home dirs by default; we can try to help)
mkdir -p /data/agent-trail
bashio::log.info "Agent Trail will run on port ${PORT}"
