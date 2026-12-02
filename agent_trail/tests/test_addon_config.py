#!/usr/bin/env python3
"""Tests for Agent Trail / AionUi add-on configuration and documentation compliance."""

import os
import yaml
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "config.yaml"
DOCS_PATH = ROOT / "DOCS.md"


def test_config_yaml_structure():
    assert CONFIG_PATH.is_file(), "config.yaml must exist"
    with open(CONFIG_PATH, "r") as f:
        config = yaml.safe_load(f)

    assert config.get("ingress") is True, "Ingress must be enabled (ingress: true)"
    assert config.get("ports", {}).get("3030/tcp") == 3030, "Port 3030/tcp must be mapped"
    
    schema = config.get("schema", {})
    options = config.get("options", {})

    expected_keys = [
        "port",
        "log_level",
        "auth_mode",
        "claude_projects_dir",
        "opencode_db_path",
        "codex_sessions_dir",
        "openclaw_dir",
        "hermes_endpoint",
    ]

    for key in expected_keys:
        assert key in schema, f"Schema must define {key}"
        assert key in options, f"Options must provide default for {key}"


def test_docs_content():
    assert DOCS_PATH.is_file(), "DOCS.md must exist"
    content = DOCS_PATH.read_text()

    assert "Ingress" in content, "DOCS must document Ingress"
    assert "auth_mode" in content or "Auth" in content, "DOCS must document authentication"
    assert "secret" in content.lower(), "DOCS must document secret references"
    assert "Hermes" in content, "DOCS must document Hermes connection"
    assert "OpenCode" in content, "DOCS must document OpenCode connection"
    assert "OpenClaw" in content, "DOCS must document OpenClaw connection"


if __name__ == "__main__":
    test_config_yaml_structure()
    test_docs_content()
    print("ALL ADDON CONFIG TESTS PASSED.")
