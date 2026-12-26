"""asks openf1 for one address, and tries again only when it can help """

import http.client
import time
# no install needed, every step is shown with this library, opens the address. 
import urllib.error
#opens/reads 
import urllib.request

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime

MAX_TRIES = 7
TRY_LIMIT_SECONDS = 60
LONGEST_WAIT_SECONDS = 300
FIRST_WAIT_SECONDS = 3
CHUNK_BYTES = 65536