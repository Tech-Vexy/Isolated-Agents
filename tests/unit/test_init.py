from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

from isolated_agents_sdk import schedule_agent_at
from isolated_agents_sdk.models import Policy


def dummy_agent():
    pass


@patch("isolated_agents_sdk._agent_scheduler.schedule_at")
def test_schedule_agent_at(mock_schedule_at):
    mock_schedule_at.return_value = "task_123"

    run_at = datetime(2023, 1, 1, 12, 0, 0, tzinfo=timezone.utc)
    working_dir = Path("/tmp/workspace")
    policy = Policy(memory_mb=512)
    args = ("arg1", "arg2")
    kwargs = {"kwarg1": "value1"}

    result = schedule_agent_at(
        run_at=run_at,
        agent=dummy_agent,
        working_dir=working_dir,
        policy=policy,
        args=args,
        kwargs=kwargs
    )

    assert result == "task_123"
    mock_schedule_at.assert_called_once_with(
        run_at=run_at,
        agent=dummy_agent,
        working_dir=str(working_dir),
        policy=policy,
        args=args,
        kwargs=kwargs
    )
