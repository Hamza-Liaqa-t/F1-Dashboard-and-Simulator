"""Lists every download a race needs. One job is one request, and one saved file."""

from dataclasses import dataclass
from datetime import datetime, timedelta

API = "https://api.openf1.org/v1"


@dataclass(frozen=True)
class Job:
    session_key: int
    data_type: str
    driver_number: int | None = None
    start: datetime | None = None
    end: datetime | None = None
    keeps_end: bool = False





# creates jobs per driver/data type used to fetch data only once per session in python before chrome web server load/ofloads task to python
# downloads should excecute 
def list_data_types(session_key):
    data_types = ["sessions", "drivers", "laps", "pit",
                  "position", "race_control", "stints", "intervals"]
    jobs = []
    for data_type in data_types:
        jobs.append(Job(session_key, data_type))
    return jobs





def list_location_jobs(session_key, driver_numbers):
    """One job per driver, because location is too big for one request."""
    jobs = []
    for driver_number in driver_numbers:
        jobs.append(Job(session_key, "location", driver_number))
    return jobs


def list_window_jobs(session_key, driver_number, start, end, seconds):
    """Cuts one driver's location into time windows.

    Every window keeps its start and leaves out its end, so a point on a
    shared edge is saved once. Only the last window keeps its end.
    """
    if seconds <= 0:
        raise ValueError("A window must be longer than 0 seconds.")
    jobs = []
    window_start = start
    while window_start < end:
        window_end = min(window_start + timedelta(seconds=seconds), end)
        is_last = window_end == end
        jobs.append(Job(session_key, "location", driver_number,
                        window_start, window_end, is_last))
        window_start = window_end
    return jobs


def contains(job, moment):
    """Says whether a window job owns this moment."""
    if job.keeps_end:
        return job.start <= moment <= job.end
    return job.start <= moment < job.end


def url_for(job):
    url = f"{API}/{job.data_type}?session_key={job.session_key}"
    if job.driver_number is not None:
        url += f"&driver_number={job.driver_number}"
    if job.start is not None:
        end_sign = "<=" if job.keeps_end else "<"
        url += f"&date>={utc_text(job.start)}&date{end_sign}{utc_text(job.end)}"
    return url


def file_name(job):
    """Names the file after everything in the job, so no two jobs share a name."""
    name = f"{job.session_key}_{job.data_type}"
    if job.driver_number is not None:
        name += f"_{job.driver_number}"
    if job.start is not None:
        last_word = "including" if job.keeps_end else "before"
        name += f"_{utc_text(job.start)}_{last_word}_{utc_text(job.end)}"
    # Windows does not allow a colon in a file name.
    return name.replace(":", "-") + ".json"


def utc_text(moment):
    """Writes a UTC moment the way OpenF1's filters read it."""
    return moment.replace(tzinfo=None).isoformat()
