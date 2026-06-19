import pytest
from unittest.mock import patch, MagicMock
from pathlib import Path
import sys

from isolated_agents_sdk.cli import cmd_init

def test_cmd_init_success(tmp_path, monkeypatch):
    """Test that cmd_init creates the correct project structure and config file."""
    # Change the current working directory to the temporary path
    monkeypatch.chdir(tmp_path)

    project_name = "test_project"

    # Mock the args object
    args = MagicMock()
    args.name = project_name

    with patch("isolated_agents_sdk.config.create_default_config") as mock_create_config:
        # Run the command
        result = cmd_init(args)

        # Verify it returns 0 (success)
        assert result == 0

        # Verify the project directory was created
        project_dir = tmp_path / project_name
        assert project_dir.exists()
        assert project_dir.is_dir()

        # Verify subdirectories were created
        assert (project_dir / "workspace").exists()
        assert (project_dir / "output").exists()

        # Verify config creation was called correctly
        # The path in the mock will be relative to the cwd, not the absolute tmp_path
        expected_config_path = Path(project_name) / "isolated-agents.yaml"
        mock_create_config.assert_called_once_with(expected_config_path)

        # Verify the agent file and README were created
        assert (project_dir / "agent.py").exists()
        assert (project_dir / "README.md").exists()

def test_cmd_init_directory_exists(tmp_path, monkeypatch, capsys):
    """Test that cmd_init fails if the project directory already exists."""
    # Change the current working directory to the temporary path
    monkeypatch.chdir(tmp_path)

    project_name = "existing_project"

    # Pre-create the directory
    (tmp_path / project_name).mkdir()

    # Mock the args object
    args = MagicMock()
    args.name = project_name

    # Run the command
    result = cmd_init(args)

    # Verify it returns 1 (error)
    assert result == 1

    # Verify the error message was printed to stderr
    captured = capsys.readouterr()
    assert f"Error: Directory '{project_name}' already exists" in captured.err
