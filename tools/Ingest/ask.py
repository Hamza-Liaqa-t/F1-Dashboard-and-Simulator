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





# list from prawcore: https://github.com/praw-dev/prawcore/blob/455d3ff204c51a6ffb24cf788d26b3fba78e3e25/prawcore/sessions.py#L105-L109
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
        super().__init__(
            f"OpenF1 asked for a longer wait, "
            f"until {until:%d %b %H:%M} UTC. "
            f"Address: {url}"
        )
        self.until = until





# reading it as a date too, idea from urllib3: https://github.com/urllib3/urllib3/blob/31cfc875c52eafbbebc467673c4945fc5381d1db/src/urllib3/util/retry.py#L346-L369
def seconds_to_wait(retry_after):
    """Turns OpenF1's Retry-After into seconds."""
    # didnt ask for a wait
    if retry_after is None:
        return 0
    # sent as seconds e.g. 11
    try:
        return int(retry_after)
    # not a number, so try as date
    except ValueError:
        pass
    # work out seconds from now until the date
    try:
        until = parsedate_to_datetime(retry_after)
        return max(
            0
            , int((until - datetime.now(timezone.utc)).total_seconds())
        )
    # cant read it, so just use our own waits (miscellaneous for now)
    except (ValueError, TypeError):
        return 0







def ask(url, limiter, get=requests.get):
    """Asks OpenF1 for one address and returns the data."""
    ##counts 0 to 6, so 7 tries
    for attempt in range(MAX_TRIES):
        # 2.1 second gap before every try and retries too
        limiter.take_turn()
        # 0 = no wait asked for, needed cos a dropped connection has no reply to read
        asked_wait = 0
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
            # 404 = no rows e.g. no pit stops. print it so a wrong address gets noticed
            if reply.status_code == 404:
                print(f"No data for {url}")
                return b"[]"
            problem = f"OpenF1 answered {reply.status_code}."
            # 429 = asked too often. 500+ = their server broke. only these worth trying again
            can_try_again = (
                    reply.status_code == 429
                    or reply.status_code >= 500
            )
            if not can_try_again:
                raise DownloadStopped(f"{problem} Address: {url}")
            asked_wait = seconds_to_wait(reply.headers.get("Retry-After"))
            # over 5 mins, so stop and say when to come back
            if asked_wait > LONGEST_WAIT_SECONDS:
                until = datetime.now(timezone.utc) + timedelta(seconds=asked_wait)
                raise AskedToWait(url, until)
        # no point waiting after last try
        if attempt < MAX_TRIES - 1:
            # doubles each time 3, 6, 12, 24, 48, 96. never over 300
            own_wait = min(
                LONGEST_WAIT_SECONDS
                , FIRST_WAIT_SECONDS * 2 ** attempt
            )
            # uses longer one, ours or whatever openf1 asked for
            # idea from fivetran: https://github.com/fivetran/f1-demo/blob/d4dcc18a45541a52535aded07aea03b3eb0bb273/connectors/openf1/connector.py#L20-L46
            wait_seconds = max(own_wait, asked_wait)
            print(f"{problem} Try {attempt + 1} of {MAX_TRIES}. "
                  f"Waiting "
                  f"{wait_seconds} "
                  f"seconds.")
            limiter.wait(wait_seconds)
    # outside loop, only gets here if all tries failed
    raise DownloadStopped(
        f"Gave up after {MAX_TRIES} tries. "
        f"{problem} "
        f"Address: {url}"
    )

#### Holds the connection and gap not used cos ratelimited already does it might use later

# class Client:
#     def __init__(self, delay=2.1):
#         self.http = requests.Session()