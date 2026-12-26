"""Pretend versions of the clock and OpenF1, so tests are instant and offline."""

from datetime import datetime, timedelta, timezone


class FakeClock:
    """Time only moves when a test, or a wait, moves it."""

    def __init__(self):
        self.now = 0.0

    def read(self):
        return self.now

    def wait(self, seconds):
        self.now += seconds

    def utc(self):
        return datetime(2024, 1, 1, tzinfo=timezone.utc) + timedelta(seconds=self.now)
