# AionUi (HA Supervisor Ingress Add-on)

AionUi is the unified AI Agent Control Center for Hermes Agent, OpenCode, and OpenClaw, packaged as a Home Assistant Supervisor Ingress add-on with a bundled Node and Bun runtime.

## Features
- **Supervisor Ingress**: Securely access AionUi directly from Home Assistant sidebar without exposing open ports to WAN.
- **Unified Control**: Connects Hermes Agent, OpenCode, and OpenClaw sessions and metrics.
- **Node & Bun Runtime**: Bundled container environment for high-performance frontend and backend execution.

## Configuration
Configure `port`, `log_level`, `hermes_api_url`, `opencode_api_url`, and `openclaw_dir` via the Home Assistant Add-on configuration tab.
