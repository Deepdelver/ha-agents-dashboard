# Changelog

## 1.2.4
- Docs: clarify that the OmniRoute model must be selected in AionUi's model
  dropdown per conversation; the built-in default (OpenCode/Big Pickle) can hang.


## 1.2.3
- Fix the OpenCode provider config path: aioncore runs with `HOME=/data/aionui`,
  so `opencode.json` is now written to `/data/aionui/.config/opencode/` (was
  `/root/.config/opencode/`, which the spawned `opencode acp` never read).

## 1.2.2
- Add OmniRoute support: new options `omniroute_api_key` (masked),
  `omniroute_base_url` (default `http://db21ed7f-omniroute:20128/api/v1`) and
  `omniroute_model` (default `agy/gemini-3.1-flash-lite`).
- When `omniroute_api_key` is set, configure.sh writes
  `${HOME}/.config/opencode/opencode.json` with an OpenAI-compatible `omniroute`
  provider (key referenced via `{env:OMNIROUTE_API_KEY}`, never stored in the
  file) and passes the key to the agent as an environment override.
- Document the OmniRoute setup and the verified working model.

## 1.2.1
- Install the `opencode` CLI (pinned release binary) in the image so the
  builtin OpenCode ACP agent is detected without manual PATH setup.
- Add optional `openrouter_api_key`, `openai_api_key`, `anthropic_api_key`
  options (masked) and pass them to the OpenCode/Hermes agent overrides as
  environment variables when set.
- When an agent CLI is installed locally, configure.sh now sets
  `command_override` to the absolute path and runs a health check, so agents
  become usable without an ACP relay URL.
- Document the practical HA setup: OpenCode works locally in AionUi with a
  provider key; Hermes/OpenClaw are best connected via their own add-ons or via
  the ACP bridge / remote OpenClaw connection.


## 1.2.0
- Added `auth_username` and `auth_password` options. The add-on applies them to
  `aioncore` on every start, so the login no longer has to be generated and
  copied from the log. `auth_password` is a Home Assistant `password` option and
  is masked in the UI.
- Added `opencode_acp_url` and `hermes_acp_url`: when set, the add-on writes an
  `aionui-acp-bridge` wrapper, stores it through `/api/agents/<id>/overrides`
  and runs the agent health check. ACP has no network transport, so the listening
  half of the bridge runs in the add-on that owns the agent.
- Added `acp-bridge.py` (installed as `aionui-acp-bridge`): a standard-library
  Python relay between ACP stdio and a `tcp://` or `unix://` endpoint, in both
  `connect` and `listen` modes. The image now installs `python3-minimal` for it.
- Replaced the unused `hermes_api_url`, `opencode_api_url` and `openclaw_dir`
  options; they never configured anything.
- Documented why the installed add-ons cannot be driven directly: the OpenCode
  add-on is the managed V2 client without an `acp` subcommand, and the Hermes
  add-on has no startup-hook mechanism for a relay.


## 1.1.0
- Replaced the placeholder web page with the real AionUi web build: the upstream
  headless bundle (SPA + `aioncore` backend, pinned to AionUi 2.1.47) now runs in
  the container instead of a hardcoded HTML stub.
- `1.0.0` never installed AionUi: its Dockerfile ran `npm install -g
  @iofficeai/aionui`, a package that does not exist, and the fallback branch of
  the service script served a placeholder page.
- Added an nginx ingress layer (port 3000) that proxies `/api`, `/login`,
  `/logout`, `/health`, `/ws` to `aioncore` and serves the SPA from disk.
- Added `ingress-shim.js`: prefixes absolute same-origin URLs with the runtime
  ingress base, because Home Assistant strips
  `/api/hassio_ingress/<token>/` before proxying while the SPA requests
  root-absolute paths.
- First start generates the AionUi admin password through
  `aioncore`'s `/api/webui/reset-password` and logs username + password once
  (also written to `/data/aionui/credentials.txt`).
- Base image changed to Debian bookworm: `aioncore` is a glibc binary, so the
  Alpine base could not run it. The `aionui-web` bun-compiled binary is not used
  at all — it requires CPU features this host lacks (SIGILL on a QEMU
  `Virtual CPU version 2.5+`), only its `static/` and `bundled-aioncore/` assets
  are packaged.

## 1.0.0
- Initial release of AionUi add-on as an HA Supervisor Ingress add-on with bundled Node/Bun runtime.
- Added strict API integration support for Hermes Agent, OpenCode, and OpenClaw.
