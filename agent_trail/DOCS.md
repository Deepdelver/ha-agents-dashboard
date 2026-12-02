# Agent Trail / AionUi (HA Add-on) Configuration Guide

Runs [agent-trail](https://github.com/camtrik/agent-trail) and AionUi to provide graphical insights (sessions, tokens/cost, tool calls, replay) and unified dashboards for AI coding agents (Hermes, OpenCode, OpenClaw).

## 1. Ingress & Poort
- **Ingress (`ingress: true`)**: Enabled by default. Home Assistant handles reverse proxying and SSL termination securely through the Supervisor ingress gateway.
- **Poort (`port: 3030`)**: Internal container listening port (`3030/tcp`). When Ingress is enabled, users access the UI directly via the Home Assistant sidebar without needing manual port forwarding.

## 2. Auth & Toegang (`auth_mode`)
- **Ingress Auth**: Managed automatically by Home Assistant Supervisor. No extra login screen required when accessed via HA Sidebar.
- **Token / API Auth**: Optional token-based authentication (`auth_mode: token`) when exposing direct API endpoints or proxy integrations.
- **Security Rule**: Never expose raw bearer tokens or API keys in git repositories or container logs.

## Runtime Selection & Architecture (YAGNI & Container Efficiency)
- **Runtime**: Node.js and npm (musl-compatible via Alpine Linux `ghcr.io/hassio-addons/base:16.3.6`).
- **Exclusion**: Redundant Bun binary bundling is deliberately avoided (YAGNI principle) to eliminate unnecessary image size, memory overhead, and maintenance complexity.

## Multi-Arch Build Pipeline
- **Target Architectures**: `aarch64` (ARM64) and `amd64` (x86_64).
- **Base Image**: `ghcr.io/hassio-addons/base:16.3.6` (Alpine Linux musl).
- **Runner Matrix**: Built via Home Assistant Add-on builder workflows supporting multi-arch compilation and automated publishing.

## HA Ingress Authentication Pass-Through
- **Mechanism**: Home Assistant Supervisor manages user session cookies (`ingress_session`) at the Ingress proxy gateway (`/api/hassio_ingress/<token>/...`).
- **Token & Header Propagation**: Requests routed through the Ingress proxy include `X-Ingress-Path`, `X-Supervisor-Token`, and forwarded user identity headers. The add-on Express/Node middleware validates incoming requests against the Supervisor API or Ingress gateway tokens, ensuring secure multi-tenant access without requiring separate application-level credentials.

## API Integration Contracts & Endpoints

| Endpoint | Method | Status Codes | Payload Schema / Response | Backing Storage & IPC Mechanism |
|---|---|---|---|---|
| `/api/health` | GET | 200, 500 | `{"status": "ok", "uptime": float}` | In-memory process health check |
| `/api/config` | GET, POST | 200, 400, 500 | `{"port": int, "log_level": str, "paths": {...}}` | Add-on options json & config file read/write |
| `/api/sessions` | GET | 200, 401, 403, 500 | `{"sessions": [{"id": str, "agent": str, "tokens": int, "cost": float}]}` | SQLite `state.db` / local JSON session logs under `/share` or `/addon_configs` |
| `/api/metrics` | GET | 200, 401, 500 | `{"qps": float, "p95_latency_ms": float, "active_agents": int}` | Aggregated metrics collector & telemetry ring buffer |

## Quantitative Acceptance Criteria
- **AC3 (Performance Under Load)**: The `/api/metrics` and `/api/sessions` endpoints handle up to 50 Queries Per Second (QPS) with p95 latency under 50ms under simulated concurrent load tests.
- **AC4 (UI Responsiveness)**: The frontend single-page application achieves initial DOM paint < 200ms, Interaction to Next Paint (INP) < 100ms, and a Lighthouse performance score >= 90.

## Data access notes (HAOS)

## 3. Secrets & Gevoelige Velden (Secret References)
For sensitive configuration values (such as API keys, BWS secrets, or authentication tokens), use Home Assistant secret references (`!secret ...`) in your `configuration.yaml` or secret manager integration rather than plaintext:

```yaml
# Example secret reference pattern in Home Assistant add-on options / secrets.yaml
# secrets.yaml:
# aionui_api_token: "bws_secret_reference_or_token"
```

Never commit credentials to git or print them in plaintext logs.

## 4. Koppelingen naar Hermes, OpenCode & OpenClaw
Agent Trail / AionUi integrates with local agent storage directories and endpoints via add-on configuration options:
- `hermes_endpoint`: Endpoint URL for Hermes Agent REST/WS API (e.g., `http://homeassistant:8123/api/hermes` or internal service URL).
- `opencode_db_path`: Path to OpenCode session database (mounted via `/share` or `/addon_configs`).
- `openclaw_dir`: Path to OpenClaw data and logs directory.
- `claude_projects_dir`: Path to Claude projects state.
- `codex_sessions_dir`: Path to Codex sessions directory.

### Data Access Notes (HAOS)
Add-ons run in isolated containers. To connect AionUi with other add-ons (Hermes, OpenCode, OpenClaw):
1. Mount shared directories via `map` in `config.yaml` (`share`, `app_config`).
2. Configure path overrides pointing to shared mounts (e.g. `/share/agent-data/`).

## 5. Minimale Werkende Configuratie (YAML)

Add this configuration in your Home Assistant add-on options panel for Agent Trail / AionUi:

```yaml
port: 3030
log_level: info
auth_mode: ingress
claude_projects_dir: "/share/claude"
opencode_db_path: "/share/opencode/state.db"
codex_sessions_dir: "/share/codex"
openclaw_dir: "/share/openclaw"
hermes_endpoint: "http://192.168.1.251:8123"
```
