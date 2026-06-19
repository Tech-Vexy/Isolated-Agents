import pytest
from pathlib import Path
from unittest.mock import patch

from isolated_agents_sdk.runtime import _safe_session_path

class TestSafeSessionPath:
    def test_happy_path(self, tmp_path):
        """Test that a valid session ID returns a properly resolved path under base."""
        base = tmp_path / "base_dir"
        base.mkdir()
        session_id = "123e4567-e89b-12d3-a456-426614174000"
        suffix = ".sock"

        result = _safe_session_path(base, session_id, suffix)

        expected = base.resolve() / f"{session_id}{suffix}"
        assert result == expected

    def test_invalid_session_id_format(self, tmp_path):
        """Test that an invalid session ID format raises ValueError."""
        base = tmp_path / "base_dir"
        base.mkdir()
        session_id = "invalid-session-id"
        suffix = ".sock"

        with pytest.raises(ValueError, match="Invalid session_id format"):
            _safe_session_path(base, session_id, suffix)

    def test_path_traversal_detection(self, tmp_path):
        """Test that path traversal detection is triggered when relative_to fails."""
        base = tmp_path / "base_dir"
        base.mkdir()
        session_id = "123e4567-e89b-12d3-a456-426614174000"
        suffix = ".sock"

        # We mock Path.relative_to to raise ValueError, simulating a resolved path
        # that is not relative to the base path (path traversal).
        with patch("pathlib.Path.relative_to") as mock_relative_to:
            mock_relative_to.side_effect = ValueError("Simulated traversal")

            with pytest.raises(ValueError, match=f"Path traversal detected for session_id: '{session_id}'"):
                _safe_session_path(base, session_id, suffix)
