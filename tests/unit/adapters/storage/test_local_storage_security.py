import pytest
from pathlib import Path
from isolated_agents_sdk.adapters.storage.local import LocalStorageAdapter
from isolated_agents_sdk.adapters.exceptions import AdapterOperationError

@pytest.fixture
def temp_storage_path(tmp_path: Path):
    path = tmp_path / "storage"
    path.mkdir()
    return path

@pytest.fixture
async def local_adapter(temp_storage_path: Path):
    adapter = LocalStorageAdapter(base_path=temp_storage_path)
    await adapter.initialize()
    yield adapter
    await adapter.cleanup()

@pytest.mark.asyncio
async def test_path_traversal_store_artifact(local_adapter: LocalStorageAdapter):
    with pytest.raises(AdapterOperationError, match="Path traversal detected"):
        await local_adapter.store_artifact(
            session_id="session-1",
            artifact_name="../evil.txt",
            data=b"evil data"
        )

@pytest.mark.asyncio
async def test_path_traversal_retrieve_artifact(local_adapter: LocalStorageAdapter):
    with pytest.raises(AdapterOperationError, match="Path traversal detected"):
        await local_adapter.retrieve_artifact(
            session_id="session-1",
            artifact_name="../evil.txt"
        )

@pytest.mark.asyncio
async def test_path_traversal_delete_artifact(local_adapter: LocalStorageAdapter):
    with pytest.raises(AdapterOperationError, match="Path traversal detected"):
        await local_adapter.delete_artifact(
            session_id="session-1",
            artifact_name="../evil.txt"
        )

@pytest.mark.asyncio
async def test_path_traversal_get_artifact_metadata(local_adapter: LocalStorageAdapter):
    with pytest.raises(AdapterOperationError, match="Path traversal detected"):
        await local_adapter.get_artifact_metadata(
            session_id="session-1",
            artifact_name="../evil.txt"
        )

@pytest.mark.asyncio
async def test_path_traversal_artifact_exists(local_adapter: LocalStorageAdapter):
    with pytest.raises(AdapterOperationError, match="Path traversal detected"):
        await local_adapter.artifact_exists(
            session_id="session-1",
            artifact_name="../evil.txt"
        )

@pytest.mark.asyncio
async def test_valid_artifact(local_adapter: LocalStorageAdapter, temp_storage_path: Path):
    await local_adapter.store_artifact(
        session_id="session-1",
        artifact_name="good.txt",
        data=b"good data"
    )

    assert await local_adapter.artifact_exists(session_id="session-1", artifact_name="good.txt")
    data = await local_adapter.retrieve_artifact(session_id="session-1", artifact_name="good.txt")
    assert data == b"good data"

    meta = await local_adapter.get_artifact_metadata(session_id="session-1", artifact_name="good.txt")
    assert meta.artifact_name == "good.txt"

    await local_adapter.delete_artifact(session_id="session-1", artifact_name="good.txt")
    assert not await local_adapter.artifact_exists(session_id="session-1", artifact_name="good.txt")
