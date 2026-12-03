#!/usr/bin/env python3
"""Verify the AionUi add-on actually packages and runs AionUi.

The 1.0.0 packaging shipped a hardcoded placeholder page because it installed a
non-existent npm package (`@iofficeai/aionui`). These checks fail if that
regression comes back: the add-on must run the upstream aioncore backend behind
nginx, must not contain a fallback stub server, and must declare the glibc base
image that aioncore needs.
"""
import json
import re
from pathlib import Path

try:
    import yaml
except ImportError:
    yaml = None

REPO = Path(__file__).resolve().parents[2]
AIONUI_DIR = REPO / "aionui"
CONFIG_YAML = AIONUI_DIR / "config.yaml"
DOCKERFILE = AIONUI_DIR / "Dockerfile"
BUILD_JSON = AIONUI_DIR / "build.json"
VERSIONS_JSON = AIONUI_DIR / "versions.json"
NGINX_TEMPLATE = AIONUI_DIR / "rootfs" / "etc" / "nginx.conf.template"
SHIM = AIONUI_DIR / "ingress-shim.js"
BRIDGE = AIONUI_DIR / "acp-bridge.py"
CONFIGURE = AIONUI_DIR / "rootfs" / "etc" / "services.d" / "aionui-web" / "configure.sh"
WEB_RUN = AIONUI_DIR / "rootfs" / "etc" / "services.d" / "aionui-web" / "run"
SERVICES = AIONUI_DIR / "rootfs" / "etc" / "services.d"


def read(path):
    assert path.is_file(), f"{path} must exist"
    return path.read_text(encoding="utf-8")


def test_metadata():
    config_text = read(CONFIG_YAML)
    if yaml:
        cfg = yaml.safe_load(config_text)
    else:
        cfg = {}
        for line in config_text.splitlines():
            for key in ("slug", "version"):
                if line.startswith(f"{key}:"):
                    cfg[key] = line.split(":", 1)[1].strip().strip('"')
            if line.startswith("ingress:"):
                cfg["ingress"] = "true" in line.lower()

    assert cfg.get("slug") == "aionui", f"expected slug aionui, got {cfg.get('slug')}"
    assert cfg.get("ingress") is True, "ingress must stay enabled"
    assert re.fullmatch(r"\d+\.\d+\.\d+", str(cfg.get("version"))), cfg.get("version")
    assert str(cfg.get("version")) != "1.0.0", "1.0.0 served a placeholder page"

    build_data = json.loads(read(BUILD_JSON))
    base = build_data.get("build_from", {})
    for arch in ("aarch64", "amd64"):
        assert arch in base, f"missing build_from entry for {arch}"
        assert "debian" in base[arch], f"{arch} base must be Debian (glibc) for aioncore"

    versions = json.loads(read(VERSIONS_JSON))
    assert versions.get("aionui") == str(cfg.get("version")), versions
    assert "aioncore" in versions, "aioncore version must be recorded"


def test_dockerfile_packages_upstream_bundle():
    dockerfile = read(DOCKERFILE)
    assert "github.com/iOfficeAI/AionUi/releases/download" in dockerfile, \
        "must download the upstream AionUi release bundle"
    assert "aionui-web-" in dockerfile, "release asset name missing"
    assert "sha256" in dockerfile, "release asset must be checksum-verified"
    assert "bundled-aioncore" in dockerfile, "aioncore backend must be packaged"
    assert "nginx" in dockerfile, "ingress reverse proxy must be installed"
    assert "@iofficeai/aionui" not in dockerfile, \
        "the non-existent npm package must not come back"


def test_services_run_aioncore_not_a_stub():
    runs = sorted(SERVICES.glob("*/run"))
    assert runs, "at least one s6 service must exist"
    combined = "\n".join(read(path) for path in runs)

    assert "aioncore" in combined, "a service must launch the aioncore backend"
    assert "--local" in combined, "aioncore runs local because HA ingress authenticates"
    assert "exec nginx" in combined, "nginx must be the service that stays in the foreground"
    assert "AionUi (HA Supervisor Ingress)" not in combined, \
        "placeholder server must not return"
    assert "node -e" not in combined, "no inline stub server allowed"


