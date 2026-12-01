# Agent Trail (HA Add-on)

This add-on runs [agent-trail](https://github.com/camtrik/agent-trail), a local dashboard for AI coding agent session insights (tokens, cost, tool calls, replay) where data files are accessible.

## Configuration

- `port` (default: 3030): Web UI port
- `log_level`: `debug|info|warning|error`

## Data sources (important)

Agent Trail reads agent session data from common locations (e.g. Claude projects, OpenCode DB, Codex sessions, OpenClaw dirs). In HAOS add-ons, those files may live in other add-ons’ data or in shared paths.

Options:
- Put/copy relevant data into the add-on’s mapped **share** (e.g. `/share/...`) and the add-on will try to map common subpaths.
- Or extend the add-on to mount additional paths (advanced).

## Notes

- This add-on is experimental. Live integration with other HA add-ons (Hermes/OpenCode/OpenClaw) depends on where those add-ons store logs/data and whether they are accessible.
- For full details, see the upstream project: https://github.com/camtrik/agent-trail
