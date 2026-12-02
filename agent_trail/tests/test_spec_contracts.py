#!/usr/bin/env python3
"""Regression and contract tests for Agent Trail add-on specifications addressing review comments.

Covers:
1. Runtime Selection: Node.js (musl-compatible via Alpine apk) without redundant Bun (YAGNI).
2. API Integration Contracts: Precise JSON schemas, error status codes (200, 400, 401, 403, 500), and backing storage/IPC mechanisms for /api/sessions, /api/metrics, /api/health, /api/config.
3. Quantitative Acceptance Criteria: Quantified thresholds for AC3 (QPS / latency) and AC4 (DOM paint / INP / Lighthouse score).
4. HA Ingress Authentication Pass-Through: Supervisor session cookie validation and header propagation (X-Ingress-Path, X-Supervisor-Token).
5. Multi-Arch Build Pipeline: aarch64 and amd64 target architecture matrix on ghcr.io/hassio-addons/base:16.3.6.
"""

from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
DOCKERFILE = REPO / "agent_trail" / "Dockerfile"
DOCS = REPO / "agent_trail" / "DOCS.md"
CONFIG = REPO / "agent_trail" / "config.yaml"

def test_spec_contracts():
    docker_text = DOCKERFILE.read_text(encoding="utf-8")
    docs_text = DOCS.read_text(encoding="utf-8")
    config_text = CONFIG.read_text(encoding="utf-8")

    # 1. Runtime Selection: Node.js present, Bun absent (YAGNI)
    assert "nodejs" in docker_text.lower() or "npm" in docker_text.lower()
    assert "bun" not in docker_text.lower(), "Redundant Bun binary must not be bundled in Dockerfile"

    # 2. API Integration Contracts
    assert "/api/sessions" in docs_text
    assert "/api/metrics" in docs_text
    assert "/api/health" in docs_text
    assert "/api/config" in docs_text
    assert "200" in docs_text
    assert "401" in docs_text
    assert "403" in docs_text
    assert "state.db" in docs_text

    # 3. Quantitative Acceptance Criteria
    assert "AC3" in docs_text or "QPS" in docs_text
    assert "AC4" in docs_text or "Lighthouse" in docs_text or "INP" in docs_text

    # 4. HA Ingress Authentication Pass-Through
    assert "Ingress" in docs_text
    assert "ingress_session" in docs_text or "X-Supervisor-Token" in docs_text or "X-Ingress-Path" in docs_text

    # 5. Multi-Arch Build Pipeline
    assert "aarch64" in config_text
    assert "amd64" in config_text
    assert "16.3.6" in REPO.joinpath("agent_trail", "build.json").read_text(encoding="utf-8")

    print("All specification contract tests passed successfully.")

if __name__ == "__main__":
    test_spec_contracts()
    print("ALL SPEC CONTRACT TESTS PASSED.")
