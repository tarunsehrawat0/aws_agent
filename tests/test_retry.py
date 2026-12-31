import asyncio

import pytest

from app.reliability import retry


def test_retry_async_succeeds_after_transient_failures(monkeypatch):
    attempts = 0
    delays = []

    async def sleep(delay):
        delays.append(delay)

    monkeypatch.setattr(retry.asyncio, "sleep", sleep)

    @retry.retry_async(max_attempts=3, delay=0.5)
    async def flaky_operation():
        nonlocal attempts
        attempts += 1
        if attempts < 3:
            raise ConnectionError("temporary failure")
        return "ok"

    assert asyncio.run(flaky_operation()) == "ok"
    assert attempts == 3
    assert delays == [0.5, 1.0]


def test_retry_async_raises_after_max_attempts(monkeypatch):
    attempts = 0

    async def sleep(_delay):
        return None

    monkeypatch.setattr(retry.asyncio, "sleep", sleep)

    @retry.retry_async(max_attempts=2, delay=0)
    async def failing_operation():
        nonlocal attempts
        attempts += 1
        raise ValueError("invalid")

    with pytest.raises(
        RuntimeError,
        match="Operation failed after 2 attempts."
    ) as exc_info:
        asyncio.run(failing_operation())

    assert attempts == 2
    assert isinstance(exc_info.value.__cause__, ValueError)
