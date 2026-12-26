"""Limits requests to stay within OpenF1's free-tier limits."""

import time


# 30 requests per minute, with 0.1-second safety margin.
GAP_SECONDS = 2.1


class RateLimiter:
    """Enforces minimum gap between requests, includes retrying."""

    def __init__(self, clock=time.monotonic, wait=time.sleep):
        self.clock = clock
        self.wait = wait

        # Allows for request made immediately before restarting.
        self.nextstart = clock() + GAP_SECONDS

    def take_turn(self):
        """Wait until next gap passes."""
        remaining = self.nextstart - self.clock()

        if remaining > 0:
            self.wait(remaining)

        self.nextstart = self.clock() + GAP_SECONDS