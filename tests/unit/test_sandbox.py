import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from isolated_agents_sdk.sandbox import Sandbox, Drive
from isolated_agents_sdk.models import Policy
from isolated_agents_sdk.adapters.container.types import ContainerHandle

@pytest.fixture
def mock_podman():
    with patch("isolated_agents_sdk.sandbox.PodmanAdapter") as MockAdapter:
        adapter_instance = MockAdapter.return_value
        adapter_instance.initialize = AsyncMock()
        adapter_instance.provision_container = AsyncMock(return_value=ContainerHandle(container_id="test_id", image="test_image"))
        adapter_instance.exec_in_container = AsyncMock(return_value=MagicMock(exit_code=0, stdout="out", stderr="err"))
        adapter_instance.copy_to_container = AsyncMock()
        adapter_instance.copy_from_container = AsyncMock()
        adapter_instance.commit = AsyncMock()
        adapter_instance.destroy_container = AsyncMock()
        yield adapter_instance

@pytest.mark.asyncio
async def test_sandbox_lifecycle(mock_podman):
    sandbox = Sandbox()

    # Start
    cid = await sandbox.start()
    assert cid == "test_id"
    mock_podman.initialize.assert_awaited_once()
    mock_podman.provision_container.assert_awaited_once()

    # Exec
    code, stdout, stderr = await sandbox.exec(["echo", "hello"])
    assert code == 0
    assert stdout == "out"
    mock_podman.exec_in_container.assert_awaited_once()

    # Copy
    await sandbox.copy("host_path", "container_path", to_container=True)
    mock_podman.copy_to_container.assert_awaited_once()

    # Commit
    await sandbox.commit("new_image")
    mock_podman.commit.assert_awaited_once_with("test_id", "new_image")

    # Stop
    await sandbox.stop()
    mock_podman.destroy_container.assert_awaited_once()

@pytest.mark.asyncio
async def test_sandbox_drives(mock_podman):
    drives = [Drive(name="test_drive", mount_path="/mnt/drive")]
    sandbox = Sandbox(drives=drives)

    await sandbox.start()

    # Extract the mounts passed to provision_container
    call_args = mock_podman.provision_container.call_args[1]
    mounts = call_args["mounts"]
    assert len(mounts) == 1
    assert mounts[0].source == "test_drive"
    assert mounts[0].target == "/mnt/drive"
