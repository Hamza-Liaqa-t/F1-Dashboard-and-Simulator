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





RETRY_EXCEPTIONS = (
    # reply got cut off half way
    requests.exceptions.ChunkedEncodingError
    # no internet or connection dropped
    , requests.exceptions.ConnectionError
    # took longer than TRY_LIMIT_SECONDS
    , requests.exceptions.ReadTimeout)





class DownloadStopped(Exception):
    """The download cannot carry on."""


class AskedToWait(DownloadStopped):
    """OpenF1 asked for a longer wait than the tool allows"""

    def __init__(self, url, until):
        super().__init__(f"OpenF1 asked for a longer wait, until {until:%d %b %H:%M} UTC. Address: {url}")
        self.until = until

def ask(url, limiter, get=requests.get):
    """Asks OpenF1 for one address and returns the data."""
    ##counts 0 to 6, so 7 tries
    for attempt in range(MAX_TRIES):
        # 2.1 second gap before every try and retries too
        limiter.take_turn()
        try:
            reply = get(
                url
                # requests has no time limit, unless I give it one
                , timeout=TRY_LIMIT_SECONDS
                # only allows answers from requested address
                , allow_redirects=False)
        # no reply. only the ones in the list are worth trying again
        except RETRY_EXCEPTIONS as error:
            problem = f"Network problem: {error}."
        # got a reply, so check it
        else:
            # 200 = worked. anything else saved as if its race data.
            if reply.status_code == 200:
                return reply.content
            problem = f"OpenF1 answered {reply.status_code}."
            # 429 = asked too often. 500+ = their server broke. only these worth trying again
            can_try_again = reply.status_code == 429 or reply.status_code >= 500
            if not can_try_again:
                raise DownloadStopped(f"{problem} Address: {url}")
        # no point waiting after last try
        if attempt < MAX_TRIES - 1:
            # doubles each time 3, 6, 12, 24, 48, 96. never over 300
            wait_seconds = min(LONGEST_WAIT_SECONDS, FIRST_WAIT_SECONDS * 2 ** attempt)
            print(f"{problem} Try {attempt + 1} of {MAX_TRIES}. Waiting {wait_seconds} seconds.")
            limiter.wait(wait_seconds)
    # outside loop, only gets here if all tries failed
    raise DownloadStopped(f"Gave up after {MAX_TRIES} tries. {problem} Address: {url}")

#### Holds the connection and gap not used cos ratelimited already does it might use later

# class Client:
#     def __init__(self, delay=2.1):
#         self.http = requests.Session()