# HA Agents Dashboard (Home Assistant Add-on Repo)

Home Assistant OS add-on repo providing a graphical dashboard/insights view for AI agents (Hermes, OpenCode, OpenClaw, etc.).

This repo is structured like the Hindsight HAOS add-on repo.

## Add-ons

- **agent-trail** (`2ae8a5e0_agent_trail`, port 3030): Local agent observability dashboard (based on [agent-trail](https://github.com/camtrik/agent-trail)). Shows sessions, token usage/cost, tool calls across supported agents (where data is accessible).

### Architectural Decision: Agent Trail vs General UIs
- **Needed alongside other UIs**: Yes. Agent Trail (`2ae8a5e0_agent_trail`, port 3030) is specialized in granular telemetry (token economics, cost tracking, tool call replay and debugging) rather than general chat or project management. It is actively maintained and required in parallel with general cowork interfaces.

## Installation (custom repo)

Add this repository URL in Home Assistant: **Settings → Add-ons → Add-on Store → ⋮ → Repositories**:

```
https://github.com/Deepdelver/ha-agents-dashboard
```

Then install the **Agent Trail** add-on (`2ae8a5e0_agent_trail`).

## Supervisor / CLI Installation & Authorization (Troubleshooting 403 Forbidden)

When performing automated or CLI add-on installations (such as `hab app install 2ae8a5e0_agent_trail`), direct REST API requests to `http://supervisor/addons/install` using an add-on's environment `SUPERVISOR_TOKEN` will return `403 Forbidden` (`unauthorized`). This occurs because standard add-on tokens have a restricted `default` role without store or add-on management permissions.

### Working Solutions & Fallbacks

1. **HA WebSocket API Method (Recommended for Agent/CLI Automation)**:
   Authenticate against the Home Assistant WebSocket API (`wss://homeassistant:8123/api/websocket`) using an HA admin long-lived access token (or BWS-managed admin token) and invoke the `supervisor/api` command:
   ```json
   {"id": 1, "type": "supervisor/api", "endpoint": "/addons/install", "method": "post", "data": {"addon": "2ae8a5e0_agent_trail"}}
   ```
   The WebSocket `supervisor/api` bridge accepts admin user tokens that are rejected by direct REST endpoints (`/api/hassio/*`).

2. **Home Assistant UI Fallback**:
   - Navigate to **Settings** → **Add-ons** → **Add-on Store** → **⋮** (top right) → **Repositories**.
   - Add repository URL: `https://github.com/Deepdelver/ha-agents-dashboard`.
   - Find and install **Agent Trail** (`2ae8a5e0_agent_trail`).

## Notes

- Live “connection” to other HA add-ons (Hermes/OpenCode/OpenClaw) depends on being able to read their session/log data paths. You may need to configure volume mounts/options in the add-on.
- This is a work in progress.

## Important: HAOS add-on data isolation

In Home Assistant OS, add-ons run in separate containers. A dashboard add-on cannot directly read another add-on’s private data. To get “live view” you typically must:
- export/copy relevant session/log files into a shared location the dashboard add-on can read (e.g. `/share`), or
- configure the dashboard add-on with explicit paths (if you mount them) via its options.

See `agent-trail/DOCS.md` for details.

## Alternative dashboards (researched candidates)

- **agent-trail** (included): multi-agent insights (tokens/cost/tool replay) — https://github.com/camtrik/agent-trail
- **mudrii/openclaw-dashboard** (OpenClaw-focused, Go, zero-dep): command center for OpenClaw — https://github.com/mudrii/openclaw-dashboard
- **OCWatch** (OpenCode-focused): real-time OpenCode activity (tree, tool calls, plan progress) — https://github.com/Postmodum37/ocwatch
- **OCD (Keeeeeeeks/opencode-dashboard)**: kanban/status board (event-driven) — https://github.com/Keeeeeeeks/opencode-dashboard

This repo currently ships the **Agent Trail** add-on. More add-ons can be added over time.
