from datetime import datetime, timezone
from io import BytesIO
from unittest.mock import Mock, call, patch

import pytest
import requests

from ask import (
    ask
, AskedToWait
, DownloadStopped
, LONGEST_WAIT_SECONDS
, seconds_to_wait
)


def reply(status, *, headers=None, content=b""):
    """Build a Requests response without making a network request."""
    response = requests.Response()
    response.status_code = status
    response.headers.update(headers or {})
    response.raw = BytesIO(content)
    return response


def test_busy_once_then_works():
    # Arrange
    history = Mock()

    history.get.side_effect = [
        Mock(status_code=429, headers={})
        , Mock(status_code=200, content=b"race data")
    ]

    # Act
    result = ask("url", history.limiter, history.get)


    # Assert
    assert result == b"race data"

    assert history.mock_calls == [
        call.limiter.take_turn()

        , call.get("url", timeout=60, allow_redirects=False)
        , call.limiter.wait(3)

        , call.limiter.take_turn()
        , call.get("url", timeout=60, allow_redirects=False)
    ]



def test_gives_up_after_7_tries():
    # Arrange
    busy = Mock(status_code=429, headers={})
    get = Mock(return_value=busy)
    limiter = Mock()

    # Act + Assert
    with pytest.raises(DownloadStopped):
        ask("url", limiter, get)

    # Assert
    assert get.call_count == 7

    assert limiter.wait.mock_calls == [
        call(3)
        , call(6)
        , call(12)
        , call(24)
        , call(48)
        , call(96)
    ]





def test_tries_again_when_connection_drops():
    # Arrange
    dropped = requests.exceptions.ConnectionError("line dropped")
    success = Mock(status_code=200, content=b"race data")

    get = Mock(side_effect=[dropped, success])
    limiter = Mock()

    # Act
    result = ask("url", limiter, get=get)

    # Assert
    assert result == b"race data"
    assert get.call_count == 2
    limiter.wait.assert_called_once_with(3)






###
def test_stops_one_second_above_wait_limit():
    # Arrange
    too_long = LONGEST_WAIT_SECONDS + 1

    busy = Mock(
        status_code=429
        , headers={"Retry-After": str(too_long)}
    )

    get = Mock(return_value=busy)
    limiter = Mock()

    # Act + Assert
    with pytest.raises(AskedToWait):
        ask("url", limiter, get)

    # Assert
    get.assert_called_once()
    limiter.wait.assert_not_called()



@pytest.mark.parametrize("asked_wait, expected_wait", [
    ("1", 3)
    , ("11", 11)
    , ("300", 300)
])
def test_uses_the_longer_wait(asked_wait, expected_wait):
    # Arrange
    busy = reply(429, headers={"Retry-After": asked_wait})
    success = reply(200, content=b"race data")

    get = Mock(side_effect=[busy, success])
    limiter = Mock()

    # Act
    result = ask("url", limiter, get)

    # Assert
    assert result == b"race data"
    assert get.call_count == 2
    limiter.wait.assert_called_once_with(expected_wait)



@pytest.mark.parametrize("status", [500, 503])
def test_tries_again_when_openf1_breaks(status):
    # Arrange
    broken = reply(status)
    success = reply(200, content=b"race data")

    get = Mock(side_effect=[broken, success])
    limiter = Mock()

    # Act
    result = ask("url", limiter, get)

    # Assert
    assert result == b"race data"
    assert get.call_count == 2
    limiter.wait.assert_called_once_with(3)



def test_404_means_no_data():
    # Arrange
    get = Mock(return_value=reply(404))
    limiter = Mock()

    # Act
    result = ask("url", limiter, get)

    # Assert
    assert result == b"[]"
    get.assert_called_once()
    limiter.wait.assert_not_called()



@pytest.mark.parametrize("status", [
    302
    , 400
    , 403
])
def test_other_errors_stop_straight_away(status):
    # Arrange
    get = Mock(return_value=reply(status))
    limiter = Mock()

    # Act + Assert
    with pytest.raises(DownloadStopped, match=str(status)):
        ask("url", limiter, get)

    # Assert
    get.assert_called_once()
    limiter.wait.assert_not_called()



@pytest.mark.parametrize("retry_after, seconds", [
    (None, 0)
    , ("11", 11)
    , ("pizza", 0)
    , ("Wed, 21 Oct 2015 07:28:00 GMT", 0)
])
def test_reads_retry_after(retry_after, seconds):
    # Act + Assert
    assert seconds_to_wait(retry_after) == seconds



def test_reads_future_retry_after_date():
    # Arrange
    with patch("ask.datetime") as clock:
        clock.now.return_value = datetime(
            2015, 10, 21, 7, 27, 49
            , tzinfo=timezone.utc
        )

        # Act
        seconds = seconds_to_wait(
            "Wed, 21 Oct 2015 07:28:00 GMT"
        )

    # Assert
    assert seconds == 11