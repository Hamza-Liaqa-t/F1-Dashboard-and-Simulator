from unittest.mock import Mock, call

import pytest
import requests

from ask import ask, DownloadStopped

from ask import ask, AskedToWait, DownloadStopped, LONGEST_WAIT_SECONDS

def test_busy_once_then_works():
    # Arrange
    history = Mock()

    history.get.side_effect = [
        Mock(status_code=429, headers={}),
        Mock(status_code=200, content=b"race data")
    ]

    # Act
    result = ask("url", history.limiter, history.get)


    # Assert
    assert result == b"race data"

    assert history.mock_calls == [
        call.limiter.take_turn(),

        call.get("url", timeout=60, allow_redirects=False),
        call.limiter.wait(3),

        call.limiter.take_turn(),
        call.get("url", timeout=60, allow_redirects=False)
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
        call(3),
        call(6),
        call(12),
        call(24),
        call(48),
        call(96)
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
        status_code=429,
        headers={"Retry-After": str(too_long)}
    )

    get = Mock(return_value=busy)
    limiter = Mock()

    # Act + Assert
    with pytest.raises(AskedToWait):
        ask("url", limiter, get)

    # Assert
    get.assert_called_once()
    limiter.wait.assert_not_called()