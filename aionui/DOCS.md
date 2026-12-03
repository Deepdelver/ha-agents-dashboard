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
| Add-on | 1.2.4 |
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
| `openrouter_api_key` | Optional (masked). Passed as `OPENROUTER_API_KEY` to configured agents. |
| `openai_api_key` | Optional (masked). Passed as `OPENAI_API_KEY` to configured agents. |
| `anthropic_api_key` | Optional (masked). Passed as `ANTHROPIC_API_KEY` to configured agents. |
| `omniroute_api_key` | Optional (masked). Enables the OmniRoute provider for the local OpenCode CLI (passed as `OMNIROUTE_API_KEY`). |
| `omniroute_base_url` | OpenAI-compatible OmniRoute base URL. Default `http://db21ed7f-omniroute:20128/api/v1`. |
| `omniroute_model` | Default OmniRoute model. Default `agy/gemini-3.1-flash-lite` (verified working). |
| `opencode_acp_url` | ACP endpoint of an OpenCode ACP server, e.g. `tcp://host:7801`. Empty uses the local OpenCode CLI when installed. |
| `hermes_acp_url` | ACP endpoint of a Hermes ACP server, e.g. `tcp://host:7802`. Empty uses the local Hermes CLI when installed. |

## Agents (OpenCode / Hermes / OpenClaw)

AionUi drives agents through the **Agent Client Protocol (ACP)**, which speaks
over stdio: it spawns `opencode acp` / `hermes acp` itself. There is no network
ACP port, so an agent that runs in another add-on needs either a relay or a
local CLI inside this container.

**What this add-on does on start (configure.sh):**

1. Applies `auth_username` / `auth_password` to AionUi.
2. For each agent with a configured `*_acp_url`, writes an `aionui-acp-bridge`
   wrapper, stores it via `/api/agents/<id>/overrides`, and runs a health check.
3. For each agent with no URL but a local CLI on `PATH`, stores the absolute
   command path as override and runs a health check.
4. Passes any set API-key options as `env_override` entries (values are never
   logged).
5. If `omniroute_api_key` is set, writes `/data/aionui/.config/opencode/opencode.json`
   (aioncore's HOME) with an OpenAI-compatible `omniroute` provider (key via
   `{env:OMNIROUTE_API_KEY}`) so the local OpenCode CLI can use OmniRoute without
   any other provider.

### OmniRoute (recommended OpenCode backend here)

[OmniRoute](https://github.com/Deepdelver) is an OpenAI-compatible router add-on
(`db21ed7f_omniroute`) on the same `hassio` network. Set `omniroute_api_key` and
the add-on points the bundled OpenCode CLI at it:

- `omniroute_base_url` default `http://db21ed7f-omniroute:20128/api/v1`
  (host-LAN alternative: `http://192.168.1.251:20128/api/v1`).
- `omniroute_model` default `agy/gemini-3.1-flash-lite` — verified working with
  the OmniRoute key. Many `auto/*` and "cooling down" models are unavailable at
  times; switch the model in AionUi when more capacity returns.
- The key is passed only as an environment override and referenced in the config
  file as `{env:OMNIROUTE_API_KEY}`; it is never written to disk or logged.
- **In AionUi, pick the model** `OmniRoute agy/gemini-3.1-flash-lite` in the
  OpenCode agent's model dropdown for each conversation. The built-in default
  (`OpenCode/Big Pickle`, a free Zen model) can hang; the OmniRoute model is the
  verified working choice.

### Best practice in this Home Assistant setup

| Agent | Recommended setup | Notes |
|---|---|---|
| **OpenCode** | Use the local CLI bundled in this image (detected automatically), backed by OmniRoute (`omniroute_api_key`) or a direct provider key. | Gives full AionUi ACP control (chat, tool calls, permissions, tasks). This is a separate OpenCode instance from the OpenCode HA add-on. |
| **Hermes** | Run `acp-bridge.py listen tcp://0.0.0.0:7802 -- hermes acp` in the Hermes add-on/container, then set `hermes_acp_url`. | Hermes has `hermes acp` and a rich toolset; bridging preserves its existing config/auth. Running Hermes inside this container is **not** recommended (it bootstraps a second runtime against `/config`). |
| **OpenClaw** | Install/configure `openclaw` CLI where reachable, or connect as remote OpenClaw if a gateway is reachable. | AionUi remote agents currently support OpenClaw only. OpenClaw gateway in HA add-ons is often loopback-bound; check bind/auth before exposing. |

### ACP bridge (cross-add-on)

The image ships `acp-bridge.py` as `aionui-acp-bridge` (stdlib Python only):

```sh
# On the add-on that owns the agent:
python3 acp-bridge.py listen tcp://0.0.0.0:7802 -- hermes acp

# In this add-on, set:
#   hermes_acp_url: tcp://<agent-host>:7802
```

### Task/control insight

- AionUi gives session/chat/tool control for agents it can drive over ACP.
- Hermes also exposes an OpenAI-compatible/API server and jobs/sessions endpoints when its gateway/API server is enabled; use that for job/task visibility outside AionUi.
- OpenCode has `opencode serve/web` and CLI; the HA OpenCode add-on is a managed V2 client and is separate from AionUi's local OpenCode CLI.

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
