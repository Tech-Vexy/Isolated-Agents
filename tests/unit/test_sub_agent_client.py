from unittest.mock import patch

from isolated_agents_sdk.sub_agent_client import load_checkpoint, save_checkpoint


@patch("isolated_agents_sdk.sub_agent_client._get_client")
def test_load_checkpoint_error_handling(mock_get_client):
    """Test that load_checkpoint handles exceptions gracefully."""
    mock_get_client.side_effect = Exception("Failed to load")

    result = load_checkpoint()

    assert result is None
    mock_get_client.assert_called_once()

@patch("isolated_agents_sdk.sub_agent_client._get_client")
def test_save_checkpoint_error_handling(mock_get_client):
    """Test that save_checkpoint handles exceptions gracefully."""
    mock_get_client.side_effect = Exception("Failed to save")

    result = save_checkpoint({"data": "test"})

    assert result is False
    mock_get_client.assert_called_once()
