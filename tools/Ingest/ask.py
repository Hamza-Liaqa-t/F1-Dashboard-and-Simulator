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