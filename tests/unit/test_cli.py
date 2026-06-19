"""Unit tests for the CLI module."""

import argparse
from io import StringIO
import sys
from unittest.mock import MagicMock, patch

from isolated_agents_sdk.cli import cmd_run

def test_cmd_run_agent_config_keyerror():
    """Test that cmd_run returns exit code 1 and prints an error when agent is not found."""
    mock_args = argparse.Namespace(config="isolated-agents.yaml", agent="missing_agent")

    # Mock Path.exists to say the config file exists
    with patch('isolated_agents_sdk.cli.Path.exists', return_value=True), \
         patch('isolated_agents_sdk.cli.sys.stderr', new_callable=StringIO) as mock_stderr, \
         patch('isolated_agents_sdk.config.load_config') as mock_load_config:

        # Setup the config to raise KeyError when get_agent is called
        mock_config = MagicMock()
        mock_config.get_agent.side_effect = KeyError("Agent not found")
        mock_load_config.return_value = mock_config

        exit_code = cmd_run(mock_args)

        # Assertions
        assert exit_code == 1

        stderr_output = mock_stderr.getvalue()
        assert "Error:" in stderr_output
        assert "'Agent not found'" in stderr_output
