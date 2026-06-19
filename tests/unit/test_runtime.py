import pytest
from pathlib import Path
from unittest.mock import patch

from isolated_agents_sdk.runtime import _safe_session_path


def test_safe_session_path_success(tmp_path):
    """Test that a valid session ID resolves correctly."""
    session_id = "12345678-1234-1234-1234-123456789abc"
    suffix = ".sock"
    result = _safe_session_path(tmp_path, session_id, suffix)

    expected = (tmp_path.resolve() / f"{session_id}{suffix}").resolve()
    assert result == expected


def test_safe_session_path_invalid_format(tmp_path):
    """Test that an invalid session ID format raises a ValueError."""
    # Contains invalid characters (e.g., '../')
    invalid_session_id = "../12345678-1234-1234-1234-123456789abc"

    with pytest.raises(ValueError, match="Invalid session_id format"):
        _safe_session_path(tmp_path, invalid_session_id, ".sock")


def test_safe_session_path_traversal(tmp_path):
    """Test that path traversal raises a ValueError."""
    session_id = "12345678-1234-1234-1234-123456789abc"

    # Mock Path.relative_to to simulate a path traversal attempt
    # that bypassed the regex check (for whatever theoretical reason)
    with patch("pathlib.Path.relative_to", side_effect=ValueError("mocked traversal")):
        with pytest.raises(ValueError, match=f"Path traversal detected for session_id: '{session_id}'"):
            _safe_session_path(tmp_path, session_id, ".sock")
