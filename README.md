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

## Notes

- Live “connection” to other HA add-ons (Hermes/OpenCode/OpenClaw) depends on being able to read their session/log data paths. You may need to configure volume mounts/options in the add-on.
- This is a work in progress.
