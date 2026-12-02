# HA Agents Dashboard (Home Assistant Add-on Repo)

Home Assistant OS add-on repo providing a graphical dashboard/insights view for AI agents (Hermes, OpenCode, OpenClaw, etc.).

This repo is structured like the Hindsight HAOS add-on repo.

## Add-ons

- **agent-trail**: Local agent observability dashboard (based on [agent-trail](https://github.com/camtrik/agent-trail)). Shows sessions, token usage/cost, tool calls across supported agents (where data is accessible).

## Installation (custom repo)

Add this repository URL in Home Assistant: **Settings → Add-ons → Add-on Store → ⋮ → Repositories**:

```
https://github.com/Deepdelver/ha-agents-dashboard
```

Then install the **Agent Trail** add-on.

### Repository Registration & Naming Note
- **Exact Repo URL**: `https://github.com/Deepdelver/ha-agents-dashboard`
- **Store Repository Name**: `HA Agents Dashboard`
- **Store Repository Slug**: `2ae8a5e0`
- **Add-on Slug**: `2ae8a5e0_agent_trail`
- **Naming Discrepancy**: While sometimes referred to as `deepdelver-ha-agents-dashboards`, the actual GitHub repository name is `ha-agents-dashboard` (singular). The URL `https://github.com/Deepdelver/ha-agents-dashboard` is successfully registered and visible in the Home Assistant Add-on Store.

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
