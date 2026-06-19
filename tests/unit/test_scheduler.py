"""Unit tests for AgentScheduler."""

from __future__ import annotations

import asyncio
from datetime import datetime, timedelta, timezone
from unittest.mock import AsyncMock, patch

import pytest

from isolated_agents_sdk.scheduler import AgentScheduler, ScheduledTask


@pytest.fixture
def run_agent_coro_mock():
    """Mock for the run_agent_coro function passed to the scheduler."""
    return AsyncMock()


@pytest.fixture
async def scheduler(run_agent_coro_mock):
    """Fixture providing a scheduler instance."""
    scheduler = AgentScheduler(run_agent_coro=run_agent_coro_mock, max_concurrent_agents=2)
    yield scheduler
    await scheduler.stop()


@pytest.mark.asyncio
async def test_scheduler_one_off_task_success(scheduler, run_agent_coro_mock):
    """Test that a one-off scheduled task executes successfully."""
    run_agent_coro_mock.return_value = "success_result"

    task_id = scheduler.schedule_in(
        delay=0,
        agent=None,
        working_dir="/tmp/test"
    )

    await scheduler.start()

    # Wait briefly for the loop to pick up and execute the task
    await asyncio.sleep(1.1)

    task = scheduler.get_task(task_id)
    assert task is not None
    assert task.status == "completed"
    assert len(task.results) == 1
    assert task.results[0] == "success_result"
    run_agent_coro_mock.assert_called_once()


@pytest.mark.asyncio
async def test_scheduler_one_off_task_failure(scheduler, run_agent_coro_mock, caplog):
    """Test that a one-off scheduled task failure sets status to failed."""
    run_agent_coro_mock.side_effect = Exception("Agent execution crashed")

    task_id = scheduler.schedule_in(
        delay=0,
        agent=None,
        working_dir="/tmp/test"
    )

    await scheduler.start()

    # Wait briefly for the loop to pick up and execute the task
    await asyncio.sleep(1.1)

    task = scheduler.get_task(task_id)
    assert task is not None
    assert task.status == "failed"
    assert len(task.results) == 0
    run_agent_coro_mock.assert_called_once()
    assert f"Error executing scheduled task {task_id}: Agent execution crashed" in caplog.text


@pytest.mark.asyncio
async def test_scheduler_interval_task_failure(scheduler, run_agent_coro_mock, caplog):
    """Test that an interval scheduled task failure does not stop the task."""
    run_agent_coro_mock.side_effect = Exception("Agent execution crashed on interval")

    task_id = scheduler.schedule_interval(
        interval=0.5,
        agent=None,
        working_dir="/tmp/test"
    )

    await scheduler.start()

    # Wait briefly for the loop to execute the task at least twice
    await asyncio.sleep(1.2)

    task = scheduler.get_task(task_id)
    assert task is not None
    # An interval task should be rescheduled to "scheduled" by the loop even if it fails
    assert task.status == "scheduled"
    assert task.next_run is not None
    assert len(task.results) == 0

    # Should have been called multiple times
    assert run_agent_coro_mock.call_count >= 2
    assert f"Error executing scheduled task {task_id}: Agent execution crashed on interval" in caplog.text


@pytest.mark.asyncio
async def test_scheduler_cancel_task(scheduler, run_agent_coro_mock):
    """Test cancelling a task."""
    task_id = scheduler.schedule_in(
        delay=10,
        agent=None,
        working_dir="/tmp/test"
    )

    assert scheduler.cancel(task_id) is True

    task = scheduler.get_task(task_id)
    assert task.status == "cancelled"

    await scheduler.start()
    await asyncio.sleep(0.5)

    # Shouldn't run cancelled tasks
    run_agent_coro_mock.assert_not_called()
