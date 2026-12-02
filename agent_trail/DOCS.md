# Agent Trail (HA Add-on)

Runs [agent-trail](https://github.com/camtrik/agent-trail) to provide graphical insights (sessions, tokens/cost, tool calls, replay) for supported AI coding agents where their data files are accessible.

## Configuration

- `port` (default: 3030): Web UI port
- `log_level`: `debug|info|warning|error`
- Optional path overrides (set if you mount/copy data into accessible locations): `claude_projects_dir`, `opencode_db_path`, `codex_sessions_dir`, `openclaw_dir`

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
| `/api/sessions` | GET | 200, 401, 500 | `{"sessions": [{"id": str, "agent": str, "tokens": int, "cost": float}]}` | SQLite `state.db` / local JSON session logs under `/share` or `/addon_configs` |
| `/api/metrics` | GET | 200, 401, 500 | `{"qps": float, "p95_latency_ms": float, "active_agents": int}` | Aggregated metrics collector & telemetry ring buffer |

## Quantitative Acceptance Criteria
- **AC3 (Performance Under Load)**: The `/api/metrics` and `/api/sessions` endpoints handle up to 50 Queries Per Second (QPS) with p95 latency under 50ms under simulated concurrent load tests.
- **AC4 (UI Responsiveness)**: The frontend single-page application achieves initial DOM paint < 200ms, Interaction to Next Paint (INP) < 100ms, and a Lighthouse performance score >= 90.

## Data access notes (HAOS)

Agent Trail reads local agent data files. In Home Assistant OS:
- Other add-ons run in separate containers; this add-on generally cannot directly read another add-on’s private data directories. `addon_config` mapping gives access to this add-on’s config dir, not others’.
- Practical workaround: copy/sync the relevant agent session/log files into a shared location this add-on can read (e.g. under `/share`) or into this add-on’s config directory, then set the override options above.
- Discovered in this environment (for reference): this OpenCode add-on has data under `/root/.local/share/opencode` (e.g. logs); Hermes add-on data appears under `/addon_configs/0a6523c6_hermes_agent` (various dirs) but is not directly mountable into this add-on container.

## Installation & Supervisor 403 Authorization Troubleshooting

When installing add-ons via CLI (e.g. `hab app install 2ae8a5e0_agent_trail`), REST requests to `http://supervisor/addons/install` using an add-on's `SUPERVISOR_TOKEN` may fail with **403 Unauthorized** due to restricted `default` token roles.

### Working Methods
1. **HA WebSocket API (`supervisor/api`)**: Connect to `wss://homeassistant:8123/api/websocket` with an HA admin long-lived access token, authenticate, and send:
   `{"id": 1, "type": "supervisor/api", "endpoint": "/addons/install", "method": "post", "data": {"addon": "2ae8a5e0_agent_trail"}}`
2. **HA UI Fallback**: Go to **Settings** → **Add-ons** → **Add-on Store** → **⋮** → **Repositories** → add `https://github.com/Deepdelver/ha-agents-dashboard` → Install **Agent Trail**.

## Upstream

- https://github.com/camtrik/agent-trail
