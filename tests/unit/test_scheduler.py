import asyncio
import pytest

from isolated_agents_sdk.scheduler import AgentScheduler

async def dummy_run_agent(*args, **kwargs):
    await asyncio.sleep(999)

@pytest.mark.asyncio
class TestAgentScheduler:
    async def test_scheduler_stop_suppresses_cancelled_error(self):
        """Test that calling stop() correctly suppresses asyncio.CancelledError."""
        scheduler = AgentScheduler(run_agent_coro=dummy_run_agent)
        await scheduler.start()

        # Give the event loop a chance to start the task
        await asyncio.sleep(0)

        # Assert that the task is created and running
        assert scheduler._loop_task is not None
        assert not scheduler._loop_task.done()

        # Stop the scheduler - if CancelledError is not handled, this will blow up
        await scheduler.stop()

        # Verify internal state was updated and task finished
        assert scheduler._running is False
        assert scheduler._loop_task.cancelled() or scheduler._loop_task.done()
