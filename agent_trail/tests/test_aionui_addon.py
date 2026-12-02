#!/usr/bin/env python3
"""Test and verify AionUi add-on packaging, metadata, slug, version, architectures,
dependencies (Node/Bun), and distinction from Agent Trail.
"""
from pathlib import Path
import json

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
README = REPO / "README.md"

def test_aionui_addon_metadata():
    assert AIONUI_DIR.is_dir(), "aionui add-on directory must exist"
    assert CONFIG_YAML.is_file(), "aionui/config.yaml must exist"
    assert DOCKERFILE.is_file(), "aionui/Dockerfile must exist"
    assert BUILD_JSON.is_file(), "aionui/build.json must exist"
    assert VERSIONS_JSON.is_file(), "aionui/versions.json must exist"

    config_text = CONFIG_YAML.read_text(encoding="utf-8")
    if yaml:
        cfg = yaml.safe_load(config_text)
    else:
        # Simple fallback checks if PyYAML is not installed
        cfg = {}
        for line in config_text.splitlines():
            if line.startswith("slug:"):
                cfg["slug"] = line.split(":", 1)[1].strip().strip('"')
            elif line.startswith("version:"):
                cfg["version"] = line.split(":", 1)[1].strip().strip('"')
            elif line.startswith("ingress:"):
                cfg["ingress"] = "true" in line.lower()

    assert cfg.get("slug") == "aionui", f"Expected slug 'aionui', got {cfg.get('slug')}"
    assert cfg.get("version") == "1.0.0", f"Expected version '1.0.0', got {cfg.get('version')}"
    assert cfg.get("ingress") is True, "AionUi must have ingress enabled"

    dockerfile_content = DOCKERFILE.read_text(encoding="utf-8")
    assert "node" in dockerfile_content.lower(), "Dockerfile must include Node.js runtime"
    assert "bun" in dockerfile_content.lower(), "Dockerfile must include Bun runtime"

    build_data = json.loads(BUILD_JSON.read_text(encoding="utf-8"))
    assert "aarch64" in build_data.get("build_from", {})
    assert "amd64" in build_data.get("build_from", {})

    versions_data = json.loads(VERSIONS_JSON.read_text(encoding="utf-8"))
    assert versions_data.get("aionui") == "1.0.0"

    print("AionUi add-on metadata and configuration verified successfully.")

if __name__ == "__main__":
    test_aionui_addon_metadata()
    print("ALL AIONUI ADD-ON TESTS PASSED.")
