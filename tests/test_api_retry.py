from unittest.mock import Mock, patch

import pytest
import requests

from src.ingestion.connectors.job_connectors import request_with_retry

MODULE = "src.ingestion.connectors.job_connectors"


def make_response(status):
    response = Mock()
    response.status_code = status
    response.headers = {}

    if status >= 400:
        response.raise_for_status.side_effect = (
            requests.exceptions.HTTPError(response=response)
        )

    return response


@patch(f"{MODULE}.time.sleep")
@patch(f"{MODULE}.requests.get")
def test_success_without_retry(get, sleep):
    get.return_value = make_response(200)

    request_with_retry("https://example.com")

    assert get.call_count == 1
    sleep.assert_not_called()


@patch(f"{MODULE}.time.sleep")
@patch(f"{MODULE}.requests.get")
def test_timeout_retry(get, sleep):
    get.side_effect = [
        requests.exceptions.Timeout(),
        make_response(200)
    ]

    request_with_retry("https://example.com")

    assert get.call_count == 2
    sleep.assert_called_once_with(10)


@patch(f"{MODULE}.time.sleep")
@patch(f"{MODULE}.requests.get")
def test_server_error_retry(get, sleep):
    get.side_effect = [
        make_response(503),
        make_response(200)
    ]

    request_with_retry("https://example.com")

    assert get.call_count == 2


@patch(f"{MODULE}.time.sleep")
@patch(f"{MODULE}.requests.get")
def test_rate_limit_retry(get, sleep):
    response = make_response(429)
    response.headers = {"Retry-After": "20"}

    get.side_effect = [response, make_response(200)]

    request_with_retry("https://example.com")

    sleep.assert_called_once_with(20)


@pytest.mark.parametrize("status", [400, 401, 403, 404])
@patch(f"{MODULE}.time.sleep")
@patch(f"{MODULE}.requests.get")
def test_permanent_error(get, sleep, status):
    get.return_value = make_response(status)

    with pytest.raises(requests.exceptions.HTTPError):
        request_with_retry("https://example.com")

    assert get.call_count == 1
    sleep.assert_not_called()


@patch(f"{MODULE}.time.sleep")
@patch(f"{MODULE}.requests.get")
def test_retry_exhausted(get, sleep):
    get.side_effect = requests.exceptions.Timeout()

    with pytest.raises(requests.exceptions.Timeout):
        request_with_retry("https://example.com")

    assert get.call_count == 3
    assert [c.args[0] for c in sleep.call_args_list] == [10, 30]


@patch(f"{MODULE}.time.sleep")
@patch(f"{MODULE}.requests.get")
def test_connection_error_retry(get, sleep):
    get.side_effect = [
        requests.exceptions.ConnectionError(),
        make_response(200)
    ]

    request_with_retry("https://example.com")

    assert get.call_count == 2
