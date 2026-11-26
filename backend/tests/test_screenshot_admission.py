"""Rate and concurrency admission tests for one-shot screenshot OCR."""

import asyncio
from unittest.mock import Mock

import pytest

from security_analyzer_v1.analysis.screenshot.admission import (
    ScreenshotAdmissionController,
    ScreenshotAdmissionError,
)


def test_rate_bucket_enforces_burst_and_refills_without_clock_regression() -> None:
    controller = ScreenshotAdmissionController()
    controller.check_rate("owner", now=100)
    controller.check_rate("owner", now=100)

    with pytest.raises(ScreenshotAdmissionError) as limited:
        controller.check_rate("owner", now=99)
    assert limited.value.code == "screenshot_rate_limit_reached"
    assert limited.value.retry_after >= 1

    controller.check_rate("owner", now=112)
    with pytest.raises(ScreenshotAdmissionError):
        controller.check_rate("owner", now=112)


def test_capacity_allows_two_active_four_waiting_and_rejects_the_next() -> None:
    async def exercise() -> None:
        controller = ScreenshotAdmissionController()
        release = asyncio.Event()
        entered = [asyncio.Event() for _ in range(6)]

        async def hold(index: int) -> None:
            async with controller.admit_capacity():
                entered[index].set()
                await release.wait()

        tasks = [asyncio.create_task(hold(index)) for index in range(6)]
        await entered[0].wait()
        await entered[1].wait()
        for _ in range(100):
            if controller._waiting == 4:
                break
            await asyncio.sleep(0)
        assert controller._active == 2
        assert controller._waiting == 4

        with pytest.raises(ScreenshotAdmissionError) as full:
            async with controller.admit_capacity():
                pass
        assert full.value.code == "analysis_capacity_reached"
        release.set()
        await asyncio.gather(*tasks)
        assert controller._active == 0
        assert controller._waiting == 0

    asyncio.run(exercise())


def test_wait_timeout_decrements_queue_counter(monkeypatch: pytest.MonkeyPatch) -> None:
    async def fail_wait_for(*_args: object, **_kwargs: object) -> None:
        close = getattr(_args[0], "close", None)
        if close is not None:
            close()
        raise TimeoutError

    async def exercise() -> None:
        controller = ScreenshotAdmissionController()
        controller._active = 2
        monkeypatch.setattr(asyncio, "wait_for", fail_wait_for)
        with pytest.raises(ScreenshotAdmissionError) as timeout:
            async with controller.admit_capacity():
                pass
        assert timeout.value.code == "analysis_capacity_reached"
        assert controller._waiting == 0

    asyncio.run(exercise())


def test_expired_queue_deadline_fails_without_waiting(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    async def exercise() -> None:
        controller = ScreenshotAdmissionController()
        controller._active = 2
        clock = Mock(side_effect=[100.0, 109.0])
        monkeypatch.setattr(
            "security_analyzer_v1.analysis.screenshot.admission.monotonic",
            clock,
        )
        with pytest.raises(ScreenshotAdmissionError) as timeout:
            async with controller.admit_capacity():
                pass
        assert timeout.value.retry_after == 5
        assert controller._waiting == 0

    asyncio.run(exercise())
