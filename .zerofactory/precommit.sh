#!/usr/bin/env bash
set -e
echo "Running Zero Factory precommit checks for deepdelver-ha-agents-dashboard..."
python3 agent_trail/tests/test_supervisor_auth.py
python3 agent_trail/tests/test_spec_contracts.py
python3 agent_trail/tests/test_addon_config.py
python3 agent_trail/tests/test_aionui_addon.py
echo "Precommit checks passed successfully!"
