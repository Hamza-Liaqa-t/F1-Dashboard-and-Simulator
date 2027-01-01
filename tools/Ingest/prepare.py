import json
from pathlib import Path

import jobs


# go up to project folder from tools/Ingest
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# original downloads, can reprocess without redownloading
RAW = PROJECT_ROOT / "data" / "raw"




# read the saved JSON file for this job
def read_rows(job):
    session_key = job.session_key

    # use same filenames as downloader
    file_path = RAW / str(session_key) / jobs.file_name(job)

    file_content = file_path.read_bytes()
    return json.loads(file_content)





# load the session and print the driver and lap counts
def prepare_race(session_key):
    # OpenF1 returns a list even with just one session
    current_session = read_rows(jobs.Job(session_key
                                         , "sessions"))[0]

    # shared across all drivers so read only once
    drivers = read_rows(jobs.Job(session_key
                                 , "drivers"))

    laps = read_rows(jobs.Job(session_key
                              , "laps"))

    print(f"Session {current_session['session_key']}")
    print(f"Drivers {len(drivers)}")
    print(f"Laps {len(laps)}")




if __name__ == "__main__":
    # Abu Dhabi 2024
    prepare_race(9662)