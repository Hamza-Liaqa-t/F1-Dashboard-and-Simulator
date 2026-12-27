from unittest.mock import Mock, call
import pytest
import requests
from ask import ask, DownloadStopped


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