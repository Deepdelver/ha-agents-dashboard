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


if __name__ == "__main__":
    test_metadata()
    test_dockerfile_packages_upstream_bundle()
    test_services_run_aioncore_not_a_stub()
    test_ingress_layer()
    print("AionUi add-on packaging, runtime and ingress checks passed.")