def test_ingress_layer():
    template = read(NGINX_TEMPLATE)
    assert "listen __PORT__" in template, "nginx must listen on the templated ingress port"
    assert "proxy_pass http://127.0.0.1:25808" in template, "API must be proxied to aioncore"
    assert "sub_filter" in template and "__aionui_ingress.js" in template, \
        "ingress shim must be injected into the SPA shell"
    assert "proxy_hide_header X-Frame-Options" in template, \
        "X-Frame-Options must be hidden so the HA iframe can render the UI"
    assert "/opt/aionui/static" in template, "SPA must be served from the packaged bundle"

    shim = read(SHIM)
    for hook in ("window.fetch", "XMLHttpRequest.prototype.open", "window.WebSocket",
                 "window.EventSource", "pushState"):
        assert hook in shim, f"ingress shim must patch {hook}"
    assert "hassio_ingress" in shim, "shim must detect the ingress base"


def test_login_is_configurable():
    """Login must come from the add-on options, not only from a generated password."""
    config_text = read(CONFIG_YAML)
    assert "auth_username:" in config_text, "auth_username option missing"
    assert "auth_password:" in config_text, "auth_password option missing"
    assert "auth_password: password?" in config_text, "auth_password must be a masked password option"

    configure = read(CONFIGURE)
    assert "/api/webui/change-password" in configure, "configure step must apply the configured password"
    assert "/api/webui/change-username" in configure, "configure step must apply the configured username"
    assert "auth_password" in configure and "auth_username" in configure
    assert "needs_setup" in configure, "generated-password fallback must stay for empty options"

    assert "configure.sh" in read(WEB_RUN), "the web service must run the option-apply step"


def test_acp_agents_are_wired_from_options():
    """Agent endpoints in the options drive the /api/agents/<id>/overrides call."""
    config_text = read(CONFIG_YAML)
    assert "opencode_acp_url:" in config_text
    assert "hermes_acp_url:" in config_text
    for key in ("openrouter_api_key:", "openai_api_key:", "anthropic_api_key:"):
        assert key in config_text, f"missing provider key option {key}"
    assert "password?" in config_text, "API key options must be masked"

    configure = read(CONFIGURE)
    assert "/api/agents/management" in configure, "agent ids must be looked up by backend"
    assert "/overrides" in configure, "agent command override must be stored through the API"
    assert "health-check" in configure, "a health check must run after configuring an agent"
    assert "aionui-acp-bridge connect" in configure, "the wrapper must use the packaged bridge"
    assert "env_override" in configure, "API keys must be passed as env overrides"
    assert "command -v" in configure, "local CLI detection should make agents easy to configure"


def test_omniroute_provider_is_wired():
    """OmniRoute options must generate an OpenCode provider config without storing the key."""
    config_text = read(CONFIG_YAML)
    for key in ("omniroute_api_key:", "omniroute_base_url:", "omniroute_model:"):
        assert key in config_text, f"missing OmniRoute option {key}"
    assert "omniroute_api_key: password?" in config_text, "omniroute_api_key must be masked"

    configure = read(CONFIGURE)
    assert "write_opencode_provider_config" in configure, \
        "configure step must generate the OpenCode provider config"
    assert ".config/opencode" in configure and "opencode.json" in configure, \
        "the provider config must be written to the OpenCode config dir"
    assert "/data/aionui/.config/opencode" in configure, \
        "the config must live under aioncore's HOME (/data/aionui), not /root"
    assert "{env:OMNIROUTE_API_KEY}" in configure, \
        "the key must be referenced via env, never written to the file"
    assert "OMNIROUTE_API_KEY" in configure, "the key must be passed as an env override"
    assert "write_opencode_provider_config\n" in configure or \
        "write_opencode_provider_config" in configure.split("apply_login")[-1], \
        "the provider config step must run at start"

    bridge = read(BRIDGE)
    for mode in ('"connect"', '"listen"'):
        assert mode in bridge, f"acp bridge must support {mode} mode"
    assert "tcp://" in bridge and "unix://" in bridge, "both endpoint schemes must be supported"
    assert "subprocess.Popen" in bridge, "listen mode must spawn the agent CLI per connection"

    dockerfile = read(DOCKERFILE)
    assert "python3-minimal" in dockerfile, "the bridge needs python3 in the image"
    assert "acp-bridge.py /usr/local/bin/aionui-acp-bridge" in dockerfile
    assert "opencode" in dockerfile.lower(), "opencode CLI should be installed for local ACP"


if __name__ == "__main__":
    test_metadata()
    test_dockerfile_packages_upstream_bundle()
    test_services_run_aioncore_not_a_stub()
    test_ingress_layer()
    test_login_is_configurable()
    test_acp_agents_are_wired_from_options()
    test_omniroute_provider_is_wired()
    print("AionUi add-on packaging, runtime and ingress checks passed.")
