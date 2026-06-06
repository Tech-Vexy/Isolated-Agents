from typing import Optional, List, Any
import uuid
import asyncio

from pydantic import BaseModel

from isolated_agents_sdk.models import Policy
from isolated_agents_sdk.adapters.container.types import Mount
from isolated_agents_sdk.adapters.container.podman import PodmanAdapter  # Assuming we use Podman as default


class Drive(BaseModel):
    """Represents a persistent storage drive for a Sandbox."""
    name: str
    mount_path: str


class Sandbox:
    """A minimalistic interface for managing sandboxed agent containers directly."""

    def __init__(self, policy: Optional[Policy] = None, drives: Optional[List[Drive]] = None, adapter: Optional[Any] = None):
        """Initialize the Sandbox with an optional Policy and Drives.

        Args:
            policy: The secure-by-default execution policy.
            drives: A list of Drives (persistent storage) to mount in the Sandbox.
        """
        self.policy = policy or Policy()
        self.drives = drives or []
        self._adapter = adapter or PodmanAdapter(base_image=self.policy.base_image)
        self._container_id: Optional[str] = None

    async def start(self) -> str:
        """Start the Sandbox container."""
        if self._container_id:
            raise RuntimeError("Sandbox is already running.")

        await self._adapter.initialize()

        mounts = []
        for drive in self.drives:
            # We map the drive name to a host directory conceptually (e.g. named volume)
            # Podman supports naming a volume in the source of a mount: -v name:target
            mounts.append(Mount(source=drive.name, target=drive.mount_path, readonly=False))

        # We need a minimal network/resource config translated from the Policy
        from isolated_agents_sdk.adapters.container.types import ResourceLimits, NetworkConfig, SecurityConfig

        resources = ResourceLimits(
            cpu_cores=self.policy.cpu_cores,
            memory_mb=self.policy.memory_mb,
            memory_swap_mb=self.policy.memory_mb
        )

        network = NetworkConfig(
            disabled=self.policy.network.disabled,
            allowed_endpoints=self.policy.network.allowed_endpoints,
            ingress_ports=self.policy.network.ingress_ports
        )

        security = SecurityConfig(
            cap_drop=self.policy.cap_drop,
            cap_add=self.policy.cap_add,
            read_only_rootfs=self.policy.read_only_rootfs,
            no_new_privileges=True,
            seccomp_profile=self.policy.seccomp_profile,
            user=self.policy.container_user,
            tmpfs_size_mb=self.policy.tmpfs_size_mb
        )

        handle = await self._adapter.provision_container(
            image=self.policy.base_image,
            command=["tail", "-f", "/dev/null"],
            mounts=mounts,
            resources=resources,
            network=network,
            security=security,
            working_dir="/workspace"
        )
        self._container_id = handle.container_id
        return self._container_id

    async def exec(self, command: List[str], env: Optional[dict] = None) -> tuple[int, str, str]:
        """Execute a command in the Sandbox."""
        if not self._container_id:
            raise RuntimeError("Sandbox is not running.")

        res = await self._adapter.exec_in_container(
            container_id=self._container_id,
            command=command,
            env=env,
            working_dir="/workspace"
        )
        return res.exit_code, res.stdout, res.stderr

    async def copy(self, src_path: str, dest_path: str, to_container: bool = False) -> None:
        """Copy a file to or from the Sandbox."""
        if not self._container_id:
            raise RuntimeError("Sandbox is not running.")

        if to_container:
            await self._adapter.copy_to_container(self._container_id, src_path, dest_path)
        else:
            await self._adapter.copy_from_container(self._container_id, src_path, dest_path)

    async def commit(self, new_image_name: str) -> None:
        """Commit the current state of the Sandbox to a new image."""
        if not self._container_id:
            raise RuntimeError("Sandbox is not running.")
        await self._adapter.commit(self._container_id, new_image_name)

    async def stop(self, force: bool = True) -> None:
        """Stop and remove the Sandbox container."""
        if not self._container_id:
            return

        await self._adapter.destroy_container(self._container_id, force=force)
        self._container_id = None
