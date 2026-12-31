"""Saves replies so a half saved file never looks finished."""

import json
import os
from contextlib import suppress

from ask import DownloadStopped


def _check_reply(name, body):
    """Stop if API didnt   send a JSON list."""
    # broken e.g. empty, a web page, cut off half way
    try:
        rows = json.loads(body)
    except ValueError as error:
        raise DownloadStopped(f"{name}: invalid JSON.") from error
    # openf1 always sends a list. an error message can still be valid json
    if not isinstance(rows, list):
        raise DownloadStopped(f"{name}: expected a list.")


def is_saved(folder, name):
    """Check whether a finished and readable file already exists."""
    path = folder / name
    if not path.is_file():
        return False
    # could be there but damaged, so read it before trusting it
    try:
        _check_reply(name, path.read_bytes())
    except (FileNotFoundError, DownloadStopped):
        return False
    return True


def save(folder, name, body):
    """Check a reply and save its original bytes safely."""
    _check_reply(name, body)
    # .part = not finished yet
    part = folder / f"{name}.part"
    try:
        with part.open("wb") as file:
            file.write(body)
            # makes sure its really on the disk, in case the pc loses power
            file.flush()
            os.fsync(file.fileno())
        # rename only once its all written, so the real name = finished
        os.replace(part, folder / name)
    except OSError:
        # tidy up, but still show what went wrong first
        with suppress(OSError):
            part.unlink()
        raise