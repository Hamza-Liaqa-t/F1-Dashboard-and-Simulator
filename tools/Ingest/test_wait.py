import pytest

from fake import FakeClock
from wait import Waiter


def test_five_instant_replies_start_2_1_seconds_apart():
    clock = FakeClock()
    waiter = Waiter(clock.read, clock.wait)
    starts = []
    for _ in range(5):
        waiter.take_turn()
        starts.append(clock.now)
    assert starts == pytest.approx([2.1, 4.2, 6.3, 8.4, 10.5])


def test_no_extra_wait_after_a_slow_reply():
    clock = FakeClock()
    waiter = Waiter(clock.read, clock.wait)
    waiter.take_turn()
    clock.wait(5)
    waiter.take_turn()
    assert clock.now == pytest.approx(7.1)
