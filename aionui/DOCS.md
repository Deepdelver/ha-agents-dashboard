# AionUi (HA Supervisor Ingress Add-on)

AionUi is the unified AI Agent Control Center for Hermes Agent, OpenCode and
OpenClaw. This add-on runs the **real** AionUi web build — the upstream SPA plus
the `aioncore` backend — behind Home Assistant Supervisor ingress.

## Features
- **Supervisor Ingress**: open AionUi from the Home Assistant sidebar; no port is
  exposed to the network (`ports: 3000/tcp: null`).
- **AionUi itself, not a stub**: `static/` and `bundled-aioncore/` from the
  upstream headless release bundle are packaged and run in-container.
- **Persistent state**: the backend database, workspace and credentials live in
  `/data/aionui`, so they survive add-on restarts and updates.

## Versions
| Component | Version |
|---|---|
| Add-on | 1.2.0 |
| Upstream AionUi bundle | 2.1.47 (`v2.1.47-final`) |
| aioncore backend | 0.1.58 |
| Base image | `ghcr.io/home-assistant/<arch>-base-debian:bookworm` |

`2.1.47` is pinned deliberately: it is the newest upstream tag that still
publishes `aionui-web-<version>-linux-<arch>.tar.gz` release assets. Later tags
ship no assets, and the upstream Dockerfile references build scripts that do not
exist in the repository, so building from source is not reproducible.

## Login credentials
`aioncore` starts in `--local` mode (Home Assistant ingress already authenticates
the request), but the SPA still needs a login session.

Set `auth_username` / `auth_password` in the add-on options and the add-on applies
them on every start (`/api/webui/change-username` and `/api/webui/change-password`).
`auth_password` is a Home Assistant `password` option, so it is masked in the UI.

Leave `auth_password` empty to keep the first-run behaviour: the add-on asks the
backend for a generated password, logs it once and writes it to
`/data/aionui/credentials.txt` (mode 600). That only happens while `needs_setup`
is true, so restarts never invalidate an existing password.

## Configuration
| Option | Purpose |
|---|---|
| `log_level` | `aioncore` log level (`debug`, `info`, `warning`, `error`). |
| `auth_username` | Login name applied at start. Empty keeps the current name. |
| `auth_password` | Login password applied at start (masked). Empty = generated once on first start. |
| `opencode_acp_url` | ACP endpoint of an OpenCode ACP server, e.g. `tcp://host:7801`. Empty leaves the agent untouched. |
| `hermes_acp_url` | ACP endpoint of a Hermes ACP server, e.g. `tcp://host:7802`. Empty leaves the agent untouched. |

## Agents (OpenCode / Hermes)
AionUi drives both agents through the **Agent Client Protocol (ACP)**, which only
speaks over stdio: it spawns `opencode acp` / `hermes acp` itself. An agent that
runs in another add-on therefore needs a relay, because there is no ACP port to
connect to.

The image ships `acp-bridge.py` as `aionui-acp-bridge`. When `opencode_acp_url`
or `hermes_acp_url` is set, the add-on writes a wrapper for that agent, stores it
through `/api/agents/<id>/overrides` and runs a health check. Nothing has to be
clicked in the UI.

Run the listening half inside the add-on that owns the agent (same script, which
only needs Python 3 and is part of this repository):

```sh
python3 acp-bridge.py listen tcp://0.0.0.0:7802 -- hermes acp
```

Then set `hermes_acp_url: tcp://<agent-add-on-host>:7802` here.

Known limits of this Home Assistant installation:

| Agent | Status |
|---|---|
| Hermes | `hermes acp` exists (`acp_adapter/entry.py`), but the Hermes add-on has no startup-hook mechanism, so the relay has to be started there. Do **not** run Hermes inside this add-on: it bootstraps a second Hermes runtime against the shared `/config`. |
| OpenCode | The installed OpenCode add-on is the managed **V2** client (`opencode --help` lists only `terminal`, `run`, `api`, `status`); it has no `acp` subcommand, so there is no ACP server to bridge. |
| OpenClaw | AionUi supports OpenClaw both as ACP agent and as a remote agent, but only when an `openclaw` binary or OpenClaw gateway is reachable from this container. |

## How the ingress path works
Home Assistant proxies the add-on at `/api/hassio_ingress/<token>/` and **strips**
that prefix before forwarding, while the AionUi SPA requests root-absolute paths
(`/api/...`, `/login`, `/ws`). Two pieces bridge that:

1. `rootfs/etc/nginx.conf.template` — nginx listens on the ingress port, serves
   `static/` and proxies the API/auth/websocket prefixes to `aioncore` on
   `127.0.0.1:25808`. It also strips `X-Frame-Options`/CSP from proxied
   responses so the UI can render inside the Home Assistant iframe.
2. `ingress-shim.js` — injected into the SPA shell, patches `fetch`, XHR,
   `WebSocket`, `EventSource` and `history.pushState` to prefix same-origin
   absolute URLs with the runtime ingress base. Without it, `/api/...` calls
   escape the ingress mount and hit Home Assistant itself.

## Troubleshooting
| Symptom | Cause | Fix |
|---|---|---|
| Login page, no credentials known | Password already generated earlier | Read `/data/aionui/credentials.txt`, or reset through AionUi settings. |
| Blank page / 502 in ingress | `aioncore` not up yet or crashed | Check the add-on log for `aioncore` lines, then `GET /health` from inside the container. |
| API calls return Home Assistant pages | Ingress shim not served | Confirm `/__aionui_ingress.js` returns 200 via the ingress URL; check `nginx -t` output in the add-on log. |
| `500` for `/` and assets | File permissions | Rebuild; the image sets `chmod -R a+rX /opt/aionui`. |
| `Agent ...: ACP endpoint ... not reachable yet` in the log | No relay listening on that URL | Start `acp-bridge.py listen ...` in the add-on that owns the agent, then restart this add-on. |
| Login rejected after changing the options | Options not applied yet | Restart the add-on; the options are applied after `aioncore` reports healthy. |
