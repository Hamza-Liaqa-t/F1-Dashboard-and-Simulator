# Provides functions for renaming files and writing to disk
import os

# Used to pretend something happened during testing
from unittest.mock import patch

# Used to run the tests
import pytest

# Already exists in your ask.py
from ask import DownloadStopped

from save import (
    is_saved
    , save
)


def test_saves_the_exact_reply(tmp_path):

    # Arrange
    #
    # Include a newline at the end so we can check that
    # the original formatting has been preserved.

    body = b'[{"lap":1}]\n'

    # Act

    save(tmp_path, "laps.json", body)

    # Assert
    #
    # The finished file should exist.
    # Its contents should exactly match the original reply.
    # The temporary file should be gone.

    assert is_saved(tmp_path, "laps.json")

    assert (tmp_path / "laps.json").read_bytes() == body

    assert not (tmp_path / "laps.json.part").exists()



def test_an_empty_list_is_saved(tmp_path):

    # Some races might have no pit stops.
    #
    # Your ask() function can return b"[]" when
    # OpenF1 reports that there is no data.

    # Act

    save(tmp_path, "pit.json", b"[]")

    # Assert

    assert (tmp_path / "pit.json").read_bytes() == b"[]"



# pytest runs this test four separate times.
#
# Each time, body receives a different broken reply.

@pytest.mark.parametrize("body", [

    # Nothing was returned
    b""

    # A website was returned instead of race data
    , b"<html>busy</html>"

    # The reply got cut off before the closing bracket
    , b'[{"lap": 1}'

    # Valid JSON, but an error object instead of a list
    , b'{"detail": "error"}'

])
def test_refuses_a_broken_reply(tmp_path, body):

    # Act + Assert
    #
    # We expect save() to raise DownloadStopped.
    #
    # match checks that the error includes the file name.

    with pytest.raises(DownloadStopped, match=r"laps\.json"):

        save(tmp_path, "laps.json", body)

    # The folder should still be completely empty.
    #
    # iterdir() lists everything inside the folder.
    # any() checks whether anything is there.

    assert not any(tmp_path.iterdir())



def test_a_failed_rename_leaves_no_file(tmp_path):

    # Arrange
    #
    # Pretend Windows refuses to rename the file.
    #
    # patch.object temporarily replaces os.replace().
    #
    # side_effect makes it raise an error whenever called.

    with patch.object(
        os
        , "replace"
        , side_effect=OSError("rename failed")
    ):

        # Act + Assert
        #
        # The original error should reach the caller.

        with pytest.raises(OSError, match="rename failed"):

            save(tmp_path, "laps.json", b"[]")

    # The unfinished file should have been cleaned up.

    assert not any(tmp_path.iterdir())



def test_a_failed_rename_keeps_the_previous_file(tmp_path):

    # Arrange
    #
    # Imagine we already downloaded a good file earlier.

    old = b'[{"lap": 1}]'

    save(tmp_path, "laps.json", old)

    # Now pretend a newer download fails during renaming.

    with patch.object(
        os
        , "replace"
        , side_effect=OSError("rename failed")
    ):

        # Act + Assert

        with pytest.raises(OSError, match="rename failed"):

            save(tmp_path, "laps.json", b"[]")

    # The original good file should still contain
    # exactly the same data as before.

    assert (tmp_path / "laps.json").read_bytes() == old

    # The failed replacement should be gone.

    assert not (tmp_path / "laps.json.part").exists()



def test_a_retry_replaces_a_leftover_part(tmp_path):

    # Arrange
    #
    # Pretend the computer suddenly lost power.
    #
    # The cleanup code never had a chance to run,
    # so an unfinished file is still there.

    part = tmp_path / "laps.json.part"

    part.write_bytes(b'[{"lap":')

    # An unfinished file must never count as complete.

    assert not is_saved(tmp_path, "laps.json")

    # Act
    #
    # The downloader starts again with a fresh reply.

    save(tmp_path, "laps.json", b"[]")

    # Assert
    #
    # The new file should contain only the new reply.
    # The old partial contents should be gone.

    assert (tmp_path / "laps.json").read_bytes() == b"[]"

    assert not part.exists()



def test_an_old_broken_file_is_not_skipped(tmp_path):

    # Arrange
    #
    # An older version of the downloader might have written
    # a broken reply directly under the finished file name.

    (tmp_path / "laps.json").write_bytes(b'[{"lap":')

    # Act + Assert
    #
    # The downloader should recognise that this file
    # needs downloading again.

    assert not is_saved(tmp_path, "laps.json")
