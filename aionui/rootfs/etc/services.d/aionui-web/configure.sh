#!/usr/bin/with-contenv bashio
# Applies the add-on options to the running aioncore instance: login credentials
# and the ACP agent endpoints. Runs once per start, after /health is up.
set -euo pipefail

CORE="http://127.0.0.1:25808"
STATE_DIR=/run/aionui

api() {
    local method=$1 path=$2 payload=${3:-}
    if [ -n "${payload}" ]; then
        curl -sf -m 20 -X "${method}" "${CORE}${path}" \
            -H 'Content-Type: application/json' -d "${payload}"
    else
        curl -sf -m 20 -X "${method}" "${CORE}${path}"
    fi
}

apply_login() {
    local username="" password=""
    if bashio::config.has_value 'auth_username'; then
        username="$(bashio::config 'auth_username')"
    fi
    if bashio::config.has_value 'auth_password'; then
        password="$(bashio::config 'auth_password')"
    fi

    if [ -n "${password}" ]; then
        if [ -n "${username}" ]; then
            api POST /api/webui/change-username \
                "$(jq -nc --arg u "${username}" '{new_username:$u}')" >/dev/null
        fi
        api POST /api/webui/change-password \
            "$(jq -nc --arg p "${password}" '{new_password:$p}')" >/dev/null
        bashio::log.info "Login applied from add-on options (username: ${username:-unchanged})."
        return 0
    fi

    # No password in the options: keep the first-run behaviour so a fresh
    # install is usable without editing the configuration first.
    local status
    status="$(curl -sf -m 5 "${CORE}/api/auth/status" 2>/dev/null || true)"
    if printf '%s' "${status}" | grep -q '"needs_setup":true'; then
        local generated
        generated="$(api POST /api/webui/reset-password '{}' \
            | jq -r '.data.new_password // empty' 2>/dev/null || true)"
        if [ -n "${generated}" ]; then
            umask 077
            printf 'username: %s\npassword: %s\n' "${username:-admin}" "${generated}" \
                > /data/aionui/credentials.txt
            chmod 600 /data/aionui/credentials.txt
            bashio::log.warning "AionUi login created — username: ${username:-admin}  password: ${generated}"
            bashio::log.warning "Stored in /data/aionui/credentials.txt. Set auth_username/auth_password in the add-on options to control this yourself."
        else
            bashio::log.warning "Could not generate the initial AionUi password."
        fi
    fi
}

agent_id() {
    local backend=$1
    curl -sf -m 10 "${CORE}/api/agents/management" \
        | jq -r --arg backend "${backend}" \
            '.data[] | select(.backend == $backend) | .id' 2>/dev/null | head -n 1
}

agent_env_overrides() {
    # Build a JSON array of {name,value} from optional add-on options. Keys are
    # passed only when set; values never logged.
    local env_json="[]"
    local name opt val
    for name in OPENROUTER_API_KEY OPENAI_API_KEY ANTHROPIC_API_KEY OMNIROUTE_API_KEY; do
        opt="$(printf '%s' "${name}" | tr '[:upper:]' '[:lower:]')"
        val="$(bashio::config "${opt}" 2>/dev/null || true)"
        if [ -n "${val}" ]; then
            env_json="$(printf '%s' "${env_json}" | jq --arg n "${name}" --arg v "${val}" '. + [{name:$n,value:$v}]')"
        fi
    done
    printf '%s' "${env_json}"
}

write_opencode_provider_config() {
    # Point the local OpenCode CLI at an OpenAI-compatible OmniRoute gateway.
    # The API key is referenced via {env:...} so it never lands in the file.
    # aioncore (the parent that spawns `opencode acp`) runs with HOME=/data/aionui,
    # so OpenCode reads its config from /data/aionui/.config/opencode — not /root.
    local key base model cfg_dir cfg
    key="$(bashio::config 'omniroute_api_key' 2>/dev/null || true)"
    [ -z "${key}" ] && return 0

    base="$(bashio::config 'omniroute_base_url' 2>/dev/null || true)"
    [ -z "${base}" ] && base="http://db21ed7f-omniroute:20128/api/v1"
    model="$(bashio::config 'omniroute_model' 2>/dev/null || true)"
    [ -z "${model}" ] && model="agy/gemini-3.1-flash-lite"

    cfg_dir="/data/aionui/.config/opencode"
    mkdir -p "${cfg_dir}"
    cfg="${cfg_dir}/opencode.json"
    jq -n --arg base "${base}" --arg model "${model}" \
        '{provider:{omniroute:{
            npm:"@ai-sdk/openai-compatible",
            name:"OmniRoute",
            options:{baseURL:$base,apiKey:"{env:OMNIROUTE_API_KEY}"},
            models:($model as $m | {($m):{name:("OmniRoute "+$m)}})
        }}}' > "${cfg}"
    chmod 644 "${cfg}"
    bashio::log.info "OpenCode: OmniRoute provider configured (model: ${model})."
}

configure_agent() {
    local backend=$1 url=$2 id wrapper override result status message local_cmd
    local env_json
    env_json="$(agent_env_overrides)"

    id="$(agent_id "${backend}")"
    if [ -z "${id}" ] || [ "${id}" = "null" ]; then
        bashio::log.warning "Agent ${backend}: not present in this AionUi build, skipping."
        return 0
    fi

    if [ -n "${url}" ]; then
        wrapper="${STATE_DIR}/acp-${backend}.sh"
        {
            printf '#!/bin/sh\n'
            printf 'exec /usr/local/bin/aionui-acp-bridge connect %s\n' "$(printf "'%s'" "${url}")"
        } > "${wrapper}"
        chmod 755 "${wrapper}"
        override="$(jq -nc --arg command "${wrapper}" --argjson env "${env_json}" \
            '{command_override:$command, env_override:$env}')"
    else
        local_cmd="$(command -v "${backend}" 2>/dev/null || true)"
        if [ -z "${local_cmd}" ]; then
            bashio::log.info "Agent ${backend}: no ACP endpoint and no local CLI found, left unchanged."
            return 0
        fi
        override="$(jq -nc --arg command "${local_cmd}" --argjson env "${env_json}" \
            '{command_override:$command, env_override:$env}')"
        bashio::log.info "Agent ${backend}: using local CLI ${local_cmd}."
    fi

    if ! api PUT "/api/agents/${id}/overrides" "${override}" >/dev/null; then
        bashio::log.warning "Agent ${backend}: could not store the agent override."
        return 0
    fi

    result="$(api POST "/api/agents/${id}/health-check" '{}' 2>/dev/null || true)"
    status="$(printf '%s' "${result}" | jq -r '.data.status // "unknown"' 2>/dev/null || echo unknown)"
    message="$(printf '%s' "${result}" | jq -r '.data.last_check_error_message // empty' 2>/dev/null || true)"

    if [ "${status}" = "online" ] || [ "${status}" = "ready" ] || [ "${status}" = "available" ]; then
        bashio::log.info "Agent ${backend}: ready (status: ${status})."
    else
        bashio::log.warning "Agent ${backend}: not ready (status: ${status}${message:+ — ${message}})."
    fi
}

mkdir -p "${STATE_DIR}"

apply_login
write_opencode_provider_config
configure_agent opencode "$(bashio::config 'opencode_acp_url' 2>/dev/null || true)"
configure_agent hermes "$(bashio::config 'hermes_acp_url' 2>/dev/null || true)"
