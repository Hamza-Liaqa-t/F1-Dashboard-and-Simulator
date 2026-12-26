"""Keeps a gap between requests, so the tool stays inside OpenF1's limits.

OpenF1 allows 3 requests a second and 30 a minute. One every 2.1 seconds meets both.
"""

import time

GAP_SECONDS = 2.1


class Waiter:
    """Every request takes its turn here: first tries and retries.

    The clock and the wait are passed in, so a test can use fake ones.
    """

    def __init__(self, clock=time.monotonic, wait=time.sleep):
        self.clock = clock
        self.wait = wait
        # Counts starting the tool as a request, in case it was only just stopped.
        self.last_start = clock()

    def take_turn(self):
        """Waits until 2.1 seconds after the last start, then marks a new start."""
        time_left = self.last_start + GAP_SECONDS - self.clock()
        if time_left > 0:
            self.wait(time_left)
        self.last_start = self.clock()
