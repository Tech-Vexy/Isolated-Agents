import pytest
from unittest.mock import patch, MagicMock

from isolated_agents_sdk import sub_agent_client


@patch("isolated_agents_sdk.sub_agent_client._get_client")
def test_db_query(mock_get_client):
    """Test that db_query correctly forwards arguments to the client."""
    mock_client = MagicMock()
    mock_get_client.return_value = mock_client

    expected_result = [{"id": 1, "name": "test"}]
    mock_client.db_query.return_value = expected_result

    result = sub_agent_client.db_query(
        db_id="test_db", query="SELECT * FROM test WHERE id = :id", id=1
    )

    mock_get_client.assert_called_once()
    mock_client.db_query.assert_called_once_with(
        "test_db", "SELECT * FROM test WHERE id = :id", id=1
    )
    assert result == expected_result


@patch("isolated_agents_sdk.sub_agent_client._get_client")
def test_db_execute(mock_get_client):
    """Test that db_execute correctly forwards arguments to the client."""
    mock_client = MagicMock()
    mock_get_client.return_value = mock_client

    expected_result = 1
    mock_client.db_execute.return_value = expected_result

    result = sub_agent_client.db_execute(
        db_id="test_db", query="INSERT INTO test (name) VALUES (:name)", name="test"
    )

    mock_get_client.assert_called_once()
    mock_client.db_execute.assert_called_once_with(
        "test_db", "INSERT INTO test (name) VALUES (:name)", name="test"
    )
    assert result == expected_result


@patch("isolated_agents_sdk.sub_agent_client._get_client")
def test_db_get(mock_get_client):
    """Test that db_get correctly forwards arguments to the client."""
    mock_client = MagicMock()
    mock_get_client.return_value = mock_client

    expected_result = {"id": "123", "value": "test"}
    mock_client.db_get.return_value = expected_result

    result = sub_agent_client.db_get(db_id="test_nosql", key="123", collection="test_collection")

    mock_get_client.assert_called_once()
    mock_client.db_get.assert_called_once_with("test_nosql", "123", "test_collection")
    assert result == expected_result


@patch("isolated_agents_sdk.sub_agent_client._get_client")
def test_db_set(mock_get_client):
    """Test that db_set correctly forwards arguments to the client."""
    mock_client = MagicMock()
    mock_get_client.return_value = mock_client

    result = sub_agent_client.db_set(
        db_id="test_nosql",
        key="123",
        value={"id": "123", "value": "test"},
        collection="test_collection",
    )

    mock_get_client.assert_called_once()
    mock_client.db_set.assert_called_once_with(
        "test_nosql", "123", {"id": "123", "value": "test"}, "test_collection"
    )
    assert result is None


@patch("isolated_agents_sdk.sub_agent_client._get_client")
def test_db_vector_search(mock_get_client):
    """Test that db_vector_search correctly forwards arguments to the client."""
    mock_client = MagicMock()
    mock_get_client.return_value = mock_client

    expected_result = [{"id": "1", "score": 0.99}]
    mock_client.db_vector_search.return_value = expected_result

    result = sub_agent_client.db_vector_search(
        db_id="test_vector", query_vector=[0.1, 0.2, 0.3], limit=10, collection="test_collection"
    )

    mock_get_client.assert_called_once()
    mock_client.db_vector_search.assert_called_once_with(
        "test_vector", [0.1, 0.2, 0.3], 10, "test_collection"
    )
    assert result == expected_result
