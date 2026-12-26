import pytest

from fake import FakeClock
from wait import RateLimiter


def test_five_instant_replies_start_2_1_seconds_apart():
    clock = FakeClock()
    limiter = RateLimiter(clock.read, clock.wait)
    starts = []

    for _ in range(5):
        limiter.take_turn()
        starts.append(clock.now)

    assert starts == pytest.approx([2.1, 4.2, 6.3, 8.4, 10.5])


@pytest.mark.parametrize(
    "response_time, expected_start",
    [
        (0.0, 4.2),
        (0.8, 4.2),
        (2.1, 4.2),
        (5.0, 7.1),
    ],
)
def test_only_waits_for_remaining_gap(response_time, expected_start):
    clock = FakeClock()
    limiter = RateLimiter(clock.read, clock.wait)

    limiter.take_turn()
    clock.wait(response_time)
    limiter.take_turn()

    assert clock.now == pytest.approx(expected_start)


def test_gap_resets_after_slow_response():
    clock = FakeClock()
    limiter = RateLimiter(clock.read, clock.wait)

    limiter.take_turn()
    clock.wait(5)
    limiter.take_turn()
    limiter.take_turn()

    assert clock.now == pytest.approx(9.2)


def test_restart_preserves_minimum_gap():
    clock = FakeClock()

    RateLimiter(clock.read, clock.wait).take_turn()
    RateLimiter(clock.read, clock.wait).take_turn()

    assert clock.now == pytest.approx(4.2)