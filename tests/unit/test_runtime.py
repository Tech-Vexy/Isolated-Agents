import pytest
from pathlib import Path
from isolated_agents_sdk.runtime import _safe_session_path

def test_safe_session_path_valid(tmp_path: Path):
    """Test that a valid session ID resolves correctly."""
    session_id = "12345678-1234-1234-1234-123456789012"
    result = _safe_session_path(tmp_path, session_id, ".sock")
    expected = (tmp_path.resolve() / f"{session_id}.sock").resolve()
    assert result == expected

def test_safe_session_path_invalid_format(tmp_path: Path):
    """Test that invalid session ID formats raise ValueError."""
    invalid_ids = [
        "",
        "invalid-id",
        "12345678-1234-1234-1234-12345678901",  # Too short
        "12345678-1234-1234-1234-1234567890123",  # Too long
        "12345678-1234-1234-1234-12345678901G",  # Invalid char
        "../12345678-1234-1234-1234-123456789012", # Path traversal prefix
        "12345678-1234-1234-1234-123456789012/..", # Path traversal suffix
    ]
    for session_id in invalid_ids:
        with pytest.raises(ValueError, match=f"Invalid session_id format: '{session_id}'"):
            _safe_session_path(tmp_path, session_id, ".sock")

def test_safe_session_path_traversal(tmp_path: Path):
    """Test that path traversal raises ValueError if it somehow bypasses regex."""
    # Since the regex restricts to valid UUIDs, it's actually impossible to pass a string
    # like "../something" or "something/.." to the Path resolution logic because the regex
    # will fail first. However, we can mock the regex to test the traversal logic.
    session_id = "../12345678-1234-1234-1234-123456789012"
    import isolated_agents_sdk.runtime as runtime_mod
    original_re = runtime_mod._SESSION_ID_RE

    class MockRe:
        def match(self, s):
            return True

    runtime_mod._SESSION_ID_RE = MockRe()
    try:
        with pytest.raises(ValueError, match="Path traversal detected"):
            _safe_session_path(tmp_path, session_id, ".sock")
    finally:
        runtime_mod._SESSION_ID_RE = original_re
