# Agent Trail (HA Add-on)

Runs [agent-trail](https://github.com/camtrik/agent-trail) to provide graphical insights (sessions, tokens/cost, tool calls, replay) for supported AI coding agents where their data files are accessible.

## Configuration

- `port` (default: 3030): Web UI port
- `log_level`: `debug|info|warning|error`
- Optional path overrides (set if you mount/copy data into accessible locations): `claude_projects_dir`, `opencode_db_path`, `codex_sessions_dir`, `openclaw_dir`

## Data access notes (HAOS)

Agent Trail reads local agent data files. In Home Assistant OS:
- Other add-ons run in separate containers; this add-on generally cannot directly read another add-on’s private data directories. `addon_config` mapping gives access to this add-on’s config dir, not others’.
- Practical workaround: copy/sync the relevant agent session/log files into a shared location this add-on can read (e.g. under `/share`) or into this add-on’s config directory, then set the override options above.
- Discovered in this environment (for reference): this OpenCode add-on has data under `/root/.local/share/opencode` (e.g. logs); Hermes add-on data appears under `/addon_configs/0a6523c6_hermes_agent` (various dirs) but is not directly mountable into this add-on container.

## Upstream

- https://github.com/camtrik/agent-trail
