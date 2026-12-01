# My Virtual Office (HAOS add-on wrapper)

Packages upstream **My Virtual Office** (https://github.com/eliautobot/my-virtual-office), a self-hosted pixel-art/3D virtual office dashboard for AI agents. Upstream says it connects to OpenClaw (default), Hermes, and others (e.g. OpenCode, Codex, Claude Code), depending on provider setup.

This add-on wraps the upstream Docker image `ghcr.io/eliautobot/my-virtual-office:0.13.1` with Home Assistant OS add-on packaging.

## Run

After installing this custom repo add-on, open **Web UI** (`http://<ha-host>:8090/setup`). Use the upstream setup wizard (license key or demo; connect providers; security options). Default in-app data dir is `/data/vo-data` inside the add-on (persisted by HA).

## Connecting to agents in HAOS (important)

HAOS add-ons run in separate containers; `127.0.0.1` inside this add-on does NOT reach other add-ons.

- OpenClaw default gateway address upstream is `ws://127.0.0.1:18789` on same machine; in HAOS you must use a reachable address (e.g. OpenClaw add-on hostname on the HA network + port it actually listens on) and ensure OpenClaw gateway is reachable (not loopback-only). You may need to configure OpenClaw `gateway.bind` to LAN / use host networking where supported, and approve pairing device (`openclaw devices approve ...`).
- Hermes and OpenCode: configure providers in the app UI (Providers) per upstream docs; you need reachable endpoints and any required credentials. Do NOT commit secrets to this repo.
- If providers/agents are only reachable on your LAN/host, adjust networking/ports accordingly in HA/HAOS. This wrapper does not reconfigure other add-ons.

## Notes

- Security: upstream offers optional passcode/auth; restrict access appropriately (do not expose publicly without protection). No secrets are embedded in this repo.
- This wrapper is minimal and needs test-install/validation on your HAOS system; upstream Docker is the supported runtime, but exact HA add-on S6 integration may need adjustments.
