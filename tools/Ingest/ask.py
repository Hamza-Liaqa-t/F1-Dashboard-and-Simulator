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

def ask(url, get=requests.get):
    """Asks OpenF1 for one address and returns the data."""
    reply = get(
        url
        # requests has no time limit, unless I give it one
        , timeout=TRY_LIMIT_SECONDS
        # only allows answers from requested address
        , allow_redirects=False)
    # 200 = worked. anything else saved as if its race data. 
    if reply.status_code != 200:
        raise DownloadStopped(f"OpenF1 answered {reply.status_code}. Address: {url}")
    return reply.content

#### Holds the connection and gap not used cos ratelimited already does it might use later

# class Client:
#     def __init__(self, delay=2.1):
#         self.http = requests.Session()