# Changelog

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
