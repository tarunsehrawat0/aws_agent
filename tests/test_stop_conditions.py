from time import monotonic

from app.reliability.stop_conditions import should_stop


def test_stop_when_task_completed():
    result = should_stop(1, 0, monotonic(), True)
    assert result["stop"] is True


def test_stop_when_max_tools_reached():
    result = should_stop(10, 0, monotonic())
    assert result["stop"] is True


def test_stop_when_max_failures_reached():
    result = should_stop(2, 3, monotonic())
    assert result["stop"] is True


def test_continue_execution():
    result = should_stop(2, 0, monotonic())
    assert result["stop"] is False
