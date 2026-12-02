#!/usr/bin/env python3
"""Test and guard the Supervisor/app-management authorization fix for CLI installation (403 unauthorized).
Ensures that README.md and agent_trail/DOCS.md properly document the HA WebSocket API method
(supervisor/api) to install add-ons without 403 Forbidden when SUPERVISOR_TOKEN has restricted default role.
"""
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
README = REPO / "README.md"
DOCS = REPO / "agent_trail" / "DOCS.md"
RUNBOOK = REPO / "RUNBOOK.md"

def test_documentation_covers_supervisor_auth():
    readme_text = README.read_text(encoding="utf-8")
    docs_text = DOCS.read_text(encoding="utf-8")
    runbook_text = RUNBOOK.read_text(encoding="utf-8")

    assert "403" in readme_text or "403" in docs_text or "403" in runbook_text
    assert "supervisor/api" in readme_text or "supervisor/api" in docs_text or "supervisor/api" in runbook_text
    assert "2ae8a5e0_agent_trail" in readme_text or "2ae8a5e0_agent_trail" in docs_text or "2ae8a5e0_agent_trail" in runbook_text
    assert "Rollback" in runbook_text
    assert "Troubleshooting" in runbook_text
    print("Supervisor auth and runbook documentation verified successfully.")

if __name__ == "__main__":
    test_documentation_covers_supervisor_auth()
    print("ALL SUPERVISOR AUTH TESTS PASSED.")
