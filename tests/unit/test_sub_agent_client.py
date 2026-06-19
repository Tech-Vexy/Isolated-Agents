from unittest.mock import patch, MagicMock

import pytest

from isolated_agents_sdk.sub_agent_client import db_execute


def test_db_execute_calls_client():
    with patch("isolated_agents_sdk.sub_agent_client._get_client") as mock_get_client:
        mock_client = MagicMock()
        mock_client.db_execute.return_value = 5
        mock_get_client.return_value = mock_client

        # Call the public function
        result = db_execute("test_db", "INSERT INTO table VALUES (1)", param1="val1", param2="val2")

        # Assert result is what the client returned
        assert result == 5

        # Assert the client method was called with exactly the right arguments
        mock_client.db_execute.assert_called_once_with(
            "test_db", "INSERT INTO table VALUES (1)", param1="val1", param2="val2"
        )


def test_db_execute_no_params():
    with patch("isolated_agents_sdk.sub_agent_client._get_client") as mock_get_client:
        mock_client = MagicMock()
        mock_client.db_execute.return_value = 1
        mock_get_client.return_value = mock_client

        # Call the public function with no extra params
        result = db_execute("test_db", "DELETE FROM table")

        # Assert result is what the client returned
        assert result == 1

        # Assert the client method was called correctly
        mock_client.db_execute.assert_called_once_with("test_db", "DELETE FROM table")
