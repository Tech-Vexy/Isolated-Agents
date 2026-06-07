import os
import cloudpickle
import pytest
from unittest.mock import patch, MagicMock
from isolated_agents_sdk.sub_agent_client import SubAgentClient

def test_checkpoint_signing_and_verification():
    os.environ["ISOLATED_AGENTS_SESSION_ID"] = "test-session-id"
    os.environ["ISOLATED_AGENTS_CHECKPOINT_SECRET"] = "test-secret"

    client = SubAgentClient("/tmp/test.sock")

    data_to_save = {"sensitive": "information"}
    saved_payload = None

    # Mock send_request to capture the payload
    def mock_send_request(payload):
        nonlocal saved_payload
        saved_payload = payload
        return {"status": "success"}

    with patch.object(client, "_send_request", side_effect=mock_send_request):
        success = client.save_checkpoint(data_to_save)
        assert success is True

    assert saved_payload is not None
    assert saved_payload["command"] == "save_checkpoint"
    assert "data_payload" in saved_payload

    # Now simulate load_checkpoint receiving the identical payload
    def mock_send_load_request(payload):
        return {
            "status": "success",
            "data_payload": saved_payload["data_payload"]
        }

    with patch.object(client, "_send_request", side_effect=mock_send_load_request):
        loaded_data = client.load_checkpoint()
        assert loaded_data == data_to_save

def test_checkpoint_verification_failure_tampered_data():
    os.environ["ISOLATED_AGENTS_SESSION_ID"] = "test-session-id"
    os.environ["ISOLATED_AGENTS_CHECKPOINT_SECRET"] = "test-secret"

    client = SubAgentClient("/tmp/test.sock")

    data_to_save = {"sensitive": "information"}
    saved_payload = None

    def mock_send_request(payload):
        nonlocal saved_payload
        saved_payload = payload
        return {"status": "success"}

    with patch.object(client, "_send_request", side_effect=mock_send_request):
        client.save_checkpoint(data_to_save)

    # Tamper with the payload by changing a byte in the signature
    raw_hex = saved_payload["data_payload"]
    # Change first char of hex (which is part of the 32-byte signature)
    tampered_hex = ('f' if raw_hex[0] != 'f' else '0') + raw_hex[1:]

    def mock_send_load_request(payload):
        return {
            "status": "success",
            "data_payload": tampered_hex
        }

    with patch.object(client, "_send_request", side_effect=mock_send_load_request):
        loaded_data = client.load_checkpoint()
        # Should return None due to verification failure
        assert loaded_data is None

def test_checkpoint_verification_failure_wrong_secret():
    os.environ["ISOLATED_AGENTS_SESSION_ID"] = "test-session-id"
    os.environ["ISOLATED_AGENTS_CHECKPOINT_SECRET"] = "test-secret-1"

    client = SubAgentClient("/tmp/test.sock")
    data_to_save = {"sensitive": "information"}
    saved_payload = None

    def mock_send_request(payload):
        nonlocal saved_payload
        saved_payload = payload
        return {"status": "success"}

    with patch.object(client, "_send_request", side_effect=mock_send_request):
        client.save_checkpoint(data_to_save)

    # Change secret before loading
    os.environ["ISOLATED_AGENTS_CHECKPOINT_SECRET"] = "test-secret-2"

    def mock_send_load_request(payload):
        return {
            "status": "success",
            "data_payload": saved_payload["data_payload"]
        }

    with patch.object(client, "_send_request", side_effect=mock_send_load_request):
        loaded_data = client.load_checkpoint()
        # Should return None due to verification failure
        assert loaded_data is None

def test_checkpoint_verification_failure_short_payload():
    os.environ["ISOLATED_AGENTS_SESSION_ID"] = "test-session-id"

    client = SubAgentClient("/tmp/test.sock")

    # Just standard pickled data without signature (len < 32)
    short_data = cloudpickle.dumps(1)

    def mock_send_load_request(payload):
        return {
            "status": "success",
            "data_payload": short_data.hex()
        }

    with patch.object(client, "_send_request", side_effect=mock_send_load_request):
        loaded_data = client.load_checkpoint()
        assert loaded_data is None
