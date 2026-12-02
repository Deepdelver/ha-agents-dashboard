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
| Add-on | 1.1.0 |
| Upstream AionUi bundle | 2.1.47 (`v2.1.47-final`) |
| aioncore backend | 0.1.58 |
| Base image | `ghcr.io/home-assistant/<arch>-base-debian:bookworm` |

`2.1.47` is pinned deliberately: it is the newest upstream tag that still
publishes `aionui-web-<version>-linux-<arch>.tar.gz` release assets. Later tags
ship no assets, and the upstream Dockerfile references build scripts that do not
exist in the repository, so building from source is not reproducible.

## First start: login credentials
`aioncore` starts in `--local` mode (Home Assistant ingress already authenticates
the request), but the SPA still needs a login session. On the first start the
add-on asks the backend for a generated admin password and:

- logs it once as a warning: `AionUi login created — username: admin password: …`
- writes it to `/data/aionui/credentials.txt` (mode 600)

Change it in AionUi → Settings after signing in. The password is only generated
while `needs_setup` is true, so restarts never invalidate an existing session.

## Configuration
| Option | Purpose |
|---|---|
| `log_level` | `aioncore` log level (`debug`, `info`, `warning`, `error`). |
| `hermes_api_url`, `opencode_api_url`, `openclaw_dir` | Reserved integration hints; not consumed by the add-on runtime yet. |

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
