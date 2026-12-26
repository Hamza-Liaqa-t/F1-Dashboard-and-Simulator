"""asks openf1 for one address, and tries again only when it can help """

from dataclasses import dataclass
# date and time, length of time, timezone for requests
from datetime import datetime, timedelta, timezone
# turns written date into datetime
from email.utils import parsedate_to_datetime

#brings package that sends request to api and returns the reply
import requests

# very lenient/patience so less human supervision required during testing of long downloads (estimated 90 races for now)
MAX_TRIES = 7
TRY_LIMIT_SECONDS = 60
LONGEST_WAIT_SECONDS = 300
FIRST_WAIT_SECONDS = 3

class DownloadStopped(Exception):
    """The download cannot carry on."""


class AskedToWait(DownloadStopped):
    """OpenF1 asked for a longer wait than the tool allows"""

    def __init__(self, url, until):
        super().__init__(f"OpenF1 asked for a longer wait, until {until:%d %b %H:%M} UTC. Address: {url}")
        self.until = until 