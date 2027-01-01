### goal is to separate/modularise requesting, saving, rate limiting and job generation into different modules.

#Add
## 1. manifest generation count files in folders etc 
## 2. completeness validation
## 3. command line args / season downloads

"""Downloads the files needed to replay one race."""

# built in libaries for reading driver info from jason and creating/navigating folders
import json
from pathlib import Path

# generate jobs/Url/path name 
import jobs
# stop when error
from ask import DownloadStopped, ask
# check if file already exists/ can read it and save safely
from save import is_saved, save
# space requests apart
from wait import RateLimiter

# Go up from tools/Ingest to the main project folder
# path made into object so we can do stuff to it 
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Keep the original OpenF1 downloads here
# constants always uppercase
RAW = PROJECT_ROOT / "data" / "raw"

# check dest
print(RAW)

# Can replace ask with a fake function when testing without contacting OpenF1
def download_race(session_key, root=RAW, fetch=ask):
    # Create a folder using the session number
    # session key is int, python path needs a string or other path
    # root defaults to data\raw, but can pass in a different folder for testing.
    # trying to produce data\raw\9662
    folder = root / str(session_key)
    # might already exist if a previous download was interrupted
    folder.mkdir(parents=True, exist_ok=True)


    # use the same limiter for every request so taht if you retry it has same time gap
    limiter = RateLimiter()

    # Need to know who raced so we can download each car's locations
    driver_job = jobs.Job(session_key, "drivers")

    # Work out where the drivers file should be
    # one file for all drivers so no driver number in name
    name = jobs.file_name(driver_job)
    # check same path next run e.g. data\raw\9662\9662_drivers.json
    driver_file = folder / name

    # Start with no driver numbers
    numbers = []

    # Might already have this from a previous download
    # Check if we already have the drivers file
    if driver_file.is_file():
        body = driver_file.read_bytes()
        numbers = driver_numbers(body)
    else:
        # First time downloading this race
        url = jobs.url_for(driver_job)
        body = fetch(url, limiter)

        numbers = driver_numbers(body)
        #        # Keep the full driver info as we need names and team colours later
        # driver_file has both parts, save takes folder and name separately
        save(folder, name, body)

    # This list includes drivers, which we've already dealt with
    # Each car needs its own request for positions around the track
    all_jobs = \
        (
            jobs.list_data_types(session_key)
            + jobs.list_location_jobs(session_key, numbers)
        )
    
    for job in all_jobs:
        # already sorted drivers above
        if job == driver_job:
            continue

        name = jobs.file_name(job)

        # check it exists so correct name etc 
        if (folder / name).exists():
            continue

        url = jobs.url_for(job)
        body = fetch(url, limiter)

        # Save the original reply, can process it again after without having to download
        save(folder, name, body)

        print(f"Saved {name}")
    
    # should align with for declaration or exits after saving first additional file
    return folder


# python executes top down, define before calling 
def driver_numbers(body):
    # The bytes can come from OpenF1 or a file we saved earlier
    drivers = json.loads(body)

    # We only need the numbers to request each car's locations
    return \
        [driver["driver_number"]
         for driver in drivers]
    # Importing this file shouldn't start a download



if __name__ == "__main__":
    try:
        # Abu-Dhabi 2024
        # 9662 hardcoded here, root defaults to RAW and name comes from job
        race_folder = download_race(9662)
        print(race_folder)

    except DownloadStopped or OSError as error:
        print(error)
        raise SystemExit(False)





    

