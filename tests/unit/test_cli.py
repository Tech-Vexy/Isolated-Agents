import sys
from unittest.mock import patch
from isolated_agents_sdk.cli import main

def test_cli_keyboard_interrupt_handled(capsys):
    """Verify that KeyboardInterrupt exits with code 130 and prints 'Interrupted'."""
    with patch("sys.argv", ["isolated-agents", "init", "dummy"]):
        with patch("isolated_agents_sdk.cli.cmd_init", side_effect=KeyboardInterrupt):
            exit_code = main()

    assert exit_code == 130
    captured = capsys.readouterr()
    assert "Interrupted" in captured.out
