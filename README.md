# HA Agents Dashboard (Home Assistant Add-on Repo)

Home Assistant OS add-on repo providing graphical dashboards and control centers for AI agents (Hermes Agent, OpenCode, OpenClaw, etc.).

This repo is structured like the Hindsight HAOS add-on repo.

## Add-ons

- **AionUi** (`aionui`): Unified AI Agent Control Center for Hermes Agent, OpenCode, and OpenClaw. Runs the upstream AionUi web build (SPA + `aioncore` backend, pinned to 2.1.47) behind an nginx ingress layer (`v1.1.0`, architectures: `aarch64`, `amd64`).
- **Agent Trail** (`2ae8a5e0_agent_trail`, port 3030): Local agent observability dashboard (based on [agent-trail](https://github.com/camtrik/agent-trail)). Shows sessions, token usage/cost, tool calls across supported agents (where data is accessible).

### Architectural Decision: Agent Trail vs General UIs
- **Needed alongside other UIs**: Yes. Agent Trail is specialized in granular telemetry (token economics, cost tracking, tool call replay and debugging) rather than general chat or project management. It can run alongside general cowork interfaces like AionUi.

## Installation (custom repo)

Add this repository URL in Home Assistant: **Settings → Add-ons → Add-on Store → ⋮ → Repositories**:

```
https://github.com/Deepdelver/ha-agents-dashboard
```

Then install **AionUi** (`aionui`) or **Agent Trail** (`2ae8a5e0_agent_trail`).

For full operational procedures, installation guides, configuration, troubleshooting, and rollback steps, see the [RUNBOOK.md](RUNBOOK.md).

## Supervisor / CLI Installation & Authorization (Troubleshooting 403 Forbidden)

When performing automated or CLI add-on installations (such as `hab app install aionui`), direct REST API requests to `http://supervisor/addons/install` using an add-on's environment `SUPERVISOR_TOKEN` will return `403 Forbidden` (`unauthorized`). This occurs because standard add-on tokens have a restricted `default` role without store or add-on management permissions.

### Working Solutions & Fallbacks

1. **HA WebSocket API Method (Recommended for Agent/CLI Automation)**:
   Authenticate against the Home Assistant WebSocket API (`wss://homeassistant:8123/api/websocket`) using an HA admin long-lived access token (or BWS-managed admin token) and invoke the `supervisor/api` command:
   ```json
   {"id": 1, "type": "supervisor/api", "endpoint": "/addons/install", "method": "post", "data": {"addon": "aionui"}}
   ```
   The WebSocket `supervisor/api` bridge accepts admin user tokens that are rejected by direct REST endpoints (`/api/hassio/*`).

2. **Home Assistant UI Fallback**:
   - Navigate to **Settings** → **Add-ons** → **Add-on Store** → **⋮** (top right) → **Repositories**.
   - Add repository URL: `https://github.com/Deepdelver/ha-agents-dashboard`.
   - Find and install **AionUi** (`aionui`).

## Notes

- Live “connection” to other HA add-ons (Hermes/OpenCode/OpenClaw) depends on being able to read their session/log data paths. You may need to configure volume mounts/options in the add-on.
- This is a work in progress.

## Important: HAOS add-on data isolation

In Home Assistant OS, add-ons run in separate containers. A dashboard add-on cannot directly read another add-on’s private data. To get “live view” you typically must:
- export/copy relevant session/log files into a shared location the dashboard add-on can read (e.g. `/share`), or
- configure the dashboard add-on with explicit paths (if you mount them) via its options.

See `aionui/DOCS.md` and `agent_trail/DOCS.md` for details.
