from dataclasses import dataclass


@dataclass(frozen=True)
class Job:
    session_key: int
    data_type: str


def list_data_types(session_key):
    data_types = ["sessions", "drivers", "laps", "pit",
                  "position", "race_control", "stints", "intervals"]
    jobs = []
    for data_type in data_types:
        jobs.append(Job(session_key, data_type))
    return jobs
